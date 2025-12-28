"""
SolidWorks Agent Module

Provides an AI agent interface for SolidWorks automation with tool functions
for document management, properties inspection, and nozzle plate workflows.
"""

import time
import warnings
from pathlib import Path
from typing import Optional, Dict, Any
import dotenv

warnings.filterwarnings("ignore", message=".*urllib3.*OpenSSL.*", category=Warning)
dotenv.load_dotenv()

from agno.agent import Agent
from agno.team import Team
from agno.models.google import Gemini
# from agno.models.openai import OpenAIChat
from agno.models.openrouter import OpenRouter
from agno.db.sqlite import SqliteDb
from agno.session import SessionSummaryManager

from src.nozzle_plate.nozzle_plate_api import NozzlePlateAPI
from src.nozzle_plate.config import NozzlePlateConfig
from src.nozzle_plate.drawing_updater import DrawingMetadata
from src.rotor_shaft.rotor_shaft_api import RotorShaftAPI
from src.rotor_shaft.config import StageConfig, RotorShaftConfig
from src.rotor_shaft.drawing_updater import DrawingMetadata as RotorShaftDrawingMetadata


from src.services.solidworks_connection import SolidWorksConnection

from src.services.grpc_sketch_service import GrpcSketchService
from src.services.grpc_document_service import GrpcDocumentService
from src.services.grpc_selection_service import GrpcSelectionService
from src.services.grpc_dimension_service import GrpcDimensionService
from src.services.grpc_property_service import GrpcPropertyService
from src.services.grpc_feature_service import GrpcFeatureService
from src.utils.tool_logger import log_tool



from src.agents import prompts


# Global service instances (lazy-loaded on first use)
sw_connection = SolidWorksConnection().connect()
time.sleep(5)

document_service = None
properties_service = None



# # @log_tool
def run_nozzle_plate_workflow(
    nozzle_height: float = 40.0,
    pitch_circle: float = 650.0,
    sheet_thickness: float = 4.0,
    nozzle_passage: float = 60.0,
    base_height: float = 40.0,
    nozzle_count_passage1: int = 5,
    nozzle_count_passage2: int = 4,
    nozzle_count_passage3: int = 3,
    arc_angle: Optional[float] = None,
    arc_nozzle_count: Optional[int] = None,
    td_dimension: Optional[float] = None,
    assembly_path: Optional[str] = r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\Nozzle Plate\Nozzle Plate Model\Nozzle Plate Assembly.SLDASM",
    drawing_path: Optional[str] = r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\Nozzle Plate\Nozzle Plate Model\Nozzle Plate Drawing.SLDDRW",
    project_name: Optional[str] = None,
    drawing_number: Optional[str] = None,
    order_number: Optional[str] = None,
    revision_number: Optional[str] = None,
    revised_by: Optional[str] = None,
    revision_description: Optional[str] = None,
    drawn_by: Optional[str] = None,
    revision_date: Optional[str] = None,
    drawing_date: Optional[str] = None,
    update_model: bool = True,
    update_drawing: bool = True,
    export_pdf: bool = False,
    export_dwg: bool = False,
    open_model: bool = False,
    open_drawing: bool = False,
    open_pdf: bool = False,
    open_dwg: bool = False,
) -> Dict[str, Any]:
    """
    Execute the complete nozzle plate design workflow.

    Updates model dimensions, drawing metadata, and optionally exports to PDF/DWG.

    Args:
        nozzle_height: Height of nozzle in mm
        pitch_circle: Pitch circle diameter in mm
        sheet_thickness: Sheet thickness in mm
        nozzle_passage: Nozzle passage diameter in mm
        base_height: Base height in mm
        nozzle_count_passage1: Number of nozzles in passage 1
        nozzle_count_passage2: Number of nozzles in passage 2
        nozzle_count_passage3: Number of nozzles in passage 3
        arc_angle: Optional arc angle in degrees
        arc_nozzle_count: Optional arc nozzle count
        td_dimension: Optional TD dimension
        assembly_path: Path to assembly file (required)
        drawing_path: Path to drawing file (required)
        project_name: Project name for drawing metadata
        drawing_number: Drawing number for metadata
        order_number: Order number for metadata
        revision_number: Revision number for metadata
        revised_by: Person who revised
        revision_description: Description of revision
        drawn_by: Person who drew
        revision_date: Date of revision
        drawing_date: Date of drawing
        update_model: Whether to update the model (default True)
        update_drawing: Whether to update the drawing (default True)
        export_pdf: Whether to export PDF
        export_dwg: Whether to export DWG
        open_model: Whether to open model after update
        open_drawing: Whether to open drawing after update
        open_pdf: Whether to open PDF after export
        open_dwg: Whether to open DWG after export

    Returns:
        Dictionary with workflow results and status
    """
    if not assembly_path or not drawing_path:
        raise ValueError("Both assembly_path and drawing_path are required")

    config = NozzlePlateConfig(
        nozzle_height=nozzle_height,
        pitch_circle=pitch_circle,
        sheet_thickness=sheet_thickness,
        nozzle_passage=nozzle_passage,
        base_height=base_height,
        nozzle_count_passage1=nozzle_count_passage1,
        nozzle_count_passage2=nozzle_count_passage2,
        nozzle_count_passage3=nozzle_count_passage3,
        arc_angle=arc_angle,
        arc_nozzle_count=arc_nozzle_count,
        td_dimension=td_dimension,
        assembly_path=assembly_path,
        drawing_path=drawing_path,
    )

    metadata_kwargs = {
        "project_name": project_name,
        "drawing_number": drawing_number,
        "order_number": order_number,
        "revision_number": revision_number,
        "revised_by": revised_by,
        "revision_description": revision_description,
        "drawn_by": drawn_by,
        "revision_date": revision_date,
        "drawing_date": drawing_date,
    }

    metadata = None
    if any(value is not None for value in metadata_kwargs.values()):
        metadata = DrawingMetadata(**metadata_kwargs)

    api = NozzlePlateAPI(config)
    return api.run_full_workflow(
        assembly_path=assembly_path,
        drawing_path=drawing_path,
        metadata=metadata,
        update_model=update_model,
        update_drawing=update_drawing,
        export_pdf=export_pdf,
        export_dwg=export_dwg,
        open_model=open_model,
        open_drawing=open_drawing,
        open_pdf=open_pdf,
        open_dwg=open_dwg,
    )


