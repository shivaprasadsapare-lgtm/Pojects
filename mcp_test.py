# server.py
import time
from mcp.server.fastmcp import FastMCP
from src.services.document_service import DocumentService
from src.services.sketch_service import SketchService
from src.services.solidworks_connection import SolidWorksConnection
from src.services.feature_service import FeatureService

mcp = FastMCP("my_server")


sw_connection = SolidWorksConnection().connect()
time.sleep(3)

doc_service = DocumentService(sw_connection)
methods_to_expose = ['create_new_part', 'close_all_documents', 'save_document']
for method_name in methods_to_expose:
    mcp.tool()(getattr(doc_service, method_name))


doc_service = SketchService(sw_connection)
methods_to_expose = ['create_sketch_on_plane', 'close_sketch', 
                     'create_line', 'create_circle', 'create_arc',
                     'create_rectangle', 'create_polygon']
for method_name in methods_to_expose:
    mcp.tool()(getattr(doc_service, method_name))


feature_service = FeatureService(sw_connection)
methods_to_expose = ['extrude_boss', 'extrude_cut' , 'revolve_boss', 'revolve_cut' , 'create_fillet' , 'create_chamfer' , 'create_mirror', 'create_sweep_boss', 'create_sweep_cut'  ]
for method_name in methods_to_expose:
    mcp.tool()(getattr(feature_service, method_name))


if __name__ == "__main__":
    mcp.run(transport="stdio")


# claude mcp add /Users/bahubalimagadum/Files/Office/Projects/todo_ai_buddy/.venv/bin/python  /Users/bahubalimagadum/Files/Office/Projects/todo_ai_buddy/mcp_test.py
 
 
 
#  claude mcp add --transport stdio mcp_test -- .venv/bin/python mcp_test.py