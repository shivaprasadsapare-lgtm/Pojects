# Nozzle Plate Design API

Python class-based API for automating SolidWorks nozzle plate design. Converted from VBA for AI agent integration.

## Structure

```
nozzle_plate/
├── config.py           # Configuration dataclass with JSON support
├── calculator.py       # Calculation functions
├── model_updater.py    # SolidWorks model operations
├── drawing_updater.py  # Drawing annotation updates
├── exporter.py         # PDF/DWG export
└── nozzle_plate_api.py # Main API class
```

## Quick Start

```python
from nozzle_plate import NozzlePlateAPI, DrawingMetadata

# AI agent provides data as dictionary
data = {
    "nozzle_height": 33,
    "pitch_circle": 650,
    "sheet_thickness": 4,
    "nozzle_passage": 40,
    "base_height": 36.5,
    "nozzle_count_passage1": 54,
    "nozzle_count_passage2": 49,
    "nozzle_count_passage3": 54,
    "assembly_path": "C:\\path\\to\\assembly.SLDASM",
    "drawing_path": "C:\\path\\to\\drawing.SLDDRW"
}

api = NozzlePlateAPI.from_dict(data)

# Full workflow
results = api.run_full_workflow(
    metadata=DrawingMetadata(
        revision_number="A",
        revised_by="AI Agent"
    ),
    export_pdf=True
)
```

## API Methods

### `from_dict(data: dict)`
Create API instance from dictionary

### `from_json(path: str)`
Create API instance from JSON file

### `update_model(assembly_path: str)`
Update SolidWorks assembly model

### `update_drawing(drawing_path: str, metadata: DrawingMetadata)`
Update drawing annotations

### `export(drawing_path: str, pdf: bool, dwg: bool)`
Export to PDF/DWG

### `run_full_workflow(...)`
Execute complete workflow

## Configuration Parameters

- `nozzle_height`: Nozzle height (mm)
- `pitch_circle`: Pitch circle diameter (mm)
- `sheet_thickness`: Sheet thickness (mm)
- `nozzle_passage`: Nozzle passage width (mm)
- `base_height`: Base height (mm)
- `nozzle_count_passage1`: Nozzle count chamber 1
- `nozzle_count_passage2`: Nozzle count chamber 2
- `nozzle_count_passage3`: Nozzle count chamber 3
- `assembly_path`: Path to assembly file (optional)
- `drawing_path`: Path to drawing file (optional)

## Drawing Metadata

- `project_name`: Project name
- `drawing_number`: Drawing number
- `revision_number`: Revision number
- `revised_by`: Revised by
- `revision_description`: Revision description
- `revision_date`: Revision date
- `drawn_by`: Drawn by
- `drawing_date`: Drawing date
