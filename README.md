# SolidWorks Python Connection

Python library for connecting to SolidWorks 2025 using early binding COM automation with `comtypes`.

## Features

- **Early Binding** - Full IntelliSense support and type hints
- **Auto-Start** - Automatically launches SolidWorks if not running
- **Context Manager** - Clean resource management with `with` statements
- **Simple API** - Easy-to-use connection interface
- **Tested** - Verified with SolidWorks 2025 (v33.5.0)

## Requirements

- **Python**: 3.10 or higher (tested with 3.14.0)
- **SolidWorks**: 2025 or compatible version
- **OS**: Windows (SolidWorks is Windows-only)

## Quick Start

### 1. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows (Git Bash/MINGW):
source venv/Scripts/activate
# Windows (CMD):
venv\Scripts\activate.bat
# Windows (PowerShell):
venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Generate Type Libraries (One-time setup)

```bash
python setup/generate_typelibs.py
```

This generates Python wrappers for SolidWorks COM interfaces. Takes 5-10 seconds on first run, then cached permanently.

> **Note:** This step is optional - the connection will auto-generate wrappers on first use if you skip this.

### 4. Test Connection

```bash
python examples/test_connection.py
```

## Usage

### Method 1: Context Manager (Recommended)

```python
from src.solidworks_connection import SolidWorksConnection

with SolidWorksConnection(visible=True) as sw:
    # SolidWorks is connected
    version = sw.RevisionNumber()
    print(f"SolidWorks Version: {version}")

    doc_count = sw.GetDocumentCount()
    print(f"Open documents: {doc_count}")

# SolidWorks connection automatically cleaned up
```

### Method 2: Simple Function

```python
from src.solidworks_connection import connect_to_solidworks

sw = connect_to_solidworks(visible=True)
version = sw.RevisionNumber()
print(f"Version: {version}")
```

### Method 3: Manual Control

```python
from src.solidworks_connection import SolidWorksConnection

conn = SolidWorksConnection(visible=True)
sw = conn.connect()

# Use SolidWorks
print(f"Connected: {conn.is_connected}")

# Clean up
conn.disconnect()
```

## Project Structure

```
build_agin_to_test_it/
├── src/
│   ├── __init__.py
│   └── solidworks_connection.py    # Main connection class
├── examples/
│   └── test_connection.py          # Usage examples & tests
├── setup/
│   ├── __init__.py
│   ├── generate_typelibs.py        # Type library generator
│   └── README.md                   # Setup documentation
├── requirements.txt                 # Dependencies
├── .gitignore
└── README.md                        # This file
```

## API Reference

### `SolidWorksConnection` Class

**Parameters:**
- `visible` (bool): Show SolidWorks window if True, hidden if False. Default: True

**Methods:**
- `connect()` - Connect to SolidWorks (auto-starts if needed)
- `disconnect()` - Clean up connection
- `is_connected` - Property to check connection status

**Context Manager:**
- Supports `with` statement for automatic resource management

### `connect_to_solidworks()` Function

Simple function for quick scripts.

**Parameters:**
- `visible` (bool): Show SolidWorks window. Default: True

**Returns:**
- SolidWorks application object

## Deployment to New Machines

When deploying to a new machine:

```bash
# 1. Clone/copy the project
git clone <your-repo>
cd build_agin_to_test_it

# 2. Create virtual environment
python -m venv venv
source venv/Scripts/activate  # On Windows Git Bash

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Generate wrappers
python setup/generate_typelibs.py

# 5. Run your scripts
python your_script.py
```

The wrappers will auto-generate on first connection if you skip step 4.

## Troubleshooting

### "Failed to connect to SolidWorks"

- Ensure SolidWorks is installed
- Try launching SolidWorks manually first
- Run Python as administrator

### "Type library error"

```bash
# Clear cache and regenerate
python -m comtypes.clear_cache
python setup/generate_typelibs.py
```

### Slow first connection

- Normal - comtypes generates wrappers on first run (~5-10 seconds)
- Subsequent connections are instant

## Notes

- **Connection Behavior**: Does not close SolidWorks on disconnect to avoid losing work
- **Wrapper Cache**: Stored in system Python packages, not in project
- **Version Compatibility**: Tested with SolidWorks 2025, should work with 2023+
- **Early Binding**: Full type hints and IntelliSense support via comtypes

## Next Steps

This is a **connection layer only** - perfect foundation for:
- AI agents for SolidWorks automation
- Batch processing scripts
- Custom automation tools
- Design validation systems

## License

[Your License]

## Contributing

[Your Contribution Guidelines]
# Pojects
# Pojects
