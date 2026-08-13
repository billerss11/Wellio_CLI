import hashlib
import json
from pathlib import Path
from textwrap import dedent
from xml.etree.ElementTree import Element, ElementTree

import pytest
from typer.testing import CliRunner

from wellio import (
    IndexKind,
    WellioError,
    WellLogFormat,
    open_file,
    open_log,
    select_data,
    select_dataframe,
)
from wellio.cli import app
from wellio.exporters import inspection_json, structured_json

SAMPLE = (
    Path(__file__).parents[1]
    / "Files"
    / "Testing example files"
    / "witsml"
    / "small_depth_log.xml"
)
RUNNER = CliRunner()
NAMESPACE = "http://www.witsml.org/schemas/1series"


def _write_xml(tmp_path: Path, name: str, content: str) -> Path:
    path = tmp_path / name
    path.write_text(dedent(content).strip() + "\n", encoding="utf-8")
    return path


def test_reference_depth_log_integrity_and_normalization() -> None:
    canonical_bytes = SAMPLE.read_bytes().replace(b"\r\n", b"\n")
    assert len(canonical_bytes) == 13_330
    assert hashlib.sha256(canonical_bytes).hexdigest().upper() == (
        "7A94ABDFCBA15DD7858461EEE7BCFAF20BE11394DA992E41AD0EE596E64EAC20"
    )

    dataset = open_log(SAMPLE)

    assert dataset.format is WellLogFormat.WITSML
    assert dataset.name == "L001"
    assert dataset.metadata["witsml_version"] == "1.4.1.1"
    assert dataset.metadata["well_name"] == "6507/7-A-42"
    assert dataset.metadata["wellbore_name"] == "A-42"
    assert dataset.metadata["service_company"] == "Baker Hughes INTEQ"
    assert dataset.index_kind is IndexKind.DEPTH
    assert dataset.index is not None
    assert dataset.index.mnemonic == "Mdepth"
    assert dataset.index.values[:2] == [499.0, 500.01]
    assert dataset.row_count == 11
    assert dataset.curve_count == 21
    assert dataset.get_curve("ROP").data_type == "double"
    assert isinstance(dataset.native, Element)
    assert [curve.mnemonic for curve in dataset.curves[13:15]] == [
        "Max - Min TQ:1",
        "Max - Min TQ:2",
    ]
    with pytest.raises(ValueError, match="ambiguous"):
        dataset.get_curve("Max - Min TQ")


