"""
gRPC Sketch Manager Service
Handles ONLY sketch manager operations via gRPC C# service
NO document operations, NO feature operations - ONLY sketch operations
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grpc_generated'))

import grpc
import solidworks_pb2
import solidworks_pb2_grpc
from typing import List, Tuple
from agno.agent import Agent


class GrpcSketchService:
    """Service for sketch manager operations ONLY via gRPC"""

    def __init__(self, grpc_channel: str = 'localhost:50051'):
        """
        Initialize gRPC Sketch Service

        Args:
            grpc_channel: gRPC server address (default: localhost:50051)
        """
        self.channel = grpc.insecure_channel(grpc_channel)
        self.stub = solidworks_pb2_grpc.SolidWorksServiceStub(self.channel)

    def close(self):
        """Close gRPC channel"""
        if self.channel:
            self.channel.close()

    def agent(self):
        """
        Create an agent for sketch operations via gRPC

        Returns:
            Agent configured with sketch tools
        """
        agent = Agent(
            name="SolidWorks Sketch Service (gRPC)",
            role="Service for creating and managing sketches in SolidWorks via gRPC",
            tools=[
                self.create_sketch_on_plane,
                self.insert_sketch,
                self.get_active_sketch,
                self.close_sketch,
                self.create_line,
                self.create_centerline,
                self.create_circle,
                self.create_rectangle,
                self.create_corner_rectangle,
                self.create_polygon,
                self.create_arc,
                self.select_sketch_segment_at,
                self.add_relation,
                self.add_dimension,
            ],
        )
        return agent

    # ========== Sketch Plane Operations ==========

    def create_sketch_on_plane(self, plane_name: str = "Front Plane") -> dict:
        """
        Create a new sketch on specified plane

        Args:
            plane_name: Name of plane. Can be:
                - Standard planes: "Front Plane", "Top Plane", "Right Plane"
                - Reference planes: "Plane1", "Plane2", etc. (created by create_reference_plane)
                - Short names: "Front", "Top", "Right" (auto-converts to full name)

        Returns:
            dict: {success: bool, message: str}

        Example:
            create_sketch_on_plane("Front Plane")  # Standard plane
            create_sketch_on_plane("Plane1")       # Reference plane created earlier
        """
        try:
            request = solidworks_pb2.CreateSketchOnPlaneRequest(
                plane_name=plane_name
            )
            response = self.stub.CreateSketchOnPlane(request)

            return {
                "success": response.success,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def insert_sketch(self) -> dict:
        """
        Insert sketch on selected face/plane

        Returns:
            dict: {success: bool, message: str, sketch_name: str}
        """
        try:
            request = solidworks_pb2.InsertSketchRequest()
            response = self.stub.InsertSketch(request)

            return {
                "success": response.success,
                "message": response.message,
                "sketch_name": response.sketch_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def get_active_sketch(self) -> dict:
        """
        Check if there is an active sketch

        Returns:
            dict: {has_active_sketch: bool, sketch_name: str, message: str}
        """
        try:
            request = solidworks_pb2.GetActiveSketchRequest()
            response = self.stub.GetActiveSketch(request)

            return {
                "has_active_sketch": response.has_active_sketch,
                "sketch_name": response.sketch_name,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "has_active_sketch": False,
                "message": f"gRPC error: {e.details()}"
            }

    def close_sketch(self) -> dict:
        """
        Close the active sketch

        IMPORTANT: Returns the sketch feature name (e.g., "Sketch1", "Sketch2").
        Use this name for sweep operations!

        Returns:
            dict: {success: bool, message: str, sketch_name: str}

        Example:
            result = close_sketch()
            # result = {"success": True, "message": "...", "sketch_name": "Sketch1"}
            # Use "Sketch1" for create_sweep_boss(profile_name="Sketch1", ...)
        """
        try:
            request = solidworks_pb2.CloseSketchRequest()
            response = self.stub.CloseSketch(request)

            return {
                "success": response.success,
                "message": response.message,
                "sketch_name": response.sketch_name  # IMPORTANT: Use this for sweep!
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}",
                "sketch_name": ""
            }

    # ========== Sketch Entity Creation ==========

    def create_line(
        self,
        name: str,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        construction: bool = False
    ) -> dict:
        """
        Create a line in active sketch

        Args:
            name: Entity name (e.g., "construction_line_1")
            x1, y1: Start point coordinates (meters)
            x2, y2: End point coordinates (meters)
            construction: Whether this is a construction line

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.CreateLineRequest(
                name=name,
                x1=x1,
                y1=y1,
                x2=x2,
                y2=y2,
                construction=construction
            )
            response = self.stub.CreateLine(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def create_circle(
        self,
        name: str,
        center_x: float,
        center_y: float,
        radius: float
    ) -> dict:
        """
        Create a circle in active sketch

        Args:
            name: Entity name (e.g., "main_circle")
            center_x, center_y: Center point coordinates (meters)
            radius: Circle radius (meters)

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.CreateCircleRequest(
                name=name,
                center_x=center_x,
                center_y=center_y,
                radius=radius
            )
            response = self.stub.CreateCircle(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def create_rectangle(
        self,
        name: str,
        center_x: float,
        center_y: float,
        width: float,
        height: float
    ) -> dict:
        """
        Create a rectangle in active sketch

        Args:
            name: Entity name (e.g., "outer_rectangle")
            center_x, center_y: Center point coordinates (meters)
            width: Rectangle width (meters)
            height: Rectangle height (meters)

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.CreateRectangleRequest(
                name=name,
                center_x=center_x,
                center_y=center_y,
                width=width,
                height=height
            )
            response = self.stub.CreateRectangle(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def create_corner_rectangle(
        self,
        name: str,
        x1: float,
        y1: float,
        x2: float,
        y2: float
    ) -> dict:
        """
        Create a rectangle by two corner points

        Args:
            name: Entity name (e.g., "corner_rect")
            x1, y1: First corner coordinates (meters)
            x2, y2: Opposite corner coordinates (meters)

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.CreateCornerRectangleRequest(
                name=name,
                x1=x1,
                y1=y1,
                x2=x2,
                y2=y2
            )
            response = self.stub.CreateCornerRectangle(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def create_centerline(
        self,
        name: str,
        x1: float,
        y1: float,
        x2: float,
        y2: float
    ) -> dict:
        """
        Create a centerline (construction line) in active sketch

        Args:
            name: Entity name (e.g., "centerline_1")
            x1, y1: Start point coordinates (meters)
            x2, y2: End point coordinates (meters)

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.CreateCenterlineRequest(
                name=name,
                x1=x1,
                y1=y1,
                x2=x2,
                y2=y2
            )
            response = self.stub.CreateCenterline(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def create_polygon(
        self,
        name: str,
        sides: int,
        center_x: float,
        center_y: float,
        radius: float,
        inscribed: bool = True
    ) -> dict:
        """
        Create a polygon in active sketch

        Args:
            name: Entity name (e.g., "hexagon")
            sides: Number of sides (3-100)
            center_x, center_y: Center point coordinates (meters)
            radius: Polygon radius (meters)
            inscribed: True for inscribed, False for circumscribed

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.CreatePolygonRequest(
                name=name,
                sides=sides,
                center_x=center_x,
                center_y=center_y,
                radius=radius,
                inscribed=inscribed
            )
            response = self.stub.CreatePolygon(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def create_arc(
        self,
        name: str,
        start: Tuple[float, float, float],
        end: Tuple[float, float, float],
        mid: Tuple[float, float, float]
    ) -> dict:
        """
        Create an arc in active sketch

        Args:
            name: Entity name (e.g., "arc_1")
            start: Start point (x, y, z) in meters
            end: End point (x, y, z) in meters
            mid: Mid point (x, y, z) in meters

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.CreateArcRequest(
                name=name,
                start=solidworks_pb2.Point3D(x=start[0], y=start[1], z=start[2]),
                end=solidworks_pb2.Point3D(x=end[0], y=end[1], z=end[2]),
                mid=solidworks_pb2.Point3D(x=mid[0], y=mid[1], z=mid[2])
            )
            response = self.stub.CreateArc(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    # ========== Sketch Selection ==========

    def select_sketch_segment_at(
        self,
        x: float,
        y: float,
        z: float = 0,
        append: bool = False,
        radius: float = 0.001
    ) -> dict:
        """
        Select sketch segment at coordinates (for relations/dimensions)

        IMPORTANT: Call this BEFORE add_relation() or add_dimension()
        to select the entity you want to constrain.

        Args:
            x: X coordinate in METERS
            y: Y coordinate in METERS
            z: Z coordinate in METERS (default 0 for 2D sketches)
            append: Append to current selection (default False). Set True for multi-select.
            radius: Search radius in METERS (default 0.001 = 1mm)

        Returns:
            dict: {success: bool, message: str, entity_name: str}

        Example workflow for adding HORIZONTAL relation:
            1. create_line("line1", 0, 0, 0.05, 0.02)  # Creates diagonal line
            2. select_sketch_segment_at(0.025, 0.01)   # Select the line
            3. add_relation("HORIZONTAL", [])          # Make it horizontal

        Example for COINCIDENT between two lines:
            1. create_line("line1", 0, 0, 0.05, 0)
            2. create_line("line2", 0.06, 0, 0.1, 0.03)
            3. select_sketch_segment_at(0.05, 0)        # Select end of line1
            4. select_sketch_segment_at(0.06, 0, append=True)  # Add start of line2
            5. add_relation("COINCIDENT", [])          # Connect them
        """
        try:
            request = solidworks_pb2.SelectSketchSegmentAtRequest(
                x=x, y=y, z=z,
                append=append,
                radius=radius
            )
            response = self.stub.SelectSketchSegmentAt(request)
            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}",
                "entity_name": ""
            }

    # ========== Sketch Modifications ==========

    def add_relation(
        self,
        relation_type: str,
        entity_names: List[str] = None
    ) -> dict:
        """
        Add geometric relation to SELECTED sketch entities

        IMPORTANT: Select entities FIRST using select_sketch_segment_at()!

        Args:
            relation_type: Type of relation - one of:
                "HORIZONTAL", "VERTICAL", "FIXED" - single entity
                "COINCIDENT", "PARALLEL", "PERPENDICULAR", "TANGENT",
                "CONCENTRIC", "COLINEAR", "EQUAL", "MIDPOINT" - two entities
            entity_names: DEPRECATED - use select_sketch_segment_at() instead

        Returns:
            dict: {success: bool, message: str}

        Example:
            select_sketch_segment_at(0.025, 0.01)  # Select a line
            add_relation("HORIZONTAL")             # Make it horizontal
        """
        try:
            request = solidworks_pb2.AddRelationRequest(
                relation_type=relation_type,
                entity_names=entity_names or []
            )
            response = self.stub.AddRelation(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def add_dimension(
        self,
        dimension_type: str = "LINEAR",
        entity_names: List[str] = None,
        value: float = 0,
        position_x: float = 0.02,
        position_y: float = 0.02
    ) -> dict:
        """
        Add dimension to SELECTED sketch entity and set its value

        IMPORTANT: Select entity FIRST using select_sketch_segment_at()!

        Args:
            dimension_type: Type (currently auto-detected, parameter for future use)
            entity_names: DEPRECATED - use select_sketch_segment_at() instead
            value: Dimension value in METERS (e.g., 0.05 for 50mm)
            position_x: Dimension text position X (meters)
            position_y: Dimension text position Y (meters)

        Returns:
            dict: {success: bool, message: str, entity_name: str}

        Example:
            create_line("line1", 0, 0, 0.1, 0)     # Create 100mm line
            select_sketch_segment_at(0.05, 0)      # Select the line
            add_dimension(value=0.05)              # Resize to 50mm
        """
        try:
            request = solidworks_pb2.AddDimensionRequest(
                dimension_type=dimension_type,
                entity_names=entity_names or [],
                value=value,
                position_x=position_x,
                position_y=position_y
            )
            response = self.stub.AddDimension(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }


# ========== Context Manager Support ==========

class GrpcSketchServiceContext(GrpcSketchService):
    """Context manager version of GrpcSketchService"""

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


# ========== Convenience Function ==========

def get_grpc_sketch_service(grpc_channel: str = 'localhost:50051') -> GrpcSketchService:
    """
    Get a GrpcSketchService instance

    Args:
        grpc_channel: gRPC server address

    Returns:
        GrpcSketchService instance
    """
    return GrpcSketchService(grpc_channel)

