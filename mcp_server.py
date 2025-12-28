"""
SolidWorks MCP Server
Exposes SolidWorks gRPC tools to Claude via MCP protocol
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'grpc_generated'))

from mcp.server.fastmcp import FastMCP
from src.services.grpc_document_service import GrpcDocumentService
from src.services.grpc_sketch_service import GrpcSketchService
from src.services.grpc_feature_service import GrpcFeatureService
from src.services.grpc_selection_service import GrpcSelectionService

# Initialize MCP server
mcp = FastMCP("SolidWorks")

# Initialize gRPC services
doc_service = GrpcDocumentService()
sketch_service = GrpcSketchService()
feature_service = GrpcFeatureService()
selection_service = GrpcSelectionService()


# ========== Document Tools ==========

@mcp.tool()
def create_new_part(file_path: str = "") -> dict:
    """Create a new SolidWorks part document. Optionally save to file_path."""
    return doc_service.create_new_part(file_path)


@mcp.tool()
def save_document(file_path: str, file_type: str = "SLDPRT") -> dict:
    """Save active document. file_type: SLDPRT, STEP, IGES, STL, PDF, DWG"""
    return doc_service.save_document(file_path, file_type)


@mcp.tool()
def close_document(save: bool = False) -> dict:
    """Close active document"""
    return doc_service.close_document(save)


# ========== Sketch Tools ==========

@mcp.tool()
def create_sketch_on_plane(plane_name: str = "Front Plane") -> dict:
    """Create sketch on plane: 'Front Plane', 'Top Plane', 'Right Plane', or 'Plane1' etc."""
    return sketch_service.create_sketch_on_plane(plane_name)


@mcp.tool()
def close_sketch() -> dict:
    """Close active sketch. Returns sketch_name (e.g., 'Sketch1') for sweep operations."""
    return sketch_service.close_sketch()


@mcp.tool()
def create_line(name: str, x1: float, y1: float, x2: float, y2: float, construction: bool = False) -> dict:
    """Create line in active sketch. Coordinates in METERS."""
    return sketch_service.create_line(name, x1, y1, x2, y2, construction)


@mcp.tool()
def create_circle(name: str, center_x: float, center_y: float, radius: float) -> dict:
    """Create circle in active sketch. Coordinates and radius in METERS."""
    return sketch_service.create_circle(name, center_x, center_y, radius)


@mcp.tool()
def create_rectangle(name: str, center_x: float, center_y: float, width: float, height: float) -> dict:
    """Create center rectangle. Coordinates and dimensions in METERS."""
    return sketch_service.create_rectangle(name, center_x, center_y, width, height)


@mcp.tool()
def create_polygon(name: str, sides: int, center_x: float, center_y: float, radius: float, inscribed: bool = True) -> dict:
    """Create polygon (3-100 sides). Coordinates in METERS."""
    return sketch_service.create_polygon(name, sides, center_x, center_y, radius, inscribed)


@mcp.tool()
def create_arc(name: str, start_x: float, start_y: float, end_x: float, end_y: float, mid_x: float, mid_y: float) -> dict:
    """Create 3-point arc. Coordinates in METERS."""
    return sketch_service.create_arc(name, (start_x, start_y, 0), (end_x, end_y, 0), (mid_x, mid_y, 0))


# ========== Sketch Constraints Tools ==========

@mcp.tool()
def select_sketch_segment_at(x: float, y: float, z: float = 0, append: bool = False) -> dict:
    """Select sketch segment at coordinates. REQUIRED before add_relation or add_dimension."""
    return sketch_service.select_sketch_segment_at(x, y, z, append)


@mcp.tool()
def add_relation(relation_type: str) -> dict:
    """Add relation to SELECTED sketch entities. Types: HORIZONTAL, VERTICAL, COINCIDENT, PARALLEL, PERPENDICULAR, TANGENT, CONCENTRIC, EQUAL"""
    return sketch_service.add_relation(relation_type)


@mcp.tool()
def add_dimension(value: float, position_x: float = 0.02, position_y: float = 0.02) -> dict:
    """Add dimension to SELECTED entity and set value in METERS. Select entity first with select_sketch_segment_at."""
    return sketch_service.add_dimension(value=value, position_x=position_x, position_y=position_y)


# ========== Feature Tools ==========

@mcp.tool()
def extrude_boss(depth: float, direction: str = "MID", draft_angle: float = 0.0) -> dict:
    """Extrude sketch to create solid. depth in METERS. direction: MID, FORWARD, BACKWARD"""
    return feature_service.extrude_boss(depth, direction, draft_angle)


@mcp.tool()
def extrude_cut(depth: float, direction: str = "MID", draft_angle: float = 0.0) -> dict:
    """Extrude cut from sketch. depth in METERS. direction: MID, FORWARD, BACKWARD"""
    return feature_service.extrude_cut(depth, direction, draft_angle)


@mcp.tool()
def create_fillet(radius: float, edge_points: list = None) -> dict:
    """Create fillet. radius in METERS. edge_points: [[x,y,z], ...] to select edges."""
    return feature_service.create_fillet(radius, edge_points)


@mcp.tool()
def create_chamfer(width: float, edge_points: list = None) -> dict:
    """Create chamfer. width in METERS. edge_points: [[x,y,z], ...] to select edges."""
    return feature_service.create_chamfer(width, edge_points=edge_points)


@mcp.tool()
def create_shell(thickness: float, face_points: list = None) -> dict:
    """Create shell. thickness in METERS. face_points: [[x,y,z], ...] for faces to remove."""
    return feature_service.create_shell(thickness, face_points=face_points)


@mcp.tool()
def create_mirror(feature_name: str, mirror_plane: str = "Right Plane") -> dict:
    """Mirror feature across plane. feature_name: 'Boss-Extrude1', mirror_plane: 'Right Plane'"""
    return feature_service.create_mirror(feature_name, mirror_plane)


@mcp.tool()
def create_linear_pattern(d1_spacing: float, d1_instances: int, feature_name: str,
                          direction1_axis: str = "X", d2_spacing: float = 0, d2_instances: int = 1) -> dict:
    """Create linear pattern. Spacing in METERS. direction1_axis: X, Y, Z"""
    return feature_service.create_linear_pattern(d1_spacing, d1_instances, feature_name,
                                                  direction1_axis, d2_spacing, d2_instances)


@mcp.tool()
def create_circular_pattern(spacing: float, instances: int, feature_name: str, axis_name: str = "Axis1") -> dict:
    """Create circular pattern. spacing in DEGREES. axis_name from create_reference_axis."""
    return feature_service.create_circular_pattern(spacing, instances, feature_name, axis_name)


@mcp.tool()
def create_sweep_boss(profile_name: str, path_name: str) -> dict:
    """Create sweep. Use sketch_name from close_sketch() for profile and path."""
    return feature_service.create_sweep_boss(profile_name, path_name)


@mcp.tool()
def create_reference_plane(offset: float = 0.01, base_plane: str = "Front Plane") -> dict:
    """Create reference plane. offset in METERS from base_plane."""
    return feature_service.create_reference_plane(offset, base_plane)


@mcp.tool()
def create_reference_axis(axis_type: str = "TWO_PLANES", plane1: str = "Front Plane", plane2: str = "Right Plane") -> dict:
    """Create reference axis. axis_type: TWO_PLANES, CYLINDRICAL. Returns axis_name for patterns."""
    return feature_service.create_reference_axis(axis_type, plane1, plane2)


# ========== Selection Tools ==========

@mcp.tool()
def select_edge_at(x: float, y: float, z: float, mark: int = 0, append: bool = False) -> dict:
    """Select edge at coordinates (METERS). mark for feature operations, append for multi-select."""
    return selection_service.select_edge_at(x, y, z, mark, append)


@mcp.tool()
def select_face_at(x: float, y: float, z: float, mark: int = 0, append: bool = False) -> dict:
    """Select face at coordinates (METERS). mark for feature operations, append for multi-select."""
    return selection_service.select_face_at(x, y, z, mark, append)


@mcp.tool()
def select_vertex_at(x: float, y: float, z: float, mark: int = 0, append: bool = False) -> dict:
    """Select vertex at coordinates (METERS)."""
    return selection_service.select_vertex_at(x, y, z, mark, append)


@mcp.tool()
def clear_selection() -> dict:
    """Clear all selections"""
    return selection_service.clear_selection()


@mcp.tool()
def get_selection_points(mark: int = 0) -> dict:
    """Get coordinates of all selections. Returns {points: [{x,y,z}, ...], count: int}"""
    return selection_service.get_selection_points(mark)


# Run MCP server
if __name__ == "__main__":
    mcp.run()
