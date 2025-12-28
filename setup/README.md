# Setup Scripts

This folder contains utility scripts for setting up the SolidWorks Python connection.

## Scripts

### `generate_typelibs.py`

Generates Python type library wrappers for SolidWorks COM automation with early binding support.

**When to run:**
- **First time setup** on a new machine
- After upgrading SolidWorks to a new version
- If you encounter COM interface errors

**How to run:**
```bash
python setup/generate_typelibs.py
```

**What it does:**
1. Connects to SolidWorks via COM
2. Generates Python wrapper files from SolidWorks type libraries
3. Caches wrappers for future use (instant subsequent runs)
4. Takes 5-10 seconds on first run

**Requirements:**
- SolidWorks must be installed
- Python `comtypes` package installed
- No need to have SolidWorks running (script will start it)

**Where wrappers are stored:**
```
C:\Users\<YourUser>\AppData\Roaming\Python\Python3XX\site-packages\comtypes\gen\
```

**Output files:**
- `SldWorks.py` (~46 KB) - Main SolidWorks API wrapper
- `_83A33D31_27C5...py` (~8 MB) - Full type library (203,000+ lines)

## Troubleshooting

**Error: "Could not find SolidWorks type library files"**
- Ensure SolidWorks is installed
- Verify installation path is correct
- Try running as administrator

**Error: "Failed to create SolidWorks instance"**
- SolidWorks may not be properly registered
- Try launching SolidWorks manually first
- Check Windows COM registration

**Need to regenerate wrappers:**
```bash
# Clear cache and regenerate
python -m comtypes.clear_cache
python setup/generate_typelibs.py
```

## Note

After running `generate_typelibs.py` once, you don't need to run it again unless you upgrade SolidWorks or encounter issues. The connection code will automatically use the cached wrappers.
