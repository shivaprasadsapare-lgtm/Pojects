import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.rotor_shaft import RotorShaftAPI, StageConfig, RotorShaftConfig
from src.rotor_shaft.drawing_updater import DrawingMetadata


def example_1_using_defaults():
    """Example: Using default C2 configuration values"""
    stages = [
        StageConfig(pcd=508.0, blade_height=16.5, blade_width=26 , enabled=True ),
        StageConfig(pcd=530.0, blade_height=21.0, blade_width=26 , enabled=True ),
        StageConfig(pcd=530.0, blade_height=24.5, blade_width=26 , enabled=True ),
        StageConfig(pcd=530.0, blade_height=22.5, blade_width=26 , enabled=True ),
        StageConfig(pcd=530.0, blade_height=26.5, blade_width=26 , enabled=True ),
        StageConfig(pcd=530.0, blade_height=33.5, blade_width=26 , enabled=True ),
        StageConfig(pcd=530.0, blade_height=47.0, blade_width=26 , enabled=True ),
        StageConfig(pcd=530.0, blade_height=55.0, blade_width=26 , enabled=False ),
        StageConfig(pcd=530.0, blade_height=63.0, blade_width=26 , enabled=True ),
        StageConfig(pcd=530.0, blade_height=67.5, blade_width=26 , enabled=True ),
        StageConfig(pcd=550.0, blade_height=77.0, blade_width=26 , enabled=True ),
    ]


    # stages = [
    #     StageConfig(pcd=508.0, blade_height=16.5, blade_width=26 ),
    #     StageConfig(pcd=530.0, blade_height=21.0, blade_width=26 ),
    #     StageConfig(pcd=530.0, blade_height=24.5, blade_width=26  ),
    #     StageConfig(pcd=530.0, blade_height=22.5, blade_width=26 ),
    #     StageConfig(pcd=530.0, blade_height=26.5, blade_width=26  ),
    #     StageConfig(pcd=530.0, blade_height=33.5, blade_width=26 ),
    #     StageConfig(pcd=530.0, blade_height=47.0, blade_width=26  ),
    #     StageConfig(pcd=530.0, blade_height=55.0, blade_width=26  ),
    #     StageConfig(pcd=530.0, blade_height=63.0, blade_width=26 ),
    #     StageConfig(pcd=530.0, blade_height=67.5, blade_width=26  ),
    #     StageConfig(pcd=550.0, blade_height=77.0, blade_width=26 ),
    # ]


    config = RotorShaftConfig(
        stages=stages,
        assembly_path=r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\src\demo\MS-52 - CHARLIE\MS-52 C\INPUT FILES\Rotor Shaft.SLDPRT",
        drawing_path=r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\src\demo\MS-52 - CHARLIE\MS-52 C\INPUT FILES\Rotor Shaft Drawing.SLDDRW",
        # drawing_path=r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\src\demo\MS-52 - CHARLIE\MS-52 EC\INPUT FILES\Rotor Shaft Drawing.SLDDRW",
        # assembly_path=r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\src\demo\MS-52 - CHARLIE\MS-52 EC\INPUT FILES\Rotor Shaft.SLDPRT",
        configuration_type="C2"
    )

    api = RotorShaftAPI(config)

    results = api.run_full_workflow(
        update_model=True,
        update_drawing=True,
        open_model=True,
        open_drawing=True,
        open_pdf=True,
        open_dwg=True
    )

    print(f"Results: {results}")


def example_2_full_workflow():
    """Example: Complete C2 workflow with all 11 stages"""
    stages = [
        StageConfig(pcd=525.0, blade_height=37.5, blade_width=26, enabled=True),
        StageConfig(pcd=550.0, blade_height=40.0, blade_width=26, enabled=True),
        StageConfig(pcd=575.0, blade_height=42.5, blade_width=29, enabled=False),
        StageConfig(pcd=600.0, blade_height=45.0, blade_width=29, enabled=False),
        StageConfig(pcd=625.0, blade_height=47.5, blade_width=29, enabled=True),
        StageConfig(pcd=650.0, blade_height=50.0, blade_width=37, enabled=False),
        StageConfig(pcd=675.0, blade_height=52.5, blade_width=37, enabled=True),
        StageConfig(pcd=700.0, blade_height=55.0, blade_width=37, enabled=False),
        StageConfig(pcd=725.0, blade_height=57.5, blade_width=37, enabled=True),
        StageConfig(pcd=750.0, blade_height=60.0, blade_width=37, enabled=True),
        StageConfig(pcd=775.0, blade_height=62.5, blade_width=37, enabled=True),
    ]

    config = RotorShaftConfig(
        stages=stages,
        assembly_path=r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\src\demo\MS-52 - CHARLIE\MS-52 C\INPUT FILES\Rotor Shaft.SLDPRT",
        drawing_path=r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\src\demo\MS-52 - CHARLIE\MS-52 C\INPUT FILES\Rotor Shaft Drawing.SLDDRW",
        configuration_type="C2"
    )

    api = RotorShaftAPI(config)

    metadata = DrawingMetadata(
        project_name="Rotor Shaft C2 Project",
        drawing_number="RS-C2-001",
        order_number="ORD-2025-001",
        drawn_by="Engineering Team",
        drawing_date="2025-11-13",
        revision="A"
    )

    results = api.run_full_workflow(
        metadata=metadata,
        update_model=True,
        update_drawing=True,
        export_pdf=False,
        export_dwg=False,
        open_model=True,
        open_drawing=False
    )

    print(f"Model updated: {results['model_updated']}")
    print(f"Drawing updated: {results['drawing_updated']}")
    print(f"Exports: {results['exports']}")
    print(f"Opened: {results['opened']}")


