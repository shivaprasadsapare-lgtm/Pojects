"""
Feature Service
Handles feature creation (extrude, revolve, etc.) for SolidWorks models
"""
import time
import math
from typing import Optional

from src.utils.tool_logger import log_tool


class FeatureService:
    """Service for creating and managing SolidWorks features"""

    def __init__(self, sw_app):
        """
        Initialize Feature Service

        Args:
            sw_app: SolidWorks application object
        """
        self.sw_app = sw_app

    def _verify_condition(self, check_func, timeout_ms: int = 500, poll_interval_ms: int = 50, error_msg: str = "Operation timeout"):
        """
        Poll until a condition is met

        Args:
            check_func: Function that returns True when condition is met
            timeout_ms: Maximum time to wait in milliseconds
            poll_interval_ms: Time between checks in milliseconds
            error_msg: Error message if timeout occurs

        Returns:
            True if condition met within timeout

        Raises:
            Exception if timeout occurs
        """
        attempts = timeout_ms // poll_interval_ms
        for _ in range(attempts):
            if check_func():
                return True
            time.sleep(poll_interval_ms / 1000.0)
        raise Exception(error_msg)

    # ========== Extrude Features ==========

    @log_tool
    def extrude_boss(self, depth: float, draft_angle: float = 0.0, both_directions: bool = False, reverse: bool = False, merge: bool = True) -> bool:
        """
        Create a boss (add material) extrusion from the active sketch

        Args:
            depth: Extrusion depth in meters (must be > 0)
            draft_angle: Draft angle in degrees (-89 to 89, default 0.0)
            both_directions: Extrude in both directions from sketch plane (default False)
            reverse: Reverse extrusion direction (default False)
            merge: Merge with existing bodies (default True)

        Returns:
            True if extrusion created successfully

        SolidWorks API Reference:
            https://help.solidworks.com/2025/english/api/sldworksapi
        """
        try:
            # Validation
            if depth <= 0:
                raise Exception(f"Depth must be > 0, got {depth}")
            if not -89 <= draft_angle <= 89:
                raise Exception(f"Draft angle must be between -89 and 89 degrees, got {draft_angle}")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Close sketch if active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is not None:
                model.InsertSketch2(True)  # Toggle to close sketch
                self._verify_condition(
                    lambda: model.GetActiveSketch2() is None,
                    error_msg="Failed to close sketch before extrusion"
                )

            # Convert draft angle from degrees to radians
            draft_rad = abs(draft_angle) * math.pi / 180.0

            # Create boss extrusion using FeatureExtrusion3
            feature = model.FeatureManager.FeatureExtrusion3(
                Sd=not both_directions,              # True = single-ended, False = double-ended
                Flip=False,                          # Not used for boss
                Dir=reverse,                         # True to reverse direction
                T1=0,                                # 0 = swEndCondBlind (blind depth)
                T2=0,                                # Second end termination
                D1=depth,                            # Depth in meters
                D2=depth if both_directions else 0.0,  # Second direction depth
                Dchk1=(draft_angle != 0.0),          # Enable draft on first end
                Dchk2=(draft_angle != 0.0 and both_directions),  # Enable draft on second end
                Ddir1=False,                         # Draft direction (False = outward)
                Ddir2=False,                         # Draft direction
                Dang1=draft_rad,                     # Draft angle in radians
                Dang2=draft_rad,                     # Draft angle for second end
                OffsetReverse1=False,                # Offset direction
                OffsetReverse2=False,                # Offset direction
                TranslateSurface1=False,             # Translation mode
                TranslateSurface2=False,             # Translation mode
                Merge=merge,                         # Merge with existing bodies
                UseFeatScope=False,                  # Don't limit to selected bodies
                UseAutoSelect=True,                  # Auto-select all bodies
                T0=0,                                # Start condition (0 = from sketch plane)
                StartOffset=0.0,                     # Start offset distance
                FlipStartOffset=False                # Reverse start offset direction
            )

            if feature is None:
                raise Exception("FeatureExtrusion3 returned None - extrusion failed")

            print(f"[OK] Created boss extrusion: depth={depth}m, draft={draft_angle}°, both_directions={both_directions}, reverse={reverse}, merge={merge}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create boss extrusion: {e}")
            return False

    @log_tool
    def extrude_cut(self, depth: float, draft_angle: float = 0.0, both_directions: bool = False, reverse: bool = False) -> bool:
        """
        Create a cut (remove material) extrusion from the active sketch

        Args:
            depth: Extrusion depth in meters (must be > 0)
            draft_angle: Draft angle in degrees (-89 to 89, default 0.0)
            both_directions: Extrude cut in both directions from sketch plane (default False)
            reverse: Reverse extrusion direction (default False)

        Returns:
            True if cut extrusion created successfully

        SolidWorks API Reference:
            https://help.solidworks.com/2025/english/api/sldworksapi
            https://thecadcoder.com/solidworks-macros/create-extrude-cut-feature/
        """
        try:
            # Validation
            if depth <= 0:
                raise Exception(f"Depth must be > 0, got {depth}")
            if not -89 <= draft_angle <= 89:
                raise Exception(f"Draft angle must be between -89 and 89 degrees, got {draft_angle}")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Close sketch if active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is not None:
                model.InsertSketch2(True)  # Toggle to close sketch
                self._verify_condition(
                    lambda: model.GetActiveSketch2() is None,
                    error_msg="Failed to close sketch before cut extrusion"
                )

            # Convert draft angle from degrees to radians
            draft_rad = abs(draft_angle) * math.pi / 180.0

            # Create cut extrusion using FeatureCut4 (27 parameters)
            # NOTE: Must use FeatureCut4, NOT FeatureExtrusion3 for cuts!
            feature = model.FeatureManager.FeatureCut4(
                Sd=not both_directions,              # True = single-ended, False = double-ended
                Flip=False,                          # Material removal direction
                Dir=reverse,                         # True to reverse direction
                T1=0,                                # 0 = swEndCondBlind (blind depth)
                T2=0,                                # Second end termination
                D1=depth,                            # Depth in meters
                D2=depth if both_directions else 0.0,  # Second direction depth
                Dchk1=(draft_angle != 0.0),          # Enable draft on first end
                Dchk2=(draft_angle != 0.0 and both_directions),  # Enable draft on second end
                Ddir1=False,                         # Draft direction (False = outward)
                Ddir2=False,                         # Draft direction
                Dang1=draft_rad,                     # Draft angle in radians
                Dang2=draft_rad,                     # Draft angle for second end
                OffsetReverse1=False,                # Offset direction
                OffsetReverse2=False,                # Offset direction
                TranslateSurface1=False,             # Translation vs. true offset
                TranslateSurface2=False,             # Translation vs. true offset
                NormalCut=False,                     # Normal to sheet metal thickness
                UseFeatScope=False,                  # Don't limit to selected bodies
                UseAutoSelect=True,                  # Auto-select all bodies
                AssemblyFeatureScope=False,          # Assembly-level feature scope
                AutoSelectComponents=False,          # Component auto-selection
                PropagateFeatureToParts=False,       # Feature propagation
                T0=0,                                # Start condition (0 = from sketch plane)
                StartOffset=0.0,                     # Start offset distance
                FlipStartOffset=False,               # Reverse start offset direction
                OptimizeGeometry=False               # Optimize normal cut for sheet metal
            )

            if feature is None:
                raise Exception("FeatureCut4 returned None - cut extrusion failed")

            print(f"[OK] Created cut extrusion: depth={depth}m, draft={draft_angle}°, both_directions={both_directions}, reverse={reverse}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create cut extrusion: {e}")
            return False

    # ========== Revolve Features ==========

    @log_tool
    def revolve_boss(self, angle: float = 360.0, both_directions: bool = False, reverse: bool = False, merge: bool = True) -> bool:
        """
        Create a boss (add material) revolve from the active sketch

        IMPORTANT: A rotation axis must be selected before calling this method!
        Use select_first_centerline() helper or manually select axis with Mark=4.

        Args:
            angle: Rotation angle in degrees (0-360, default 360.0 for full rotation)
            both_directions: Revolve in both directions (default False)
            reverse: Reverse revolution direction (default False)
            merge: Merge with existing bodies (default True)

        Returns:
            True if revolve created successfully

        SolidWorks API Reference:
            https://help.solidworks.com/2025/english/api/sldworksapi
            https://thecadcoder.com//solidworks-macros/create-revolved-feature/
        """
        try:
            # Validation
            if angle <= 0 or angle > 360:
                raise Exception(f"Angle must be between 0 and 360 degrees, got {angle}")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Close sketch if active
            # active_sketch = model.GetActiveSketch2()
            # if active_sketch is not None:
            #     model.InsertSketch2(True)  # Toggle to close sketch
            #     self._verify_condition(
            #         lambda: model.GetActiveSketch2() is None,
            #         error_msg="Failed to close sketch before revolve"
            #     )

            # Convert angle from degrees to radians
            angle_rad = angle * math.pi / 180.0

            # Create boss revolve using FeatureRevolve2
            # NOTE: Both boss and cut use same method with different IsCut parameter
            feature = model.FeatureManager.FeatureRevolve2(
                not both_directions,    # 1. SingleDir
                True,                   # 2. IsSolid
                False,                  # 3. IsThin
                False,                  # 4. IsCut (boss = False, cut = True)
                reverse,                # 5. ReverseDir
                False,                  # 6. BothDirectionUpToSameEntity
                0,                      # 7. Dir1Type (swEndCondBlind)
                0,                      # 8. Dir2Type
                angle_rad,              # 9. Dir1Angle
                angle_rad if both_directions else 0.0,  # 10. Dir2Angle
                False,                  # 11. OffsetReverse1
                False,                  # 12. OffsetReverse2
                0.0,                    # 13. OffsetDistance1
                0.0,                    # 14. OffsetDistance2
                0,                      # 15. ThinType
                0.0,                    # 16. ThinThickness1
                0.0,                    # 17. ThinThickness2
                merge,                  # 18. Merge
                False,                  # 19. UseFeatScope
                True                    # 20. UseAutoSelect
            )

            if feature is None:
                raise Exception("FeatureRevolve2 returned None - revolve failed (axis might not be selected with Mark=4)")

            print(f"[OK] Created boss revolve: angle={angle}°, both_directions={both_directions}, reverse={reverse}, merge={merge}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create boss revolve: {e}")
            return False

    @log_tool
    def revolve_cut(self, angle: float = 360.0, both_directions: bool = False, reverse: bool = False) -> bool:
        """
        Create a cut (remove material) revolve from the active sketch

        IMPORTANT: A rotation axis must be selected before calling this method!
        Use select_first_centerline() helper or manually select axis with Mark=4.

        Args:
            angle: Rotation angle in degrees (0-360, default 360.0 for full rotation)
            both_directions: Revolve cut in both directions (default False)
            reverse: Reverse revolution direction (default False)

        Returns:
            True if revolve cut created successfully

        SolidWorks API Reference:
            https://help.solidworks.com/2025/english/api/sldworksapi
            https://thecadcoder.com/solidworks-macros/create-revolve-cut-feature/
        """
        try:
            # Validation
            if angle <= 0 or angle > 360:
                raise Exception(f"Angle must be between 0 and 360 degrees, got {angle}")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # # Close sketch if active
            # active_sketch = model.GetActiveSketch2()
            # if active_sketch is not None:
            #     model.InsertSketch2(True)  # Toggle to close sketch
            #     self._verify_condition(
            #         lambda: model.GetActiveSketch2() is None,
            #         error_msg="Failed to close sketch before revolve cut"
            #     )

            # Convert angle from degrees to radians
            angle_rad = angle * math.pi / 180.0

            # Create cut revolve using FeatureRevolve2
            # NOTE: Same as boss but with IsCut=True
            feature = model.FeatureManager.FeatureRevolve2(
                not both_directions,    # 1. SingleDir
                True,                   # 2. IsSolid
                False,                  # 3. IsThin
                True,                   # 4. IsCut (removes material)
                reverse,                # 5. ReverseDir
                False,                  # 6. BothDirectionUpToSameEntity
                0,                      # 7. Dir1Type (swEndCondBlind)
                0,                      # 8. Dir2Type
                angle_rad,              # 9. Dir1Angle
                angle_rad if both_directions else 0.0,  # 10. Dir2Angle
                False,                  # 11. OffsetReverse1
                False,                  # 12. OffsetReverse2
                0.0,                    # 13. OffsetDistance1
                0.0,                    # 14. OffsetDistance2
                0,                      # 15. ThinType
                0.0,                    # 16. ThinThickness1
                0.0,                    # 17. ThinThickness2
                True,                   # 18. Merge
                False,                  # 19. UseFeatScope
                True                    # 20. UseAutoSelect
            )

            if feature is None:
                raise Exception("FeatureRevolve2 returned None - revolve cut failed (axis might not be selected with Mark=4)")

            print(f"[OK] Created cut revolve: angle={angle}°, both_directions={both_directions}, reverse={reverse}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create cut revolve: {e}")
            return False

    @log_tool
    def select_first_centerline(self) -> bool:
        """
        Helper function to auto-select the first centerline in the active sketch as rotation axis

        This is useful for revolve operations which require an axis to be selected with Mark=4.
        Call this before revolve_boss() or revolve_cut() if you want automatic axis selection.

        Returns:
            True if centerline found and selected successfully

        SolidWorks API Reference:
            Selection Mark=4 is required for revolve axis selection
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Get active sketch
            active_sketch = model.GetActiveSketch2()
            if active_sketch is None:
                raise Exception("No active sketch - create a sketch with a centerline first")

            # Get all sketch segments
            sketch_segments = active_sketch.GetSketchSegments()
            if sketch_segments is None:
                raise Exception("No sketch segments found")

            # Find first centerline
            for segment in sketch_segments:
                # Check if it's a construction line (centerline)
                if hasattr(segment, 'ConstructionGeometry') and segment.ConstructionGeometry:
                    # Get segment name/ID for selection
                    # Try to select this centerline with Mark=4 for revolve axis
                    segment_name = segment.GetName() if hasattr(segment, 'GetName') else None

                    if segment_name:
                        selected = model.Extension.SelectByID2(
                            segment_name,        # Name
                            "SKETCHSEGMENT",     # Type
                            0, 0, 0,             # x, y, z (not used)
                            False,               # Append to selection
                            4,                   # Mark=4 for revolve axis
                            None,                # Callout
                            0                    # SelectOption
                        )

                        if selected:
                            print(f"[OK] Selected centerline '{segment_name}' as revolve axis")
                            return True

            raise Exception("No centerline found in sketch - add a construction line to use as rotation axis")

        except Exception as e:
            print(f"[ERROR] Failed to select centerline: {e}")
            return False

    # ========== Fillet and Chamfer Features ==========

    @log_tool
    def create_fillet(self, radius: float) -> bool:
        """
        Create a constant radius fillet on pre-selected edge(s)

        IMPORTANT: Edge(s) must be selected before calling this method!
        Select edges manually or use selection API with type 'swSelEDGES'.

        Args:
            radius: Fillet radius in meters (must be > 0)

        Returns:
            True if fillet created successfully

        """
        try:
            # Validation
            if radius <= 0:
                raise Exception(f"Radius must be > 0, got {radius}")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Check if edges are selected
            sel_mgr = model.SelectionManager
            if sel_mgr is None or sel_mgr.GetSelectedObjectCount2(-1) == 0:
                raise Exception("No edges selected - select edge(s) before calling create_fillet")

            # Prepare empty arrays for simple fillet (required by API)
            empty_array = []

            # Create fillet using FeatureFillet3
            # Parameters: Options, R1, R2, Rho, Ftyp, OverflowType, ConicRhoType,
            #             RadiiArray, Dist2Array, RhoArray, SetBackArray,
            #             PointRadiusArray, PointDist2Array, PointRhoArray
            feature = model.FeatureManager.FeatureFillet3(
                195,            # Options (standard fillet options)
                radius,         # R1 - uniform radius
                radius,         # R2 - same as R1 for symmetric fillet
                0,              # Rho - conic shape (0 for circular)
                0,              # Ftyp - 0 = simple fillet
                0,              # OverflowType - default overflow
                0,              # ConicRhoType - circular profile
                empty_array,    # RadiiArray - not used for constant radius
                empty_array,    # Dist2Array - not used
                empty_array,    # RhoArray - not used
                empty_array,    # SetBackArray - not used
                empty_array,    # PointRadiusArray - not used
                empty_array,    # PointDist2Array - not used
                empty_array     # PointRhoArray - not used
            )

            if feature is None:
                raise Exception("FeatureFillet3 returned None - fillet creation failed")

            print(f"[OK] Created fillet: radius={radius}m")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create fillet: {e}")
            return False

    @log_tool
    def create_chamfer(self, width: float, angle: float = 45.0, flip: bool = False) -> bool:
        """
        Create a distance-angle chamfer on pre-selected edge(s)

        IMPORTANT: Edge(s) must be selected before calling this method!
        Select edges manually or use selection API with type 'swSelEDGES'.

        Args:
            width: Chamfer width/distance in meters (must be > 0)
            angle: Chamfer angle in degrees (default 45.0)
            flip: Flip measurement direction (default False)
                  False = angle from right face, True = angle from left face

        Returns:
            True if chamfer created successfully

        SolidWorks API Reference:
            https://help.solidworks.com/2025/english/api/sldworksapi
            https://thecadcoder.com/solidworks-macros/create-chamfer/
        """
        try:
            # Validation
            if width <= 0:
                raise Exception(f"Width must be > 0, got {width}")
            if not 0 < angle < 90:
                raise Exception(f"Angle must be between 0 and 90 degrees, got {angle}")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Check if edges are selected
            sel_mgr = model.SelectionManager
            if sel_mgr is None or sel_mgr.GetSelectedObjectCount2(-1) == 0:
                raise Exception("No edges selected - select edge(s) before calling create_chamfer")

            # Convert angle from degrees to radians (REQUIRED by API)
            angle_rad = angle * math.pi / 180.0

            # Create chamfer using FeatureChamfer
            # Parameters: Width (meters), Angle (radians), Flip (boolean)
            feature = model.FeatureChamfer(
                width,      # Width in meters
                angle_rad,  # Angle in radians
                flip        # Flip measurement direction
            )

            # Note: FeatureChamfer does not return a feature object in older versions
            # Success is indicated by no exception being raised

            print(f"[OK] Created chamfer: width={width}m, angle={angle}°, flip={flip}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create chamfer: {e}")
            return False

    # ========== Pattern Features ==========

    @log_tool
    def create_linear_pattern(
        self,
        d1_spacing: float,
        d1_instances: int,
        d1_reverse: bool = False,
        d2_spacing: float = 0.0,
        d2_instances: int = 1,
        d2_reverse: bool = False,
        geometry_pattern: bool = False
    ) -> bool:
        """
        Create a linear pattern of a pre-selected feature

        IMPORTANT: Must select before calling:
        - Mark 4: Feature to pattern (select from Feature Tree, not model geometry)
        - Mark 1: Edge/line for Direction 1
        - Mark 2: Edge/line for Direction 2 (if using 2 directions)

        Args:
            d1_spacing: Distance between instances in direction 1 (meters)
            d1_instances: Number of instances in direction 1 (including seed, must be >= 2)
            d1_reverse: Reverse direction 1 (default False)
            d2_spacing: Distance between instances in direction 2 (meters, 0 = no second direction)
            d2_instances: Number of instances in direction 2 (default 1 = single direction)
            d2_reverse: Reverse direction 2 (default False)
            geometry_pattern: Use geometry pattern (faster but limited, default False)

        Returns:
            True if linear pattern created successfully

        """
        try:
            # Validation
            if d1_spacing <= 0:
                raise Exception(f"D1 spacing must be > 0, got {d1_spacing}")
            if d1_instances < 2:
                raise Exception(f"D1 instances must be >= 2, got {d1_instances}")
            if d2_instances > 1 and d2_spacing <= 0:
                raise Exception(f"D2 spacing must be > 0 when d2_instances > 1, got {d2_spacing}")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Check selections
            sel_mgr = model.SelectionManager
            if sel_mgr is None or sel_mgr.GetSelectedObjectCount2(-1) < 2:
                raise Exception("Insufficient selections - need feature (Mark 4) and direction edge (Mark 1)")

            # Enum values (from SolidWorks API constants)
            swFmLPattern = 6  # Linear pattern feature type
            swPatternEndCondition_SpacingAndInstances = 1  # Spacing mode

            # Create linear pattern definition
            pattern_def = model.FeatureManager.CreateDefinition(swFmLPattern)
            if pattern_def is None:
                raise Exception("Failed to create linear pattern definition")

            # Configure Direction 1
            pattern_def.D1EndCondition = swPatternEndCondition_SpacingAndInstances
            pattern_def.D1Spacing = d1_spacing
            pattern_def.D1TotalInstances = d1_instances
            pattern_def.D1ReverseDirection = d1_reverse

            # Configure Direction 2 (if used)
            pattern_def.D2EndCondition = swPatternEndCondition_SpacingAndInstances
            pattern_def.D2Spacing = d2_spacing
            pattern_def.D2TotalInstances = d2_instances
            pattern_def.D2ReverseDirection = d2_reverse
            pattern_def.D2PatternSeedOnly = False

            # Additional options
            pattern_def.GeometryPattern = geometry_pattern
            pattern_def.VarySketch = False

            # Create the feature
            feature = model.FeatureManager.CreateFeature(pattern_def)

            if feature is None:
                raise Exception("CreateFeature returned None - linear pattern failed")

            print(f"[OK] Created linear pattern: D1={d1_instances}x{d1_spacing}m, D2={d2_instances}x{d2_spacing}m")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create linear pattern: {e}")
            return False

    @log_tool
    def create_circular_pattern(
        self,
        spacing_deg: float,
        instances: int,
        equal_spacing: bool = True,
        reverse: bool = False,
        spacing2_deg: float = 0.0,
        instances2: int = 1
    ) -> bool:
        """
        Create a circular pattern of a pre-selected feature

        IMPORTANT: Must select before calling:
        - Mark 4: Feature to pattern (select from Feature Tree, not model geometry)
        - Mark 1: Axis/edge for rotation (cylindrical face edge, axis, etc.)

        Args:
            spacing_deg: Angular spacing between instances in degrees (direction 1)
            instances: Number of instances including seed (must be >= 2)
            equal_spacing: Distribute instances uniformly (default True)
            reverse: Reverse rotation direction (default False)
            spacing2_deg: Angular spacing for direction 2 in degrees (0 = single direction)
            instances2: Number of instances in direction 2 (default 1 = single direction)

        Returns:
            True if circular pattern created successfully
        """
        try:
            # Validation
            if not 0 < spacing_deg <= 360:
                raise Exception(f"Spacing must be between 0 and 360 degrees, got {spacing_deg}")
            if instances < 2:
                raise Exception(f"Instances must be >= 2, got {instances}")
            if instances2 > 1 and not (0 < spacing2_deg <= 360):
                raise Exception(f"Spacing2 must be between 0 and 360 when instances2 > 1, got {spacing2_deg}")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Check selections
            sel_mgr = model.SelectionManager
            if sel_mgr is None or sel_mgr.GetSelectedObjectCount2(-1) < 2:
                raise Exception("Insufficient selections - need feature (Mark 4) and axis (Mark 1)")

            # Convert angles from degrees to radians
            spacing_rad = spacing_deg * math.pi / 180.0
            spacing2_rad = spacing2_deg * math.pi / 180.0 if instances2 > 1 else 0.0

            # Enum value (from SolidWorks API constants)
            swFmCirPattern = 5  # Circular pattern feature type

            # Create circular pattern definition
            pattern_def = model.FeatureManager.CreateDefinition(swFmCirPattern)
            if pattern_def is None:
                raise Exception("Failed to create circular pattern definition")

            # Configure pattern properties
            pattern_def.Spacing = spacing_rad  # Angular spacing in radians
            pattern_def.TotalInstances = instances
            pattern_def.EqualSpacing = equal_spacing
            pattern_def.BodyPattern = False  # Feature pattern, not body pattern

            # Direction 2 (optional)
            if instances2 > 1:
                pattern_def.Direction2 = True
                pattern_def.Spacing2 = spacing2_rad
                pattern_def.TotalInstances2 = instances2
                pattern_def.EqualSpacing2 = True
            else:
                pattern_def.Direction2 = False
                pattern_def.TotalInstances2 = 1

            # Create the feature
            feature = model.FeatureManager.CreateFeature(pattern_def)

            if feature is None:
                raise Exception("CreateFeature returned None - circular pattern failed")

            dir2_str = f", D2={instances2}x{spacing2_deg}°" if instances2 > 1 else ""
            print(f"[OK] Created circular pattern: {instances}x{spacing_deg}°{dir2_str}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create circular pattern: {e}")
            return False

    # ========== Sweep Features ==========

    @log_tool
    def create_sweep_boss(self, merge: bool = True) -> bool:
        """
        Create a boss (add material) sweep from pre-selected profile and path

        IMPORTANT: Select before calling (order doesn't matter):
        - Profile sketch (closed sketch for solid sweep)
        - Path sketch/edge/curve (defines sweep trajectory)

        Args:
            merge: Merge with existing bodies (default True)

        Returns:
            True if sweep created successfully
            https://thecadcoder.com/solidworks-macros/create-sweep-feature/
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc
            sel_mgr = model.SelectionManager

            # 1. VALIDATE SELECTIONS
            if sel_mgr is None:
                raise Exception("Selection manager not available")

            sel_count = sel_mgr.GetSelectedObjectCount2(-1)
            if sel_count < 2:
                raise Exception(f"Need 2 selections (profile + path), got {sel_count}")

            # 2. DEBUG SELECTION TYPES (CRITICAL STEP!)
            print(f"[DEBUG] Found {sel_count} selections:")
            for i in range(1, sel_count + 1):
                sel_type = sel_mgr.GetSelectedObjectType3(i, -1)
                sel_obj = sel_mgr.GetSelectedObject6(i, -1)
                obj_name = sel_obj.Name if hasattr(sel_obj, 'Name') else 'Unknown'
                print(f"[DEBUG] Selection {i}: type={sel_type}, name='{obj_name}'")

            # 3. DEFINE SELECTION TYPE ENUMS
            # Common types: SKETCHSEGMENT, EXTSKETCHSEGMENT, FACE, EDGE
            # We'll accept any sketch-related selections and assign roles based on order

            # Store selections (assuming first is profile, second is path)
            profile_obj = sel_mgr.GetSelectedObject6(1, -1)
            path_obj = sel_mgr.GetSelectedObject6(2, -1)

            profile_name = profile_obj.Name if hasattr(profile_obj, 'Name') else None
            path_name = path_obj.Name if hasattr(path_obj, 'Name') else None

            profile_type = sel_mgr.GetSelectedObjectType3(1, -1)
            path_type = sel_mgr.GetSelectedObjectType3(2, -1)

            if profile_name is None or path_name is None:
                raise Exception("Failed to get selection names")

            print(f"[DEBUG] Profile: '{profile_name}' (type={profile_type})")
            print(f"[DEBUG] Path: '{path_name}' (type={path_type})")

            # Determine selection type strings (common types)
            # We'll use generic approach - select by name and let SolidWorks figure it out
            profile_type_str = self._get_selection_type_string(profile_type)
            path_type_str = self._get_selection_type_string(path_type)

            print(f"[DEBUG] Profile type string: {profile_type_str}")
            print(f"[DEBUG] Path type string: {path_type_str}")

            # 4. CLEAR AND RESELECT WITH MARK VALUES
            model.ClearSelection2(True)

            # Mark values from The CAD Coder: Profile=1, Path=4
            success1 = model.Extension.SelectByID2(
                profile_name, profile_type_str,
                0, 0, 0,      # x, y, z (not used)
                False,        # Append (False for first)
                1,            # Mark = 1 (Profile)
                None, 0
            )

            success2 = model.Extension.SelectByID2(
                path_name, path_type_str,
                0, 0, 0,
                True,         # Append (True to keep previous)
                4,            # Mark = 4 (Path)
                None, 0
            )

            print(f"[DEBUG] Reselect results: profile={success1}, path={success2}")

            if not success1 or not success2:
                raise Exception(f"Reselection failed: profile={success1}, path={success2}")

            # 5. CREATE SWEEP USING InsertProtrusionSwept3 (proven working - 17 params)
            print(f"[DEBUG] Calling InsertProtrusionSwept3...")

            feature = model.FeatureManager.InsertProtrusionSwept3(
                False,  # 1. Propagate
                False,  # 2. IsThinBody (false = solid)
                0,      # 3. ThinType (0 = none)
                False,  # 4. Dir1Thin
                False,  # 5. Dir2Thin
                0,      # 6. StartEndSurfType
                0,      # 7. EndSurfType
                False,  # 8. KeepTangency
                0.0,    # 9. StartTangentWeight
                0.0,    # 10. EndTangentWeight
                0,      # 11. ProfileOrient (0 = follow path)
                0,      # 12. CurvatureType
                False,  # 13. AdvancedSmooth
                False,  # 14. AlignWithEndFaces
                True,   # 15. MergeSmoothFaces
                0.0,    # 16. TwistAngle
                merge   # 17. Merge
            )

            if feature is None:
                raise Exception("InsertProtrusionSwept3 returned None - check profile/path selections and Mark values")

            print(f"[OK] Created boss sweep: merge={merge}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create boss sweep: {e}")
            return False

    def _get_selection_type_string(self, sel_type: int) -> str:
        """
        Convert selection type integer to type string for SelectByID2

        Args:
            sel_type: Selection type from GetSelectedObjectType3

        Returns:
            Type string for SelectByID2
        """
        # Common selection type mappings (from SolidWorks API)
        type_map = {
            1: "EDGE",
            2: "FACE",
            4: "PLANE",
            6: "EXTSKETCHSEGMENT",  # External sketch segment
            9: "SKETCH",             # Complete sketch entity
            20: "SKETCHSEGMENT",     # Sketch segment
            22: "BODYFEATURE",       # Body feature
            76: "SOLIDBODY",         # Solid body
        }

        # Return mapped type or generic "ENTITY" if unknown
        return type_map.get(sel_type, "ENTITY")

    @log_tool
    def create_sweep_cut(self, merge: bool = True) -> bool:
        """
        Create a cut (remove material) sweep from pre-selected profile and path

        IMPORTANT: Select before calling (order doesn't matter):
        - Profile sketch (closed sketch for solid sweep)
        - Path sketch/edge/curve (defines sweep trajectory)

        Args:
            merge: Merge with existing bodies (default True)

        Returns:
            True if sweep cut created successfully

        SolidWorks API Reference:
            https://help.solidworks.com/2025/english/api/sldworksapi
            https://thecadcoder.com/solidworks-macros/create-sweep-cut-feature/
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc
            sel_mgr = model.SelectionManager

            # 1. VALIDATE SELECTIONS
            if sel_mgr is None:
                raise Exception("Selection manager not available")

            sel_count = sel_mgr.GetSelectedObjectCount2(-1)
            if sel_count < 2:
                raise Exception(f"Need 2 selections (profile + path), got {sel_count}")

            # 2. DEBUG SELECTION TYPES
            print(f"[DEBUG] Found {sel_count} selections:")
            for i in range(1, sel_count + 1):
                sel_type = sel_mgr.GetSelectedObjectType3(i, -1)
                sel_obj = sel_mgr.GetSelectedObject6(i, -1)
                obj_name = sel_obj.Name if hasattr(sel_obj, 'Name') else 'Unknown'
                print(f"[DEBUG] Selection {i}: type={sel_type}, name='{obj_name}'")

            # Store selections
            profile_obj = sel_mgr.GetSelectedObject6(1, -1)
            path_obj = sel_mgr.GetSelectedObject6(2, -1)

            profile_name = profile_obj.Name if hasattr(profile_obj, 'Name') else None
            path_name = path_obj.Name if hasattr(path_obj, 'Name') else None

            profile_type = sel_mgr.GetSelectedObjectType3(1, -1)
            path_type = sel_mgr.GetSelectedObjectType3(2, -1)

            if profile_name is None or path_name is None:
                raise Exception("Failed to get selection names")

            print(f"[DEBUG] Profile: '{profile_name}' (type={profile_type})")
            print(f"[DEBUG] Path: '{path_name}' (type={path_type})")

            profile_type_str = self._get_selection_type_string(profile_type)
            path_type_str = self._get_selection_type_string(path_type)

            # 3. CLEAR AND RESELECT WITH MARK VALUES
            model.ClearSelection2(True)

            success1 = model.Extension.SelectByID2(
                profile_name, profile_type_str,
                0, 0, 0,
                False,        # Append (False for first)
                1,            # Mark = 1 (Profile)
                None, 0
            )

            success2 = model.Extension.SelectByID2(
                path_name, path_type_str,
                0, 0, 0,
                True,         # Append (True to keep previous)
                4,            # Mark = 4 (Path)
                None, 0
            )

            print(f"[DEBUG] Reselect results: profile={success1}, path={success2}")

            if not success1 or not success2:
                raise Exception(f"Reselection failed: profile={success1}, path={success2}")

            # 4. CREATE SWEEP CUT USING InsertCutSwept3 (16 params)
            print(f"[DEBUG] Calling InsertCutSwept3...")

            feature = model.FeatureManager.InsertCutSwept3(
                False,  # 1. Propagate
                False,  # 2. IsThinBody (false = solid)
                0,      # 3. ThinType (0 = none)
                False,  # 4. Dir1Thin
                False,  # 5. Dir2Thin
                0,      # 6. StartEndSurfType
                0,      # 7. EndSurfType
                False,  # 8. KeepTangency
                0.0,    # 9. StartTangentWeight
                0.0,    # 10. EndTangentWeight
                0,      # 11. ProfileOrient (0 = follow path)
                0,      # 12. CurvatureType
                False,  # 13. AdvancedSmooth
                False,  # 14. AlignWithEndFaces
                0.0,    # 15. TwistAngle
                True    # 16. MergeSmoothFaces
            )

            if feature is None:
                raise Exception("InsertCutSwept3 returned None - check profile/path selections and Mark values")

            print(f"[OK] Created sweep cut: merge={merge}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create sweep cut: {e}")
            return False

    # ========== Mirror Features ==========

    @log_tool
    def create_mirror(
        self,
        mirror_bodies: bool = True,
        geometry_pattern: bool = False,
        merge: bool = True,
        knit: bool = False
    ) -> bool:
        """
        Create a mirror feature of pre-selected feature(s) across a plane

        IMPORTANT: Select before calling (will auto-apply Mark values):
        - Feature(s) to mirror (from Feature Tree, NOT model geometry)
        - Mirror plane (datum plane or planar face)
        Order doesn't matter - function will detect types automatically.

        Args:
            mirror_bodies: False = mirror features/faces, True = mirror solid bodies (default False)
            geometry_pattern: True = mirror geometry only (faster), False = solve entire feature (default False)
            merge: Merge mirrored bodies with original (default True, only for bodies)
            knit: Knit surfaces together (default False, only for surfaces)

        Returns:
            True if mirror feature created successfully

        SolidWorks API Reference:
            https://help.solidworks.com/2025/english/api/sldworksapi
            https://thecadcoder.com/solidworks-macros/create-mirror/
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc
            sel_mgr = model.SelectionManager

            # Check selections
            if sel_mgr is None:
                raise Exception("Selection manager not available")

            sel_count = sel_mgr.GetSelectedObjectCount2(-1)
            if sel_count < 2:
                raise Exception(f"Need 2 selections (feature + plane), got {sel_count}")

            # Selection type enums (from actual SolidWorks API)
            swSelBODYFEATURES = 22   # Body feature type (from Feature Tree)
            swSelSOLIDBODIES = 76    # Solid body type (from Solid Bodies folder)
            swSelDATUMPLANES = 4     # Datum plane type

            # Find feature/body and plane in current selections and get their names
            feature_name = None
            plane_name = None
            feature_type_str = None
            plane_type_str = None

            print(f"[DEBUG] Found {sel_count} selections:")
            for i in range(1, sel_count + 1):
                sel_type = sel_mgr.GetSelectedObjectType3(i, -1)
                sel_obj = sel_mgr.GetSelectedObject6(i, -1)
                print(f"[DEBUG] Selection {i}: type={sel_type}")

                if sel_type == swSelBODYFEATURES:
                    # Feature object - get its name
                    try:
                        feature_name = sel_obj.Name
                        feature_type_str = "BODYFEATURE"
                        print(f"[DEBUG] Identified as FEATURE: '{feature_name}'")

                        if mirror_bodies:
                            print(f"[WARNING] You selected a FEATURE but mirror_bodies=True")
                            print(f"[WARNING] For body mirroring, select from 'Solid Bodies' folder instead")
                    except:
                        raise Exception("Failed to get feature name")

                elif sel_type == swSelSOLIDBODIES:
                    # Solid body object - get its name
                    try:
                        feature_name = sel_obj.Name
                        feature_type_str = "SOLIDBODY"
                        print(f"[DEBUG] Identified as SOLID BODY: '{feature_name}'")
                    except:
                        raise Exception("Failed to get body name")

                elif sel_type == swSelDATUMPLANES:
                    # Plane object - get its name
                    try:
                        plane_name = sel_obj.Name
                        plane_type_str = "PLANE"
                        print(f"[DEBUG] Identified as PLANE: '{plane_name}'")
                    except:
                        raise Exception("Failed to get plane name")

            if feature_name is None:
                if mirror_bodies:
                    raise Exception("No body/feature selected - expand 'Solid Bodies' folder and select a body")
                else:
                    raise Exception("No feature selected - select feature from Feature Tree")
            if plane_name is None:
                raise Exception("No plane selected - select datum plane or planar face")

            # Clear current selections
            model.ClearSelection2(True)

            # Reselect with proper Mark values using SelectByID2
            # Mark values: Features=1, Faces=128, Bodies=256, Plane=2
            mark_value = 256 if mirror_bodies else 1
            print(f"[DEBUG] Using Mark={mark_value} ({'BODY' if mirror_bodies else 'FEATURE'})")

            # Select feature/body with appropriate Mark
            success1 = model.Extension.SelectByID2(
                feature_name,       # Name
                feature_type_str,   # Type
                0, 0, 0,           # x, y, z (not used)
                False,             # Append
                mark_value,        # Mark = 1 (features) or 256 (bodies)
                None,              # Callout
                0                  # SelectOption
            )
            print(f"[DEBUG] SelectByID2 for {feature_type_str}: {success1}")

            # Select plane with Mark=2
            success2 = model.Extension.SelectByID2(
                plane_name,        # Name
                plane_type_str,    # Type
                0, 0, 0,          # x, y, z (not used)
                True,             # Append = True (keep previous selection)
                2,                # Mark = 2 (mirror plane)
                None,             # Callout
                0                 # SelectOption
            )
            print(f"[DEBUG] SelectByID2 for {plane_type_str}: {success2}")

            if not success1 or not success2:
                raise Exception(f"Failed to reselect: feature={success1}, plane={success2}")

            # Enum value for feature scope (1 = all bodies)
            swFeatureScope_AllBodies = 1

            # Create mirror feature using InsertMirrorFeature2
            # Parameters: BMirrorBody, BGeometryPattern, BMerge, BKnit, ScopeOptions
            feature = model.FeatureManager.InsertMirrorFeature2(
                mirror_bodies,              # False = features/faces, True = bodies
                geometry_pattern,           # True = geometry only, False = solve feature
                merge,                      # Merge results
                knit,                       # Knit surfaces (for surfaces only)
                swFeatureScope_AllBodies    # Scope: 1 = all bodies
            )

            if feature is None:
                raise Exception("InsertMirrorFeature2 returned None - mirror creation failed")

            mirror_type = "bodies" if mirror_bodies else "features"
            print(f"[OK] Created mirror: type={mirror_type}, geometry_pattern={geometry_pattern}, merge={merge}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create mirror: {e}")
            return False
