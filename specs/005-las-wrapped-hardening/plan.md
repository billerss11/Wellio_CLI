# LAS Wrapped-Data Hardening Plan

## Fixture

- Keep one real medium-sized `WRAP=YES` LAS 2.0 file under the stress fixture
  directory.
- Record its structural expectations and checksum in the specification.

## Validation

- Add one focused parser test for wrapped-data metadata, dimensions, index
  endpoints, and native-array reuse.
- Do not add the stress fixture to every parameterized LAS inspection test.
- Run the focused test, complete test suite, and Ruff.

## Documentation

- Update the README to state that LAS 2.0 verification now includes wrapped
  and unwrapped files.