def test_sparse_blocks_nulls_delimiter_arrays_and_inspection(tmp_path: Path) -> None:
    path = _write_xml(
        tmp_path,
        "features.xml",
        f"""
        <logs xmlns="{NAMESPACE}" version="1.4.1.1">
          <documentInfo><documentName>Feature test</documentName></documentInfo>
          <log uidWell="W1" uidWellbore="B1" uid="L1">
            <nameWell>Demo well</nameWell>
            <nameWellbore>Main bore</nameWellbore>
            <name>Feature log</name>
            <indexType>measured depth</indexType>
            <direction>increasing</direction>
            <indexCurve>DEPTH</indexCurve>
            <nullValue>-999.25</nullValue>
            <dataDelimiter>;</dataDelimiter>
            <logCurveInfo uid="depth">
              <mnemonic>DEPTH</mnemonic><unit>m</unit>
              <typeLogData>double</typeLogData>
            </logCurveInfo>
            <logCurveInfo uid="gr">
              <mnemonic>GR</mnemonic><unit>gAPI</unit><nullValue>-1</nullValue>
              <curveDescription>Gamma ray</curveDescription>
              <typeLogData>double</typeLogData>
            </logCurveInfo>
            <logCurveInfo uid="note">
              <mnemonic>NOTE</mnemonic><typeLogData>string</typeLogData>
            </logCurveInfo>
            <logCurveInfo uid="array">
              <mnemonic>ARRAY</mnemonic><unit>unitless</unit>
              <typeLogData>int</typeLogData>
              <axisDefinition uid="axis">
                <order>1</order><count>3</count><name>bins</name>
                <stringValues>a b c</stringValues>
              </axisDefinition>
            </logCurveInfo>
            <customData><vendorFlag code="A">preserved</vendorFlag></customData>
            <logData>
              <mnemonicList>DEPTH,GR</mnemonicList><unitList>m,gAPI</unitList>
              <data>1000;50</data>
            </logData>
            <logData>
              <mnemonicList>DEPTH,GR,NOTE,ARRAY</mnemonicList>
              <unitList>m,gAPI,,unitless</unitList>
              <data>1001;-1;hello world;1 -999.25 3</data>
            </logData>
          </log>
        </logs>
        """,
    )

    with open_file(path) as well_file:
        assert isinstance(well_file.native, ElementTree)
        dataset = well_file.get_dataset()
        assert dataset.index.values == [1000.0, 1001.0]
        assert dataset.get_curve("GR").values == [50.0, None]
        assert dataset.get_curve("NOTE").values == [None, "hello world"]
        assert dataset.get_curve("ARRAY").sample_shape == (3,)
        assert dataset.get_curve("ARRAY").values == [None, (1, None, 3)]
        with pytest.raises(ValueError, match=r"ARRAY shape=\(3,\)"):
            dataset.to_dataframe(["ARRAY"])

        rendered = inspection_json(well_file)
        payload = json.loads(rendered)

    assert payload["version"] == "1.4.1.1"
    assert payload["logs"][0]["data_blocks"][1]["row_count"] == 1
    assert "vendorFlag" in rendered
    assert "1001;-1;hello world;1 -999.25 3" not in rendered


def test_multiaxis_order_coordinates_nulls_and_structured_export(
    tmp_path: Path,
) -> None:
    path = _write_xml(
        tmp_path,
        "arrays.xml",
        f"""
        <logs xmlns="{NAMESPACE}" version="1.4.1.1">
          <log uid="L1">
            <name>Array log</name><indexType>measured depth</indexType>
            <indexCurve>DEPTH</indexCurve><nullValue>-999</nullValue>
            <logCurveInfo uid="depth">
              <mnemonic>DEPTH</mnemonic><unit>m</unit>
              <typeLogData>double</typeLogData>
            </logCurveInfo>
            <logCurveInfo uid="matrix">
              <mnemonic>MATRIX</mnemonic><typeLogData>int</typeLogData>
              <axisDefinition uid="fast">
                <order>2</order><count>3</count><name>frequency</name>
                <uom>Hz</uom><doubleValues>10 20</doubleValues>
              </axisDefinition>
              <axisDefinition uid="slow">
                <order>1</order><count>2</count><name>sector</name>
                <propertyType>angle</propertyType>
                <doubleValues>0 180</doubleValues>
              </axisDefinition>
            </logCurveInfo>
            <logCurveInfo uid="labels">
              <mnemonic>LABELS</mnemonic><typeLogData>string</typeLogData>
              <axisDefinition uid="label-axis">
                <order>1</order><count>2</count><name>side</name>
                <stringValues>left right</stringValues>
              </axisDefinition>
            </logCurveInfo>
            <logData><mnemonicList>DEPTH,MATRIX,LABELS</mnemonicList>
              <unitList>m,,</unitList>
              <data>1000,1 2 3 4 -999 6,open closed</data>
              <data>1001,-999,-999</data>
            </logData>
          </log>
        </logs>
        """,
    )

    dataset = open_log(path)
    matrix = dataset.get_curve("MATRIX")
    labels = dataset.get_curve("LABELS")
    assert matrix.sample_shape == (2, 3)
    assert matrix.values == [((1, 2, 3), (4, None, 6)), None]
    assert [axis.identifier for axis in matrix.sample_axes] == ["slow", "fast"]
    assert matrix.sample_axes[0].property_type == "angle"
    assert matrix.sample_axes[1].coordinates == (10.0, 20.0, 30.0)
    assert matrix.sample_axes[1].metadata["coordinate_source"] == "derived"
    assert labels.sample_axes[0].coordinates == ("left", "right")

    payload = json.loads(
        structured_json(
            select_data(dataset, ["MATRIX", "LABELS"], start="1001", stop="1001")
        )
    )
    assert payload["row_positions"] == [1]
    assert payload["curves"][0]["values"] == [None]
    assert payload["dimensions"][2]["coordinates"] == [10.0, 20.0, 30.0]

    cli_result = RUNNER.invoke(
        app,
        [
            "extract",
            str(path),
            "--curve",
            "MATRIX",
            "--rows",
            "0:1",
            "--format",
            "structured-json",
        ],
    )
    assert cli_result.exit_code == 0
    assert json.loads(cli_result.output)["curves"][0]["shape"] == [1, 2, 3]


