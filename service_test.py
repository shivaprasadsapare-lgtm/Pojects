# from src.agents import solidworks_agent
import time
# from src.services.document_service import DocumentService
from src.services.solidworks_connection import SolidWorksConnection
# from agno.os import AgentOS

# from src.services.sketch_service import SketchService

from src.services.feature_service import FeatureService



# agent_os = AgentOS(
#     id="my-first-os",
#     description="My first AgentOS",
#     teams=[solidworks_agent.team],
# )

# app = agent_os.get_app()


sw_connection = SolidWorksConnection().connect()
time.sleep(3)

if __name__ == "__main__":
    try:
        # SketchService(sw_connection).add_dimension(1,1)

        # FeatureService(sw_connection).extrude_boss(0.01)
        # FeatureService(sw_connection).extrude_cut(0.02)
        # FeatureService(sw_connection).revolve()
        # FeatureService(sw_connection).fillet(0.01)
        # FeatureService(sw_connection).revolve_boss()
        # FeatureService(sw_connection).revolve_cut()
        # FeatureService(sw_connection).create_chamfer(0.02)

        # FeatureService(sw_connection).create_fillet(0.002)
        # FeatureService(sw_connection).create_linear_pattern(10, 2)
        # FeatureService(sw_connection).create_mirror()
        FeatureService(sw_connection).create_sweep_boss()
        


        # SketchService(sw_connection).add_relation("symmetric")

        # solidworks_agent.team_rotor.cli_app(stream=True, markdown=True)

        # solidworks_agent.team.cli_app(stream=True, markdown=True)
        # solidworks_agent.openAgent.cli_app(stream=True, markdown=True)





        # agent_os.serve(app="main:app", reload=True)

        # sw_connection = SolidWorksConnection().connect()
        # DocumentService(sw_connection).create_new_drawing()


        # SketchService(sw_connection).insert_sketch()

    except Exception as e:
        error_message = str(e)
        if "503" in error_message or "overload" in error_message.lower():
            print("\n" + "="*60)
            print("[ERROR] API Service Temporarily Overloaded")
            print("="*60)
            print("The Google Gemini API is currently experiencing high load.")
        elif "GOOGLE_API_KEY" in error_message or "API key" in error_message:
            print("\n" + "="*60)
            print("[ERROR] API Key Configuration Issue")
            print("="*60)
            print("Please check your .env file and ensure GOOGLE_API_KEY is set.")
            print("="*60 + "\n")
        else:
            print(f"\n[ERROR] Unexpected error: {e}\n")
            raise