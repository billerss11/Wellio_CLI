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
   LAS           DLIS        WITSML
 lasio         dlisio        XML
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
        witsml/
            v1411.py
            v20.py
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
