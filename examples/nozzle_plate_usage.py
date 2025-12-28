import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.nozzle_plate import NozzlePlateAPI, NozzlePlateConfig, DrawingMetadata


def example_1_from_dict():
    """Example: AI agent passes data as dictionary"""
    ai_generated_data = {
        "nozzle_height": 40, # (10 - 40 )
        "pitch_circle": 650,
        "sheet_thickness": 4, 
        "nozzle_passage": 60, # (40 - 60)
        "base_height": 40,  # (30 - 40)
        "nozzle_count_passage1": 5, # (1 - 8)
        "nozzle_count_passage2": 4,  # Max allowed is 3 with nozzle_passage=80 
        "nozzle_count_passage3": 5, # (1 - 8)
        "assembly_path": r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\Nozzle Plate\Nozzle Plate Model\Nozzle Plate Assembly.SLDASM",
        "drawing_path": r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\Nozzle Plate\Nozzle Plate Model\Nozzle Plate Drawing.SLDDRW"
    }

    api = NozzlePlateAPI.from_dict(ai_generated_data)

    metadata = DrawingMetadata( 
        project_name="Nozzle Plate Project",
        drawing_number="NP-001",
        revision_number="A",
        revised_by="AI Agent",
        revision_description="Initial design",
        revision_date="2025-11-10"
    )

    results = api.run_full_workflow(
        metadata=metadata,
        export_pdf=False,
        export_dwg=False,
        open_model=True,
        open_drawing=False,
        open_pdf=False,
        open_dwg=False
    )

    print(f"Model updated: {results['model_updated']}")
    print(f"Drawing updated: {results['drawing_updated']}")
    print(f"Export results: {results['exports']}")
    print(f"Opened assets: {results['opened']}")


def example_2_from_json():
    """Example: AI agent saves JSON and loads it"""
    config = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=8,  # Fixed: max allowed is 8 based on geometry
        nozzle_count_passage2=7,  # Fixed: max allowed is 7 based on geometry
        nozzle_count_passage3=8,  # Fixed: max allowed is 8 based on geometry
        assembly_path=r"C:\path\to\assembly.SLDASM",
        drawing_path=r"C:\path\to\drawing.SLDDRW"
    )

    config.to_json("nozzle_config.json")

    api = NozzlePlateAPI.from_json("nozzle_config.json")
    api.update_model()


def example_3_step_by_step():
    """Example: AI agent controls each step"""
    config_dict = {
        "nozzle_height": 33,
        "pitch_circle": 650,
        "sheet_thickness": 4,
        "nozzle_passage": 40,
        "base_height": 36.5,
        "nozzle_count_passage1": 8,  # Fixed: max allowed is 8 based on geometry
        "nozzle_count_passage2": 7,  # Fixed: max allowed is 7 based on geometry
        "nozzle_count_passage3": 8   # Fixed: max allowed is 8 based on geometry
    }

    api = NozzlePlateAPI.from_dict(config_dict)

    api.update_model(assembly_path=r"C:\path\to\assembly.SLDASM")

    metadata = DrawingMetadata(
        revision_number="B",
        revision_description="Updated design"
    )
    api.update_drawing(
        drawing_path=r"C:\path\to\drawing.SLDDRW",
        metadata=metadata
    )

    api.export(
        drawing_path=r"C:\path\to\drawing.SLDDRW",
        pdf=True,
        pdf_path=r"C:\output\nozzle_plate.PDF"
    )


if __name__ == "__main__":
    print("Example 1: From dictionary")
    example_1_from_dict()



