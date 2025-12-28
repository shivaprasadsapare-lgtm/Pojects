"""
gRPC Feature Service
Handles feature operations (extrude, revolve, fillet, pattern, etc.) via gRPC C# service
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grpc_generated'))

import grpc
import solidworks_pb2
import solidworks_pb2_grpc
from agno.agent import Agent


class GrpcFeatureService:
    """Service for feature operations via gRPC"""

    def __init__(self, grpc_channel: str = 'localhost:50051'):
        self.channel = grpc.insecure_channel(grpc_channel)
        self.stub = solidworks_pb2_grpc.SolidWorksServiceStub(self.channel)

    def close(self):
        if self.channel:
            self.channel.close()

    def agent(self):
        """Create an agent for feature operations"""
        return Agent(
            name="SolidWorks Feature Service (gRPC)",
            role="Service for creating 3D features in SolidWorks via gRPC",
            tools=[
                # Extrude
                self.extrude_boss,
                self.extrude_cut,
                # Revolve
                self.revolve_boss,
                self.revolve_cut,
                # Fillet/Chamfer
                self.create_fillet,
                self.create_chamfer,
                # Pattern
                self.create_linear_pattern,
                self.create_circular_pattern,
                # Sweep
                self.create_sweep_boss,
                self.create_sweep_cut,
                # Mirror
                self.create_mirror,
                # Shell/Rib/Draft
                self.create_shell,
                self.create_rib,
                self.create_draft,
                # Loft
                self.create_loft_boss,
                self.create_loft_cut,
                # Reference Geometry
                self.create_reference_plane,
                self.create_reference_axis,
                # Helper
                self.select_by_name,
            ],
        )

    # ========== Extrude Operations ==========

    def extrude_boss(
        self,
        depth: float,
        draft_angle: float = 0.0,
        both_directions: bool = False,
        reverse: bool = False,
        merge: bool = True
    ) -> dict:
        """
        Create boss (add material) extrusion from active sketch

        Args:
            depth: Extrusion depth in METERS (required, > 0)
            draft_angle: Draft angle in DEGREES (default 0, range -89 to 89)
            both_directions: Extrude both directions (default False)
            reverse: Reverse direction (default False)
            merge: Merge with existing bodies (default True)

        Returns:
            dict: {success, message, feature_name}
        """
        try:
            request = solidworks_pb2.ExtrudeBossRequest(
                depth=depth,
                draft_angle=draft_angle,
                both_directions=both_directions,
                reverse=reverse,
                merge=merge
            )
            response = self.stub.ExtrudeBoss(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    def extrude_cut(
        self,
        depth: float = 0.0,
        draft_angle: float = 0.0,
        both_directions: bool = False,
        reverse: bool = False,
        through_all: bool = False
    ) -> dict:
        """
        Create cut (remove material) extrusion from active sketch

        Args:
            depth: Cut depth in METERS (required if through_all=False)
            draft_angle: Draft angle in DEGREES (default 0)
            both_directions: Cut both directions (default False)
            reverse: Reverse direction (default False)
            through_all: Cut through entire part (default False). If True, depth is ignored.

        Returns:
            dict: {success, message, feature_name}

        Example:
            extrude_cut(depth=0.01)              # Cut 10mm deep
            extrude_cut(through_all=True)        # Cut through entire part
        """
        try:
            request = solidworks_pb2.ExtrudeCutRequest(
                depth=depth,
                draft_angle=draft_angle,
                both_directions=both_directions,
                reverse=reverse,
                through_all=through_all
            )
            response = self.stub.ExtrudeCut(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Revolve Operations ==========

    def revolve_boss(
        self,
        angle: float = 360.0,
        both_directions: bool = False,
        reverse: bool = False,
        merge: bool = True
    ) -> dict:
        """
        Create boss revolve from active sketch

        IMPORTANT: Axis must be selected with Mark=4 before calling.
        Use select_by_name() with mark=4 or create a centerline in sketch.

        Args:
            angle: Rotation angle in DEGREES (default 360)
            both_directions: Revolve both directions (default False)
            reverse: Reverse direction (default False)
            merge: Merge with existing bodies (default True)

        Returns:
            dict: {success, message, feature_name}
        """
        try:
            request = solidworks_pb2.RevolveBossRequest(
                angle=angle,
                both_directions=both_directions,
                reverse=reverse,
                merge=merge
            )
            response = self.stub.RevolveBoss(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    def revolve_cut(
        self,
        angle: float = 360.0,
        both_directions: bool = False,
        reverse: bool = False
    ) -> dict:
        """
        Create cut revolve from active sketch

        IMPORTANT: Axis must be selected with Mark=4 before calling.

        Args:
            angle: Rotation angle in DEGREES (default 360)
            both_directions: Cut both directions (default False)
            reverse: Reverse direction (default False)

        Returns:
            dict: {success, message, feature_name}
        """
        try:
            request = solidworks_pb2.RevolveCutRequest(
                angle=angle,
                both_directions=both_directions,
                reverse=reverse
            )
            response = self.stub.RevolveCut(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Fillet/Chamfer Operations ==========

    def create_fillet(
        self,
        radius: float,
        edge_points: list = None
    ) -> dict:
        """
        Create fillet on edges

        Args:
            radius: Fillet radius in METERS (required, > 0)
            edge_points: List of [x, y, z] coordinates to auto-select edges.
                        Each point should be near the edge to fillet.
                        Example: [[0.05, 0.05, 0.025], [0.05, 0, 0.025]]

        Returns:
            dict: {success, message, feature_name}

        Example:
            # Fillet edges at specific coordinates (50mm cube top edges)
            create_fillet(radius=0.003, edge_points=[[0.05, 0.05, 0.025], [0.05, 0, 0.025]])
        """
        try:
            points = []
            if edge_points:
                for pt in edge_points:
                    points.append(solidworks_pb2.Point3D(x=pt[0], y=pt[1], z=pt[2]))

            request = solidworks_pb2.CreateFilletRequest(radius=radius, edge_points=points)
            response = self.stub.CreateFillet(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    def create_chamfer(
        self,
        width: float,
        angle: float = 45.0,
        flip: bool = False,
        edge_points: list = None
    ) -> dict:
        """
        Create chamfer on edges

        Args:
            width: Chamfer width in METERS (required, > 0)
            angle: Chamfer angle in DEGREES (default 45)
            flip: Flip measurement direction (default False)
            edge_points: List of [x, y, z] coordinates to auto-select edges.
                        Example: [[0.05, 0.05, 0.025]]

        Returns:
            dict: {success, message, feature_name}

        Example:
            create_chamfer(width=0.002, edge_points=[[0.05, 0.05, 0.025]])
        """
        try:
            points = []
            if edge_points:
                for pt in edge_points:
                    points.append(solidworks_pb2.Point3D(x=pt[0], y=pt[1], z=pt[2]))

            request = solidworks_pb2.CreateChamferRequest(width=width, angle=angle, flip=flip, edge_points=points)
            response = self.stub.CreateChamfer(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Pattern Operations ==========

    def create_linear_pattern(
        self,
        d1_spacing: float,
        d1_instances: int,
        feature_name: str = "",
        direction1_axis: str = "",
        direction2_axis: str = "",
        d1_reverse: bool = False,
        d2_spacing: float = 0.0,
        d2_instances: int = 1,
        d2_reverse: bool = False,
        geometry_pattern: bool = False
    ) -> dict:
        """
        Create linear pattern of a feature

        Args:
            d1_spacing: Direction 1 spacing in METERS
            d1_instances: Direction 1 count (min 2)
            feature_name: Feature to pattern (e.g., "Boss-Extrude1") - auto-selects
            direction1_axis: Axis for direction 1 (e.g., "Axis1") - auto-selects
            direction2_axis: Axis for direction 2 (optional) - auto-selects
            d1_reverse: Reverse direction 1 (default False)
            d2_spacing: Direction 2 spacing in METERS (0 = single direction)
            d2_instances: Direction 2 count (default 1)
            d2_reverse: Reverse direction 2 (default False)
            geometry_pattern: Use geometry pattern (default False)

        Returns:
            dict: {success, message, feature_name}

        Example:
            create_linear_pattern(
                d1_spacing=0.02,
                d1_instances=5,
                feature_name="Cut-Extrude1",
                direction1_axis="Axis1"
            )
        """
        try:
            request = solidworks_pb2.LinearPatternRequest(
                d1_spacing=d1_spacing,
                d1_instances=d1_instances,
                d1_reverse=d1_reverse,
                d2_spacing=d2_spacing,
                d2_instances=d2_instances,
                d2_reverse=d2_reverse,
                geometry_pattern=geometry_pattern,
                feature_name=feature_name,
                direction1_axis=direction1_axis,
                direction2_axis=direction2_axis
            )
            response = self.stub.CreateLinearPattern(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    def create_circular_pattern(
        self,
        spacing: float,
        instances: int,
        feature_name: str = "",
        axis_name: str = "",
        equal_spacing: bool = True,
        reverse: bool = False,
        spacing2: float = 0.0,
        instances2: int = 1
    ) -> dict:
        """
        Create circular pattern of a feature around an axis

        Args:
            spacing: Angular spacing in DEGREES (0-360)
            instances: Instance count including seed (min 2)
            feature_name: Name of feature to pattern (e.g., "Cut-Extrude1") - auto-selects
            axis_name: Name of axis for rotation (e.g., "Axis1") - auto-selects
            equal_spacing: Distribute uniformly (default True)
            reverse: Reverse rotation (default False)
            spacing2: Direction 2 spacing in DEGREES (0 = single)
            instances2: Direction 2 count (default 1)

        Returns:
            dict: {success, message, feature_name}

        Example:
            # Create 6 holes around axis
            create_circular_pattern(
                spacing=360,
                instances=6,
                feature_name="Cut-Extrude1",  # The hole cut feature
                axis_name="Axis1"              # The reference axis
            )
        """
        try:
            request = solidworks_pb2.CircularPatternRequest(
                spacing=spacing,
                instances=instances,
                equal_spacing=equal_spacing,
                reverse=reverse,
                spacing2=spacing2,
                instances2=instances2,
                feature_name=feature_name,
                axis_name=axis_name
            )
            response = self.stub.CreateCircularPattern(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Sweep Operations ==========

    def create_sweep_boss(
        self,
        profile_name: str = "",
        path_name: str = "",
        merge: bool = True
    ) -> dict:
        """
        Create sweep boss from profile and path sketches

        Args:
            profile_name: Profile sketch name (e.g., "Sketch1") - auto-selects
            path_name: Path sketch name (e.g., "Sketch2") - auto-selects
            merge: Merge with existing bodies (default True)

        Returns:
            dict: {success, message, feature_name}

        Example:
            create_sweep_boss(profile_name="Sketch1", path_name="Sketch2")
        """
        try:
            request = solidworks_pb2.SweepBossRequest(
                merge=merge,
                profile_name=profile_name,
                path_name=path_name
            )
            response = self.stub.CreateSweepBoss(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    def create_sweep_cut(
        self,
        profile_name: str = "",
        path_name: str = "",
        merge: bool = True
    ) -> dict:
        """
        Create sweep cut from profile and path sketches

        Args:
            profile_name: Profile sketch name (e.g., "Sketch1") - auto-selects
            path_name: Path sketch name (e.g., "Sketch2") - auto-selects
            merge: Merge with existing bodies (default True)

        Returns:
            dict: {success, message, feature_name}

        Example:
            create_sweep_cut(profile_name="Sketch1", path_name="Sketch2")
        """
        try:
            request = solidworks_pb2.SweepCutRequest(
                merge=merge,
                profile_name=profile_name,
                path_name=path_name
            )
            response = self.stub.CreateSweepCut(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Mirror Operations ==========

    def create_mirror(
        self,
        feature_name: str = "",
        feature_names: list = None,
        mirror_plane: str = "",
        mirror_bodies: bool = False,
        geometry_pattern: bool = False,
        merge: bool = True,
        knit: bool = False
    ) -> dict:
        """
        Create mirror of feature(s) across a plane

        Args:
            feature_name: Single feature to mirror (e.g., "Boss-Extrude1")
            feature_names: List of features to mirror at once (e.g., ["Cut-Extrude1", "Boss-Extrude2"])
            mirror_plane: Mirror plane (e.g., "Right Plane")
            mirror_bodies: True = mirror bodies, False = mirror features (default False)
            geometry_pattern: Use geometry pattern (default False)
            merge: Merge mirrored bodies (default True)
            knit: Knit surfaces (default False)

        Returns:
            dict: {success, message, feature_name}

        Example (single):
            create_mirror(feature_name="Boss-Extrude1", mirror_plane="Right Plane")

        Example (multiple):
            create_mirror(feature_names=["Cut-Extrude1", "Boss-Extrude2"], mirror_plane="Right Plane")
        """
        try:
            request = solidworks_pb2.MirrorRequest(
                mirror_bodies=mirror_bodies,
                geometry_pattern=geometry_pattern,
                merge=merge,
                knit=knit,
                feature_name=feature_name,
                mirror_plane=mirror_plane
            )
            if feature_names:
                request.feature_names.extend(feature_names)
            response = self.stub.CreateMirror(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Shell Operations ==========

    def create_shell(
        self,
        thickness: float,
        face_points: list = None,
        reverse: bool = False
    ) -> dict:
        """
        Create shell (hollow out solid)

        Args:
            thickness: Wall thickness in METERS (required, > 0)
            face_points: List of [x, y, z] coordinates to auto-select faces to remove.
                        The selected faces become openings in the shell.
                        Example: [[0.025, 0.025, 0.05]]  # Top face of a 50mm cube
            reverse: Shell inward (False) or outward (True) - default False

        Returns:
            dict: {success, message, feature_name}

        Example:
            # Shell a 50mm cube with 2mm walls, removing top face
            create_shell(thickness=0.002, face_points=[[0.025, 0.025, 0.05]])
        """
        try:
            points = []
            if face_points:
                for pt in face_points:
                    points.append(solidworks_pb2.Point3D(x=pt[0], y=pt[1], z=pt[2]))

            request = solidworks_pb2.ShellRequest(
                thickness=thickness,
                reverse=reverse,
                face_points=points
            )
            response = self.stub.CreateShell(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Rib Operations ==========

    def create_rib(
        self,
        thickness: float,
        is_2_sided: bool = False,
        reverse_thickness: bool = False,
        reference_edge_index: int = 0,
        reverse_material: bool = False,
        is_drafted: bool = False,
        draft_outward: bool = False,
        draft_angle: float = 0.0,
        normal_to_sketch: bool = False
    ) -> dict:
        """
        Create rib feature from active open sketch profile

        IMPORTANT: Create an open sketch profile before calling.
        The rib extends from the sketch to existing geometry.

        Args:
            thickness: Rib thickness in METERS (required, > 0)
            is_2_sided: Thicken both sides of sketch (default False)
            reverse_thickness: Flip thickness direction (default False)
            reference_edge_index: Edge index for direction reference (default 0)
            reverse_material: Flip extrusion direction (default False)
            is_drafted: Add draft angle (default False)
            draft_outward: Draft direction outward (default False)
            draft_angle: Draft angle in DEGREES (default 0)
            normal_to_sketch: Extrude normal to sketch (default False)

        Returns:
            dict: {success, message, feature_name}
        """
        try:
            request = solidworks_pb2.RibRequest(
                thickness=thickness,
                is_2_sided=is_2_sided,
                reverse_thickness=reverse_thickness,
                reference_edge_index=reference_edge_index,
                reverse_material=reverse_material,
                is_drafted=is_drafted,
                draft_outward=draft_outward,
                draft_angle=draft_angle,
                normal_to_sketch=normal_to_sketch
            )
            response = self.stub.CreateRib(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Draft Operations ==========

    def create_draft(
        self,
        angle: float,
        reverse: bool = False
    ) -> dict:
        """
        Create draft angle on pre-selected faces

        IMPORTANT: Select before calling:
        - Neutral plane/face (Mark 1) - the reference for draft direction
        - Faces to draft (Mark 2) - the faces that will be angled

        Args:
            angle: Draft angle in DEGREES (required, 0.1-89.9)
            reverse: Reverse draft direction (default False)

        Returns:
            dict: {success, message, feature_name}
        """
        try:
            request = solidworks_pb2.DraftRequest(
                angle=angle,
                reverse=reverse
            )
            response = self.stub.CreateDraft(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Loft Operations ==========

    def create_loft_boss(
        self,
        closed: bool = False,
        maintain_tangency: bool = True,
        merge: bool = True,
        thin_feature: bool = False,
        thin_thickness1: float = 0.0,
        thin_thickness2: float = 0.0,
        start_tangency: int = 0,
        end_tangency: int = 0
    ) -> dict:
        """
        Create loft boss by blending between 2+ profile sketches

        IMPORTANT: Select 2+ profile sketches in order before calling.
        Profiles define the cross-sections of the loft.

        Args:
            closed: Close the loft (requires 3+ profiles) - default False
            maintain_tangency: Maintain tangent surfaces (default True)
            merge: Merge with existing bodies (default True)
            thin_feature: Create thin-walled loft (default False)
            thin_thickness1: Thin wall thickness direction 1 in METERS
            thin_thickness2: Thin wall thickness direction 2 in METERS
            start_tangency: Start tangency: 0=None, 1=Normal, 2=Direction (default 0)
            end_tangency: End tangency: 0=None, 1=Normal, 2=Direction (default 0)

        Returns:
            dict: {success, message, feature_name}
        """
        try:
            request = solidworks_pb2.LoftBossRequest(
                closed=closed,
                maintain_tangency=maintain_tangency,
                merge=merge,
                thin_feature=thin_feature,
                thin_thickness1=thin_thickness1,
                thin_thickness2=thin_thickness2,
                start_tangency=start_tangency,
                end_tangency=end_tangency
            )
            response = self.stub.CreateLoftBoss(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    def create_loft_cut(
        self,
        closed: bool = False,
        maintain_tangency: bool = True,
        thin_feature: bool = False,
        thin_thickness1: float = 0.0,
        thin_thickness2: float = 0.0,
        start_tangency: int = 0,
        end_tangency: int = 0
    ) -> dict:
        """
        Create loft cut by blending between 2+ profile sketches

        IMPORTANT: Select 2+ profile sketches in order before calling.
        Requires existing solid body to cut from.

        Args:
            closed: Close the loft (requires 3+ profiles) - default False
            maintain_tangency: Maintain tangent surfaces (default True)
            thin_feature: Create thin-walled cut (default False)
            thin_thickness1: Thin wall thickness direction 1 in METERS
            thin_thickness2: Thin wall thickness direction 2 in METERS
            start_tangency: Start tangency: 0=None, 1=Normal, 2=Direction (default 0)
            end_tangency: End tangency: 0=None, 1=Normal, 2=Direction (default 0)

        Returns:
            dict: {success, message, feature_name}
        """
        try:
            request = solidworks_pb2.LoftCutRequest(
                closed=closed,
                maintain_tangency=maintain_tangency,
                thin_feature=thin_feature,
                thin_thickness1=thin_thickness1,
                thin_thickness2=thin_thickness2,
                start_tangency=start_tangency,
                end_tangency=end_tangency
            )
            response = self.stub.CreateLoftCut(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Reference Geometry Operations ==========

    def create_reference_plane(
        self,
        base_plane: str,
        constraint_type: int = 8,
        value: float = 0.0,
        flip: bool = False
    ) -> dict:
        """
        Create a reference plane relative to an existing plane or face

        Args:
            base_plane: Base plane name - "Front Plane", "Top Plane", "Right Plane", or feature name
            constraint_type: Constraint type (default 8 = Distance):
                1 = Parallel (plane parallel to base)
                2 = Perpendicular (plane perpendicular to base)
                4 = Coincident (plane on base)
                8 = Distance (plane offset by value in METERS)
                16 = Angle (plane at value in DEGREES)
            value: Distance in METERS or angle in DEGREES based on constraint_type
            flip: Flip direction (default False)

        Returns:
            dict: {success, message, feature_name}

        Example:
            # Create plane 50mm offset from Front Plane
            create_reference_plane("Front Plane", constraint_type=8, value=0.05)

            # Create plane at 30° angle from Top Plane
            create_reference_plane("Top Plane", constraint_type=16, value=30)
        """
        try:
            request = solidworks_pb2.CreateReferencePlaneRequest(
                base_plane=base_plane,
                constraint_type=constraint_type,
                value=value,
                flip=flip
            )
            response = self.stub.CreateReferencePlane(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    def create_reference_axis(
        self,
        entity1: str,
        entity1_type: str = "PLANE",
        entity2: str = "",
        entity2_type: str = "PLANE"
    ) -> dict:
        """
        Create a reference axis from planes, edges, or cylindrical faces

        Args:
            entity1: First entity name (plane, edge, or cylindrical face)
            entity1_type: Type of entity1 - "PLANE", "EDGE", "FACE" (default "PLANE")
            entity2: Second entity name (optional - for axis from 2 planes intersection)
            entity2_type: Type of entity2 - "PLANE", "EDGE", "FACE" (default "PLANE")

        Returns:
            dict: {success, message, feature_name}

        Example:
            # Create axis from intersection of Front and Top planes
            create_reference_axis("Front Plane", "PLANE", "Top Plane", "PLANE")

            # Create axis from cylindrical face
            create_reference_axis("Face@Extrude1", "FACE")
        """
        try:
            request = solidworks_pb2.CreateReferenceAxisRequest(
                entity1=entity1,
                entity1_type=entity1_type,
                entity2=entity2,
                entity2_type=entity2_type
            )
            response = self.stub.CreateReferenceAxis(request)
            return {"success": response.success, "message": response.message, "feature_name": response.feature_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}

    # ========== Selection Helper ==========

    def select_by_name(
        self,
        name: str,
        type: str = "FEATURE",
        mark: int = 0,
        append: bool = False
    ) -> dict:
        """
        Select entity by name with optional mark

        Args:
            name: Entity name to select
            type: Type - "FACE", "EDGE", "PLANE", "FEATURE", "BODY", "SKETCH", "SKETCHSEGMENT"
            mark: Selection mark (default 0). Use 1, 4, etc. for specific feature requirements
            append: Append to current selection (default False)

        Returns:
            dict: {success, message, entity_name}
        """
        try:
            request = solidworks_pb2.SelectByNameRequest(
                name=name,
                type=type,
                mark=mark,
                append=append
            )
            response = self.stub.SelectByName(request)
            return {"success": response.success, "message": response.message, "entity_name": response.entity_name}
        except grpc.RpcError as e:
            return {"success": False, "message": f"gRPC error: {e.details()}"}


# ========== Context Manager Support ==========

class GrpcFeatureServiceContext(GrpcFeatureService):
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


# ========== Convenience Function ==========

def get_grpc_feature_service(grpc_channel: str = 'localhost:50051') -> GrpcFeatureService:
    return GrpcFeatureService(grpc_channel)