def example_2_selective_stages():
    """Example: Disable specific stages"""
    stages = [
        StageConfig(pcd=525.0, blade_height=37.5, blade_width=26, enabled=True),
        StageConfig(pcd=550.0, blade_height=40.0, blade_width=26, enabled=True),
        StageConfig(pcd=575.0, blade_height=42.5, blade_width=29, enabled=False),
        StageConfig(pcd=600.0, blade_height=45.0, blade_width=29, enabled=True),
        StageConfig(pcd=625.0, blade_height=47.5, blade_width=29, enabled=True),
        StageConfig(pcd=650.0, blade_height=50.0, blade_width=37, enabled=False),
        StageConfig(pcd=675.0, blade_height=52.5, blade_width=37, enabled=True),
        StageConfig(pcd=700.0, blade_height=55.0, blade_width=37, enabled=True),
        StageConfig(pcd=725.0, blade_height=57.5, blade_width=37, enabled=True),
        StageConfig(pcd=750.0, blade_height=60.0, blade_width=37, enabled=True),
        StageConfig(pcd=775.0, blade_height=62.5, blade_width=37, enabled=True),
    ]

    config = RotorShaftConfig(
        stages=stages,
        assembly_path=r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\src\demo\MS-52 - CHARLIE\MS-52 C\INPUT FILES\Rotor Shaft.SLDPRT",
        drawing_path=r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\src\demo\MS-52 - CHARLIE\MS-52 C\INPUT FILES\Rotor Shaft Drawing.SLDDRW",
        configuration_type="C2"
    )

    api = RotorShaftAPI(config)
    results = api.run_full_workflow(
        update_model=True,
        update_drawing=True,
        open_drawing=True
    )

    print(f"Results: {results}")


def example_3_export_only():
    """Example: Export PDF and DWG without updating model"""
    stages = [
        StageConfig(pcd=525.0, blade_height=37.5, blade_width=26) for _ in range(11)
    ]

    config = RotorShaftConfig(
        stages=stages,
        assembly_path=r"C:\path\to\rotor_shaft.SLDPRT",
        drawing_path=r"C:\path\to\rotor_shaft_drawing.SLDDRW",
        configuration_type="C2"
    )

    api = RotorShaftAPI(config)

    export_results = api.export(
        pdf=True,
        dwg=True,
        open_pdf=True,
        open_dwg=False
    )

    print(f"Export results: {export_results}")


def example_4_json_workflow():
    """Example: Save/load configuration from JSON"""
    stages = [
        StageConfig(pcd=525.0 + (i * 25), blade_height=37.5 + (i * 2.5), blade_width=26)
        for i in range(11)
    ]

    config = RotorShaftConfig(
        stages=stages,
        assembly_path=r"C:\path\to\rotor_shaft.SLDPRT",
        drawing_path=r"C:\path\to\rotor_shaft_drawing.SLDDRW",
        configuration_type="C2"
    )

    config.to_json("rotor_shaft_config.json")

    api = RotorShaftAPI.from_json("rotor_shaft_config.json")
    api.update_model(open_after=True)


def example_5_step_by_step():
    """Example: Manual control of each step"""
    stages = [
        StageConfig(pcd=525.0, blade_height=37.5, blade_width=26) for _ in range(11)
    ]

    config = RotorShaftConfig(
        stages=stages,
        assembly_path=r"C:\path\to\rotor_shaft.SLDPRT",
        drawing_path=r"C:\path\to\rotor_shaft_drawing.SLDDRW",
        configuration_type="C2"
    )

    api = RotorShaftAPI(config)

    api.update_model(open_after=False)

    metadata = DrawingMetadata(drawing_number="RS-C2-002", revision="B")
    api.update_drawing(metadata=metadata, open_after=False)

    api.export(pdf=True, dwg=True, open_pdf=True)


if __name__ == "__main__":
    print("Rotor Shaft C2 Workflow Examples")
    print("\nExample 1: Using default C2 configuration")
    example_1_using_defaults()
    # example_2_full_workflow()