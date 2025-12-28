"""
gRPC Selection Manager Service
Handles ONLY selection manager operations via gRPC C# service
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grpc_generated'))

import grpc
import solidworks_pb2
import solidworks_pb2_grpc
from typing import List, Optional
from agno.agent import Agent


class GrpcSelectionService:
    """Service for selection manager operations ONLY via gRPC"""

    def __init__(self, grpc_channel: str = 'localhost:50051'):
        """
        Initialize gRPC Selection Service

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
        Create an agent for selection operations via gRPC

        Returns:
            Agent configured with selection tools
        """
        agent = Agent(
            name="SolidWorks Selection Service (gRPC)",
            role="Service for managing selections in SolidWorks via gRPC",
            tools=[
                self.get_selected_object_count,
                self.get_selected_objects_info,
                self.clear_selection,
                self.select_entities,
                self.select_by_name,
                self.select_edge_at,
                self.select_face_at,
                self.select_vertex_at,
                self.add_to_selection,
                self.set_selection_mark,
                self.deselect,
                self.get_selection_points,
            ],
        )
        return agent

    def select_by_name(
        self,
        name: str,
        entity_type: str = "FEATURE",
        mark: int = 0,
        append: bool = False
    ) -> dict:
        """
        Select entity by name with optional selection mark

        IMPORTANT: Use this for pattern operations that require specific marks.

        Args:
            name: Entity name to select (e.g., "Axis1", "Cut-Extrude1", "Plane1")
            entity_type: Type of entity:
                - "FEATURE" or "BODYFEATURE" - for features like extrusions
                - "PLANE" - for reference planes
                - "AXIS" - for reference axes
                - "FACE" - for faces
                - "EDGE" - for edges
                - "SKETCH" - for sketches
            mark: Selection mark (default 0). Use for pattern operations:
                - mark=4: Feature to pattern
                - mark=1: Axis/direction for pattern
                - mark=2: Secondary selections
            append: Append to current selection (default False). Set True for multiple selections.

        Returns:
            dict: {success: bool, message: str, entity_name: str}

        Example for circular pattern:
            # First clear selection
            clear_selection()
            # Select feature to pattern with mark=4
            select_by_name("Cut-Extrude1", "FEATURE", mark=4, append=False)
            # Select axis with mark=1, append to selection
            select_by_name("Axis1", "AXIS", mark=1, append=True)
            # Now call create_circular_pattern()
        """
        try:
            request = solidworks_pb2.SelectByNameRequest(
                name=name,
                type=entity_type,
                mark=mark,
                append=append
            )
            response = self.stub.SelectByName(request)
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

    def select_edge_at(
        self,
        x: float,
        y: float,
        z: float,
        mark: int = 0,
        append: bool = False,
        radius: float = 0.001
    ) -> dict:
        """
        Select edge at coordinate using ray-casting

        Uses SelectByRay to find the nearest edge to the given 3D coordinate.
        This is the preferred method for selecting edges dynamically.

        Args:
            x: X coordinate in METERS
            y: Y coordinate in METERS
            z: Z coordinate in METERS
            mark: Selection mark (default 0). Use for fillet/chamfer operations.
            append: Append to current selection (default False). Set True for multiple edges.
            radius: Search radius in METERS (default 0.001 = 1mm)

        Returns:
            dict: {success: bool, message: str, entity_name: str}

        Example for fillet:
            # Clear selection
            clear_selection()
            # Select edge at top corner of a box (0.05m x 0.05m x 0.05m)
            select_edge_at(0.05, 0.05, 0.025, mark=0, append=False)
            # Select another edge
            select_edge_at(0.05, 0, 0.025, mark=0, append=True)
            # Now call create_fillet()
        """
        try:
            request = solidworks_pb2.SelectEdgeAtRequest(
                x=x,
                y=y,
                z=z,
                mark=mark,
                append=append,
                radius=radius
            )
            response = self.stub.SelectEdgeAt(request)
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

    def select_face_at(
        self,
        x: float,
        y: float,
        z: float,
        mark: int = 0,
        append: bool = False,
        radius: float = 0.001
    ) -> dict:
        """
        Select face at coordinate using ray-casting

        Uses SelectByRay to find the nearest face to the given 3D coordinate.
        This is the preferred method for selecting faces dynamically.

        Args:
            x: X coordinate in METERS
            y: Y coordinate in METERS
            z: Z coordinate in METERS
            mark: Selection mark (default 0). Use for shell/draft operations.
            append: Append to current selection (default False). Set True for multiple faces.
            radius: Search radius in METERS (default 0.001 = 1mm)

        Returns:
            dict: {success: bool, message: str, entity_name: str}

        Example for shell:
            # Clear selection
            clear_selection()
            # Select top face of a box to remove (z = height)
            select_face_at(0.025, 0.025, 0.05, mark=0, append=False)
            # Now call create_shell()
        """
        try:
            request = solidworks_pb2.SelectFaceAtRequest(
                x=x,
                y=y,
                z=z,
                mark=mark,
                append=append,
                radius=radius
            )
            response = self.stub.SelectFaceAt(request)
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

    def select_vertex_at(
        self,
        x: float,
        y: float,
        z: float,
        mark: int = 0,
        append: bool = False,
        radius: float = 0.001
    ) -> dict:
        """
        Select vertex at coordinate using ray-casting

        Args:
            x: X coordinate in METERS
            y: Y coordinate in METERS
            z: Z coordinate in METERS
            mark: Selection mark (default 0)
            append: Append to current selection (default False)
            radius: Search radius in METERS (default 0.001 = 1mm)

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.SelectVertexAtRequest(
                x=x, y=y, z=z,
                mark=mark,
                append=append,
                radius=radius
            )
            response = self.stub.SelectVertexAt(request)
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

    def add_to_selection(
        self,
        name: str,
        entity_type: str,
        mark: int = 0
    ) -> dict:
        """
        Add entity to selection with specific mark (always appends)

        Args:
            name: Entity name to add
            entity_type: Type: "FACE", "EDGE", "PLANE", "FEATURE", "BODY", "SKETCH", "VERTEX"
            mark: Selection mark (1, 2, 4, etc.)

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.AddToSelectionRequest(
                name=name,
                type=entity_type,
                mark=mark
            )
            response = self.stub.AddToSelection(request)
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

    def set_selection_mark(
        self,
        index: int,
        new_mark: int,
        current_mark: int = 0
    ) -> dict:
        """
        Change the mark of a selected item

        Args:
            index: 0-based index of selection to modify
            new_mark: New mark value to set
            current_mark: Current mark filter (0 = all selections)

        Returns:
            dict: {success: bool, message: str}
        """
        try:
            request = solidworks_pb2.SetSelectionMarkRequest(
                index=index,
                new_mark=new_mark,
                current_mark=current_mark
            )
            response = self.stub.SetSelectionMark(request)
            return {
                "success": response.success,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def deselect(self, index: int = -1, mark: int = 0) -> dict:
        """
        Remove item from selection

        Args:
            index: 0-based index of item to deselect (-1 = clear all)
            mark: Mark filter (0 = all marks)

        Returns:
            dict: {success: bool, message: str}
        """
        try:
            request = solidworks_pb2.DeselectRequest(
                index=index,
                mark=mark
            )
            response = self.stub.Deselect(request)
            return {
                "success": response.success,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def get_selection_points(self, mark: int = 0) -> dict:
        """
        Get coordinates of all selections

        Args:
            mark: Filter by mark (0 = all selections)

        Returns:
            dict: {success: bool, message: str, points: List[{x, y, z}], count: int}
        """
        try:
            request = solidworks_pb2.GetSelectionPointsRequest(mark=mark)
            response = self.stub.GetSelectionPoints(request)
            points = [{"x": p.x, "y": p.y, "z": p.z} for p in response.points]
            return {
                "success": response.success,
                "message": response.message,
                "points": points,
                "count": response.count
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}",
                "points": [],
                "count": 0
            }

    # ========== Selection Operations ==========

    def get_selected_object_count(self, mark: int = -1) -> dict:
        """
        Get the number of selected objects

        Official API: ISelectionMgr::GetSelectedObjectCount2

        Args:
            mark: Selection mark filter (-1 for all marks)

        Returns:
            dict: {count: int}
        """
        try:
            request = solidworks_pb2.GetSelectedObjectCountRequest(mark=mark)
            response = self.stub.GetSelectedObjectCount(request)

            return {
                "count": response.count
            }
        except grpc.RpcError as e:
            return {
                "count": 0,
                "message": f"gRPC error: {e.details()}"
            }

    def get_selected_objects_info(self, mark: int = -1) -> dict:
        """
        Get detailed info for all selected objects

        Args:
            mark: Selection mark filter (-1 for all marks)

        Returns:
            dict: {
                success: bool,
                count: int,
                objects: List[{
                    index: int,
                    type: str,
                    type_code: int,
                    name: str,
                    mark: int,
                    selection_point: {x, y, z},
                    component_name: str
                }],
                message: str
            }
        """
        try:
            request = solidworks_pb2.GetSelectedObjectsInfoRequest(mark=mark)
            response = self.stub.GetSelectedObjectsInfo(request)

            objects = []
            for obj in response.objects:
                obj_info = {
                    "index": obj.index,
                    "type": obj.type,
                    "type_code": obj.type_code,
                    "name": obj.name,
                    "mark": obj.mark,
                    "component_name": obj.component_name,
                    "segment_type": obj.segment_type,
                    "radius": obj.radius,
                    "length": obj.length,
                    "angle": obj.angle,
                    "is_construction": obj.is_construction
                }
                if obj.selection_point and (obj.selection_point.x or obj.selection_point.y or obj.selection_point.z):
                    obj_info["selection_point"] = {
                        "x": obj.selection_point.x,
                        "y": obj.selection_point.y,
                        "z": obj.selection_point.z
                    }
                if obj.start_point and (obj.start_point.x or obj.start_point.y or obj.start_point.z):
                    obj_info["start_point"] = {
                        "x": obj.start_point.x,
                        "y": obj.start_point.y,
                        "z": obj.start_point.z
                    }
                if obj.end_point and (obj.end_point.x or obj.end_point.y or obj.end_point.z):
                    obj_info["end_point"] = {
                        "x": obj.end_point.x,
                        "y": obj.end_point.y,
                        "z": obj.end_point.z
                    }
                if obj.center_point and (obj.center_point.x or obj.center_point.y or obj.center_point.z):
                    obj_info["center_point"] = {
                        "x": obj.center_point.x,
                        "y": obj.center_point.y,
                        "z": obj.center_point.z
                    }
                objects.append(obj_info)

            return {
                "success": response.success,
                "count": response.count,
                "objects": objects,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "count": 0,
                "objects": [],
                "message": f"gRPC error: {e.details()}"
            }

    def clear_selection(self) -> dict:
        """
        Clear all current selections

        Official API: IModelDoc2::ClearSelection2

        Returns:
            dict: {success: bool}
        """
        try:
            request = solidworks_pb2.ClearSelectionRequest()
            response = self.stub.ClearSelection(request)

            return {
                "success": response.success
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def select_entities(
        self,
        entity_name: str,
        entity_type: str,
        filter_indices: Optional[List[str]] = None
    ) -> dict:
        """
        Generic entity selection method

        Args:
            entity_name: Name of entity to select from (e.g., "outer_rectangle")
            entity_type: Type to select ("corners", "edges", "vertices", "faces", "all")
            filter_indices: Optional list of specific indices to select

        Returns:
            dict: {success: bool, selected_names: List[str], message: str}
        """
        try:
            request = solidworks_pb2.SelectEntitiesRequest(
                entity_name=entity_name,
                entity_type=entity_type,
                filter=filter_indices or []
            )
            response = self.stub.SelectEntities(request)

            return {
                "success": response.success,
                "selected_names": list(response.selected_names),
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "selected_names": [],
                "message": f"gRPC error: {e.details()}"
            }


# ========== Context Manager Support ==========

class GrpcSelectionServiceContext(GrpcSelectionService):
    """Context manager version of GrpcSelectionService"""

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


# ========== Convenience Function ==========

def get_grpc_selection_service(grpc_channel: str = 'localhost:50051') -> GrpcSelectionService:
    """
    Get a GrpcSelectionService instance

    Args:
        grpc_channel: gRPC server address

    Returns:
        GrpcSelectionService instance
    """
    return GrpcSelectionService(grpc_channel)