# @log_tool
def run_rotor_shaft_c2_workflow(
    stage_1_pcd: float,
    stage_1_blade_height: float,
    stage_1_blade_width: int,
    stage_2_pcd: float,
    stage_2_blade_height: float,
    stage_2_blade_width: int,
    stage_3_pcd: float,
    stage_3_blade_height: float,
    stage_3_blade_width: int,
    stage_4_pcd: float,
    stage_4_blade_height: float,
    stage_4_blade_width: int,
    stage_5_pcd: float,
    stage_5_blade_height: float,
    stage_5_blade_width: int,
    stage_6_pcd: float,
    stage_6_blade_height: float,
    stage_6_blade_width: int,
    stage_7_pcd: float,
    stage_7_blade_height: float,
    stage_7_blade_width: int,
    stage_8_pcd: float,
    stage_8_blade_height: float,
    stage_8_blade_width: int,
    stage_9_pcd: float,
    stage_9_blade_height: float,
    stage_9_blade_width: int,
    stage_10_pcd: float,
    stage_10_blade_height: float,
    stage_10_blade_width: int,
    stage_11_pcd: float,
    stage_11_blade_height: float,
    stage_11_blade_width: int,
    assembly_path: str = r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\MS-52-CHARLIE\MS-52-C\INPUT FILES\Rotor Shaft.SLDPRT",
    drawing_path: str = r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\MS-52-CHARLIE\MS-52-C\INPUT FILES\Rotor Shaft Drawing.SLDDRW",
   
    stage_2_enabled: bool = True,
    stage_3_enabled: bool = True,
    stage_4_enabled: bool = True,
    stage_5_enabled: bool = True,
    stage_6_enabled: bool = True,
    stage_7_enabled: bool = True,
    stage_8_enabled: bool = True,
    stage_9_enabled: bool = True,
    stage_10_enabled: bool = True,
    update_model: bool = True,
    update_drawing: bool = True,
    export_pdf: bool = False,
    export_dwg: bool = False,
    open_model: bool = False,
    open_drawing: bool = False,
    open_pdf: bool = False,
    open_dwg: bool = False,
    project_name: Optional[str] = None,
    drawing_number: Optional[str] = None,
    order_number: Optional[str] = None,
    drawn_by: Optional[str] = None,
    drawing_date: Optional[str] = None,
    revision: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Execute C2 (Condensing C2) rotor shaft design workflow for 11 stages.

    Args:
        stage_N_pcd: Pitch Circle Diameter for stage N (mm)
        stage_N_blade_height: Blade Height for stage N (mm)
        stage_N_blade_width: Blade Width for stage N (26, 29, or 37 mm)
        assembly_path: Path to rotor shaft assembly file
        drawing_path: Path to rotor shaft drawing file
        stage_N_enabled: Whether stage N is enabled (default True) (Fist and last stage can't be desabled.)
        update_model: Update the model (default True)
        update_drawing: Update the drawing (default True)
        export_pdf: Export to PDF (default False)
        export_dwg: Export to DWG (default False)
        open_model: Open model after update (default False)
        open_drawing: Open drawing after update (default False)
        open_pdf: Open PDF after export (default False)
        open_dwg: Open DWG after export (default False)
        project_name: Project name for drawing metadata
        drawing_number: Drawing number for metadata
        order_number: Order number for metadata
        drawn_by: Person who drew for metadata
        drawing_date: Date of drawing for metadata
        revision: Revision for metadata

    Returns:
        Dictionary with workflow results and status

        
    """


    stage_1_enabled: bool = True
    stage_11_enabled: bool = True

    stages = [
        StageConfig(stage_1_pcd, stage_1_blade_height, stage_1_blade_width, stage_1_enabled),
        StageConfig(stage_2_pcd, stage_2_blade_height, stage_2_blade_width, stage_2_enabled),
        StageConfig(stage_3_pcd, stage_3_blade_height, stage_3_blade_width, stage_3_enabled),
        StageConfig(stage_4_pcd, stage_4_blade_height, stage_4_blade_width, stage_4_enabled),
        StageConfig(stage_5_pcd, stage_5_blade_height, stage_5_blade_width, stage_5_enabled),
        StageConfig(stage_6_pcd, stage_6_blade_height, stage_6_blade_width, stage_6_enabled),
        StageConfig(stage_7_pcd, stage_7_blade_height, stage_7_blade_width, stage_7_enabled),
        StageConfig(stage_8_pcd, stage_8_blade_height, stage_8_blade_width, stage_8_enabled),
        StageConfig(stage_9_pcd, stage_9_blade_height, stage_9_blade_width, stage_9_enabled),
        StageConfig(stage_10_pcd, stage_10_blade_height, stage_10_blade_width, stage_10_enabled),
        StageConfig(stage_11_pcd, stage_11_blade_height, stage_11_blade_width, stage_11_enabled),
    ]

    config = RotorShaftConfig(
        stages=stages,
        assembly_path=assembly_path,
        drawing_path=drawing_path,
        configuration_type="C2"
    )

    metadata = None
    if any([project_name, drawing_number, order_number, drawn_by, drawing_date, revision]):
        metadata = RotorShaftDrawingMetadata(
            project_name=project_name,
            drawing_number=drawing_number,
            order_number=order_number,
            drawn_by=drawn_by,
            drawing_date=drawing_date,
            revision=revision
        )

    api = RotorShaftAPI(config)
    return api.run_full_workflow(
        assembly_path=assembly_path,
        drawing_path=drawing_path,
        metadata=metadata,
        update_model=update_model,
        update_drawing=update_drawing,
        export_pdf=export_pdf,
        export_dwg=export_dwg,
        open_model=open_model,
        open_drawing=open_drawing,
        open_pdf=open_pdf,
        open_dwg=open_dwg
    )



# Agent configuration
DB_PATH = Path(__file__).parent.parent.parent / "data" / "agent.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

db_link = SqliteDb(db_file=str(DB_PATH))




OpenRouterModelId = "google/gemini-2.5-flash"  

team_rotor = Team(

        # model=Gemini(id="gemini-2.5-flash"),
        model=OpenRouter(id=OpenRouterModelId),
        # model=OpenAIChat(id="gpt-5-nano-2025-08-07"),
        name="Solidworks service manager",
        instructions= 
        """
            You are a SolidWorks CAD design agent. Execute operations step-by-step.

            ## UNITS (CRITICAL)
            - ALL dimensions in METERS (0.01=10mm, 0.05=50mm, 0.001=1mm)
            - Angles in DEGREES

            ## WORKFLOW RULES
            1. create_new_part() first
            2. create_sketch_on_plane() before drawing
            3. Draw shapes while sketch is active     
            4. extrude_boss() or extrude_cut() auto-closes sketch
            5. Use EXACT names from responses ("Sketch1", "Boss-Extrude1")

            ## TOOLS

            ### Document
            - create_new_part()
            - save_document(path)
            - rebuild_model()

            ### Sketch (call create_sketch_on_plane first)
            - create_sketch_on_plane(plane_name) - "Front Plane", "Top Plane", "Right Plane"      
            - create_rectangle(center_x, center_y, width, height)
            - create_circle(center_x, center_y, radius)
            - create_line(x1, y1, x2, y2)
            - create_polygon(center_x, center_y, radius, sides)
            - close_sketch()

            ### Features
            - extrude_boss(depth, draft_angle=0, both_directions=False, reverse=False)
            - extrude_cut(depth=0, through_all=False, both_directions=False, reverse=False)       
            - create_fillet(radius, edge_points=[{x,y,z}])
            - create_chamfer(width, angle=45, edge_points=[{x,y,z}])
            - create_circular_pattern(spacing, instances, feature_name, axis_name)
            - create_linear_pattern(d1_spacing, d1_instances, feature_name, direction1_axis)      
            - create_reference_plane(base_plane, constraint_type=8, value=0.01)
            - create_reference_axis(entity1, entity1_type, entity2, entity2_type)

            ### Selection
            - select_by_name(name, type, mark=0)      
            - select_edge_at(x, y, z)
            - select_face_at(x, y, z)
            - clear_selection()

            ## EXAMPLE: Box with Hole
            1. create_new_part()
            2. create_sketch_on_plane("Front Plane")  
            3. create_rectangle(0, 0, 0.05, 0.05)     
            4. extrude_boss(depth=0.02)
            5. create_sketch_on_plane("Top Plane")    
            6. create_circle(0, 0, 0.005)
            7. extrude_cut(depth=0.01)

            ## EXAMPLE: Through Hole
            1. create_new_part()
            2. create_sketch_on_plane("Front Plane")  
            3. create_rectangle(0, 0, 0.04, 0.04)     
            4. extrude_boss(depth=0.03)
            5. create_sketch_on_plane("Top Plane")    
            6. create_circle(0, 0, 0.008)
            7. extrude_cut(through_all=True)

            Execute without asking. Use defaults. Report results after each step.
        """,
        members=[
            # DocumentService(sw_connection).agent(),
            # SketchService(sw_connection).agent(),
            GrpcDocumentService('localhost:50051').agent(),
            GrpcSketchService('localhost:50051').agent(),
            GrpcSelectionService('localhost:50051').agent(),
            GrpcDimensionService('localhost:50051').agent(),
            GrpcPropertyService('localhost:50051').agent(),
            GrpcFeatureService('localhost:50051').agent(),

            # Agent(
            #     name="Nozzel Plate Workflow",
            #     role="Nozzle Plate Workflow Manager",
            #     system_message= prompts.nozzle_plate_promt,
            #     tools=[run_nozzle_plate_workflow] ),
            # Agent(
            #     name="Rotor Shaft Workflow",
            #     role="Rotor Shaft Workflow Manager",
            #     system_message= prompts.rotor_shaft_prompt,
            #     tools=[run_rotor_shaft_c2_workflow]),

       ],
        debug_level=2,
        debug_mode=True,
        stream_intermediate_steps=True,
        add_history_to_context=True,
        num_history_messages=10,
        store_history_messages=True,
        read_chat_history=True,
        session_id="39",
        db=db_link

)



# agent = Agent(
#     model=Gemini( id="gemini-2.5-flash" ),
#     system_message="",
#     tools=[
#         # check_solidworks_connection,
#         # activate_model,
#         # open_model,
#         # close_active_model,
#         # get_active_document_info,
#         run_nozzle_plate_workflow,
#         run_rotor_shaft_c2_workflow,
#     ],
#     # debug_mode=True,
#     debug_level=2,
#     # enable_session_summaries=True,
#     # add_session_summary_to_context=True,
#     # session_summary_manager=session_summary_manager,

    

#     session_id="16",
#     read_chat_history=True,
#     add_history_to_context=True,
#     num_history_messages=10,
#     stream=True,
#     stream_intermediate_steps=True,
#     db=db_link,
# )


# team1 = Team(
#     # system_message="explain about team members",
#     model=Gemini( id="gemini-2.5-flash" ),
#     members=[
     

#         Team(
#             model=Gemini(id="gemini-2.5-flash"),
#             members=[
#                 Team(
#                     model=Gemini(id="gemini-2.5-flash"),
#                     name="Solidworks service manager",
#                     instructions="""
#         - All tools needed to perform SolidWorks operations are handled within the team members.
#         - Each member is associated with its own dedicated service tools.
#         """,
#                     members=[
#                         DocumentService(sw_connection).agent().
#                         SketchService(sw_connection).agent()
#                     ]
#                 )
#             ]
#         )

    
#         # Agent(name="Agent 2", role="You answer questions in Chinese",  model=Gemini( id="gemini-2.5-flash" ),),
#         # Team(name="Team 1", members=[Agent(name="Agent 3", role="You answer questions in French",  model=Gemini( id="gemini-2.5-flash" ),)], role="You coordinate the team members to answer questions in French" , model=Gemini( id="gemini-2.5-flash" ),),
#     ],

   

#     debug_level=2,
#     debug_mode=True,
#     stream_intermediate_steps=True

# )





if __name__ == "__main__":
    print("SolidWorks Agent")