def test_time_log_multiple_log_selection_and_cli_alias(tmp_path: Path) -> None:
    path = _write_xml(
        tmp_path,
        "multiple.xml",
        f"""
        <logs xmlns="{NAMESPACE}" version="1.4.1.1">
          <log uidWell="W1" uidWellbore="B1" uid="DEPTH-LOG">
            <name>Depth log</name><indexType>measured depth</indexType>
            <indexCurve>DEPTH</indexCurve>
            <logCurveInfo uid="d"><mnemonic>DEPTH</mnemonic><unit>m</unit>
              <typeLogData>double</typeLogData></logCurveInfo>
            <logCurveInfo uid="g"><mnemonic>GR</mnemonic><unit>gAPI</unit>
              <typeLogData>double</typeLogData></logCurveInfo>
            <logData><mnemonicList>DEPTH,GR</mnemonicList>
              <unitList>m,gAPI</unitList><data>1000,55</data></logData>
          </log>
          <log uidWell="W1" uidWellbore="B1" uid="TIME-LOG">
            <name>Time log</name><indexType>date time</indexType>
            <indexCurve>TIME</indexCurve>
            <logCurveInfo uid="t"><mnemonic>TIME</mnemonic><unit>s</unit>
              <typeLogData>date time</typeLogData></logCurveInfo>
            <logCurveInfo uid="h"><mnemonic>HKLD</mnemonic><unit>klbf</unit>
              <typeLogData>double</typeLogData></logCurveInfo>
            <logData><mnemonicList>TIME,HKLD</mnemonicList>
              <unitList>s,klbf</unitList>
              <data>2020-06-30T17:44:33Z,198.5</data>
              <data>2020-06-30T17:44:43Z,199.5</data>
            </logData>
          </log>
        </logs>
        """,
    )

    with open_file(path) as well_file:
        assert [logical.name for logical in well_file.logical_files] == [
            "Depth log",
            "Time log",
        ]
        time_log = well_file.get_dataset(logical_file=1)
        assert time_log.index_kind is IndexKind.TIME
        selected = select_dataframe(
            time_log,
            ["HKLD"],
            start="2020-06-30T17:44:43Z",
            stop="2020-06-30T17:44:43Z",
        )
        assert selected.iloc[0, 0] == 199.5

    with pytest.raises(ValueError, match=r"contains 2 logs.*open_file"):
        open_log(path)

    inspected = RUNNER.invoke(
        app, ["inspect", str(path), "--log", "1", "--format", "json"]
    )
    extracted = RUNNER.invoke(
        app,
        ["extract", str(path), "--log", "1", "--rows", "0:1", "--format", "json"],
    )

    assert inspected.exit_code == 0
    assert [item["index"] for item in json.loads(inspected.output)["logs"]] == [1]
    assert extracted.exit_code == 0
    assert json.loads(extracted.output)[0]["HKLD"] == 198.5


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("<root />", "Unsupported WITSML root"),
        (
            f'<logs xmlns="{NAMESPACE}" version="2.0"><log /></logs>',
            "Unsupported WITSML version",
        ),
        (
            f"""<logs xmlns="{NAMESPACE}" version="1.4.1.1"><log>
            <indexType>measured depth</indexType></log></logs>""",
            "missing required indexCurve",
        ),
        (
            f"""<logs xmlns="{NAMESPACE}" version="1.4.1.1"><log>
            <indexType>measured depth</indexType><indexCurve>DEPTH</indexCurve>
            <logCurveInfo><mnemonic>DEPTH</mnemonic>
            <typeLogData>double</typeLogData></logCurveInfo>
            <logData><mnemonicList>DEPTH,GR</mnemonicList><unitList>m,gAPI</unitList>
            <data>1,2</data></logData></log></logs>""",
            "undeclared curve mnemonic",
        ),
        (
            f"""<logs xmlns="{NAMESPACE}" version="1.4.1.1"><log>
            <indexType>measured depth</indexType><indexCurve>DEPTH</indexCurve>
            <logCurveInfo><mnemonic>DEPTH</mnemonic><unit>m</unit>
            <typeLogData>double</typeLogData></logCurveInfo>
            <logData><mnemonicList>DEPTH</mnemonicList><unitList>ft</unitList>
            <data>1</data></logData></log></logs>""",
            "does not match declared unit",
        ),
        (
            f"""<logs xmlns="{NAMESPACE}" version="1.4.1.1"><log>
            <indexType>measured depth</indexType><indexCurve>DEPTH</indexCurve>
            <logCurveInfo><mnemonic>DEPTH</mnemonic><unit>m</unit>
            <typeLogData>double</typeLogData></logCurveInfo>
            <logData><mnemonicList>DEPTH</mnemonicList><unitList>m</unitList>
            <data>1,2</data></logData></log></logs>""",
            "has 2 values; expected 1",
        ),
        (
            f"""<logs xmlns="{NAMESPACE}" version="1.4.1.1"><log>
            <indexType>measured depth</indexType><indexCurve>DEPTH</indexCurve>
            <logCurveInfo><mnemonic>DEPTH</mnemonic><unit>m</unit>
            <typeLogData>double</typeLogData></logCurveInfo>
            <logData><mnemonicList>DEPTH</mnemonicList><unitList>m</unitList>
            <data>not-a-number</data></logData></log></logs>""",
            "not valid for double",
        ),
    ],
)
def test_rejects_invalid_witsml(
    tmp_path: Path,
    content: str,
    message: str,
) -> None:
    path = _write_xml(tmp_path, "invalid.xml", content)

    with pytest.raises(WellioError, match=message):
        open_file(path)


