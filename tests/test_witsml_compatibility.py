"""WITSML missing-type and ZIP regressions."""

import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from wellio.core.detection import detect_format
from wellio.core.loading import open_file
from wellio.exceptions import WellioError
from wellio.exporters.witsml_inspection import witsml_inspection_payload
from wellio.models import WellLogFormat
from wellio.parsers.witsml import read_witsml


XML = """<logs xmlns="http://www.witsml.org/schemas/1series" version="1.4.1.1">
<log uid="test"><name>Test</name><indexType>measured depth</indexType>
<indexCurve>DEPT</indexCurve><nullValue>-999.25</nullValue>
<logCurveInfo><mnemonic>DEPT</mnemonic><unit>m</unit>
<typeLogData>double</typeLogData></logCurveInfo>
<logCurveInfo><mnemonic>VALUE</mnemonic><unit>unitless</unit>{type}</logCurveInfo>
<logData><mnemonicList>DEPT,VALUE</mnemonicList><unitList>m,unitless</unitList>
<data>1,001</data><data>2,-999.25</data></logData></log></logs>"""


class WitsmlCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def write_xml(self, declaration=""):
        path = self.root / "sample.xml"
        path.write_text(XML.format(type=declaration), encoding="utf-8")
        return path

    def write_zip(self, name, members):
        path = self.root / name
        with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
            for member, content in members.items():
                archive.writestr(member, content)
        return path

    def test_missing_type_preserves_text_nulls_and_provenance(self):
        path = self.write_xml()
        with self.assertWarnsRegex(UserWarning, "missing typeLogData for VALUE"):
            well_file = read_witsml(path)
        dataset = well_file.logical_files[0].frames[0]
        self.assertEqual(dataset.index.values, [1.0, 2.0])
        self.assertEqual(dataset.curves[1].values, ["001", None])
        self.assertEqual(dataset.curves[1].data_type, "unknown")
        self.assertEqual(dataset.metadata["missing_type_log_data"], ["VALUE"])
        payload = witsml_inspection_payload(well_file)
        self.assertEqual(
            payload["logs"][0]["normalized_metadata"]["missing_type_log_data"],
            ["VALUE"],
        )
        self.assertIsNone(dataset.curves[1].native.find(
            "{http://www.witsml.org/schemas/1series}typeLogData"
        ))

    def test_empty_type_uses_same_compatibility(self):
        path = self.write_xml("<typeLogData> </typeLogData>")
        with self.assertWarns(UserWarning):
            dataset = read_witsml(path).logical_files[0].frames[0]
        self.assertEqual(dataset.curves[1].values, ["001", None])

    def test_declared_type_still_converts_values(self):
        path = self.write_xml("<typeLogData>double</typeLogData>")
        dataset = read_witsml(path).logical_files[0].frames[0]
        self.assertEqual(dataset.curves[1].values, [1.0, None])
        self.assertEqual(dataset.metadata["missing_type_log_data"], [])

    def test_datetime_spelling_is_normalized_without_changing_text(self):
        path = self.write_xml("<typeLogData>DateTime</typeLogData>")
        path.write_text(path.read_text().replace("1,001", "1,2023-03-15T08:37:36Z"))
        dataset = read_witsml(path).logical_files[0].frames[0]
        self.assertEqual(dataset.curves[1].data_type, "date time")
        self.assertEqual(dataset.curves[1].values, ["2023-03-15T08:37:36Z", None])

    def test_unsupported_declared_type_still_fails(self):
        path = self.write_xml("<typeLogData>complex</typeLogData>")
        with self.assertRaisesRegex(WellioError, "unsupported typeLogData"):
            read_witsml(path)

    def test_invalid_declared_value_still_fails(self):
        path = self.write_xml("<typeLogData>double</typeLogData>")
        path.write_text(path.read_text().replace("1,001", "1,oops"))
        with self.assertRaisesRegex(WellioError, "not valid for double"):
            read_witsml(path)

    def test_row_width_still_validated(self):
        path = self.write_xml()
        path.write_text(path.read_text().replace("1,001", "1,001,extra"))
        with self.assertRaisesRegex(WellioError, "expected 2"):
            read_witsml(path)

    def test_missing_type_keeps_multidimensional_shape(self):
        axes = """<axisDefinition><order>1</order><count>2</count></axisDefinition>
<axisDefinition><order>2</order><count>2</count></axisDefinition>"""
        path = self.write_xml(axes)
        path.write_text(path.read_text().replace("1,001", "1,001 2 -999.25 4"))
        with self.assertWarns(UserWarning):
            dataset = read_witsml(path).logical_files[0].frames[0]
        curve = dataset.curves[1]
        self.assertEqual(curve.sample_shape, (2, 2))
        self.assertEqual(curve.values, [(("001", "2"), (None, "4")), None])

    def test_zip_content_and_zip_suffix_load_without_extraction(self):
        for name in ("packed.xml", "packed.witsml", "packed.zip"):
            with self.subTest(name=name):
                path = self.write_zip(name, {
                    "nested/log.XML": XML.format(type=""), "readme.txt": "notes"
                })
                self.assertEqual(detect_format(path), WellLogFormat.WITSML)
                before = set(self.root.iterdir())
                with self.assertWarns(UserWarning):
                    with open_file(path) as well_file:
                        dataset = well_file.logical_files[0].frames[0]
                        self.assertEqual(dataset.row_count, 2)
                        self.assertEqual(dataset.source, path)
                        self.assertEqual(dataset.curves[1].values, ["001", None])
                self.assertEqual(set(self.root.iterdir()), before)

    def test_multiple_xml_members_are_ambiguous(self):
        path = self.write_zip("many.zip", {
            "one.xml": XML.format(type=""), "two.witsml": XML.format(type="")
        })
        with self.assertRaisesRegex(WellioError, "found 2"):
            read_witsml(path)

    def test_no_xml_member_fails(self):
        path = self.write_zip("empty.xml", {"readme.txt": "notes"})
        with self.assertRaisesRegex(WellioError, "found 0"):
            read_witsml(path)

    def test_invalid_xml_inside_zip_fails(self):
        path = self.write_zip("invalid.zip", {"log.xml": "<logs>"})
        with self.assertRaisesRegex(WellioError, "Could not read WITSML"):
            read_witsml(path)

    def test_xml_entity_protection_applies_inside_zip(self):
        path = self.write_zip("entities.zip", {
            "log.xml": '<!DOCTYPE logs [<!ENTITY x "value">]><logs>&x;</logs>'
        })
        with self.assertRaisesRegex(WellioError, "EntitiesForbidden"):
            read_witsml(path)


if __name__ == "__main__":
    unittest.main()
