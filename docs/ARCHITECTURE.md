# Wellio Architecture

## Overview

The system is divided into independent layers.

```
                CLI
                 |
                 |
             wellio-core
                 |
    -----------------------------
    |             |             |
   LAS           DLIS        WITSML 1.4.1.1
 lasio         dlisio        defused XML
                 |
                 |
          Common Data Model
                 |
       CSV / JSON / Parquet
```

## Core Package

The core library provides:

- format detection
- file loading
- common data structures
- exporters

Example:

```python
from wellio import open_log

dataset = open_log("well.dlis")

print(dataset.curves)
```

## Parser Adapters

Each format has an independent adapter.

Example:

```
wellio/
    parsers/
        las.py
        dlis.py
        witsml.py
```

The adapters convert source files into the common model.

## Common Model

The model should represent:

- Well
- Wellbore
- Log
- Curve
- Index
- Data
- Metadata

LAS metadata sections are stored as ordered groups of items rather than maps.
This preserves repeated mnemonics and raw text sections. The native parser
object remains available for format-specific access.

A WITSML XML document maps to one `WellLogFile`. Each native `log` element is
kept separate as one logical entry containing one `Dataset`; the full XML tree
is retained on the file model. WITSML 2.x requires a separate future adapter
because its ChannelSet and bulk-data structures differ from 1.4.1.1.

Tabular conversion is lazy. Reading a file does not create a Pandas DataFrame;
interfaces request one only when selecting, analyzing, or exporting data.

However, native information must remain available.

Example:

```
Dataset
 |
 +-- normalized
 |
 +-- native
       |
       +-- DLIS objects
       +-- WITSML structures
```

## Future GUI

A future application can use:

```
Vue/React/Electron
          |
          |
     Local API
          |
          |
    wellio-core
```

The parser layer should not require redesign.

## Dependency Rules

Allowed:

CLI -> Core
API -> Core
GUI -> Core

Forbidden:

Core -> CLI
Core -> GUI
Parser -> UI