def test_rejects_malformed_and_unsafe_xml(tmp_path: Path) -> None:
    malformed = _write_xml(tmp_path, "malformed.xml", "<logs>")
    unsafe = _write_xml(
        tmp_path,
        "unsafe.xml",
        f"""
        <!DOCTYPE logs [<!ENTITY example "expanded">]>
        <logs xmlns="{NAMESPACE}" version="1.4.1.1">&example;</logs>
        """,
    )

    with pytest.raises(WellioError, match="Could not read WITSML"):
        open_file(malformed)
    with pytest.raises(WellioError, match="Could not read WITSML"):
        open_file(unsafe)


def test_witsml_cli_info_curve_and_help() -> None:
    info = RUNNER.invoke(app, ["info", str(SAMPLE)])
    curve = RUNNER.invoke(
        app, ["curve", str(SAMPLE), "ROP", "--rows", "0:2", "--format", "json"]
    )
    help_result = RUNNER.invoke(app, ["extract", "--help"])

    assert info.exit_code == 0
    assert "Version: 1.4.1.1" in info.output
    assert "Log [0]: L001" in info.output
    assert "Rows: 11" in info.output
    assert curve.exit_code == 0
    assert len(json.loads(curve.output)) == 2
    assert help_result.exit_code == 0
    assert "--log" in help_result.output
