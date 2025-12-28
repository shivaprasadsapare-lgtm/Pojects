"""
Sketch Service
Handles sketch creation, editing, and management for SolidWorks models
"""
import time
from typing import Optional, Any
from agno.agent import Agent

from src.utils.tool_logger import log_tool


class SketchService:
    """Service for creating and managing SolidWorks sketches"""

    def __init__(self, sw_app):
        """
        Initialize Sketch Service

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

    # ========== Sketch Creation and Management ==========

    @log_tool
    def create_sketch_on_plane(self, plane_name: str = "Front") -> bool:
        """
        Create a new sketch on a reference plane

        Args:
            plane_name: Name of the plane ("Front", "Top", "Right")

        Returns:
            True if sketch created successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc
            model_ext = model.Extension

            # Clear selection
            model.ClearSelection2(True)

            # Select the plane using SelectByID2 (more reliable than FeatureByName)
            plane_selected = model_ext.SelectByID2(
                plane_name + " Plane",  # Name
                "PLANE",                 # Type
                0, 0, 0,                # x, y, z (not used for planes)
                False,                  # Append
                0,                      # Mark
                None,                   # Callout
                0                       # SelectOption
            )

            if not plane_selected:
                raise Exception(f"Failed to select plane '{plane_name} Plane'")

            # Insert sketch
            model.InsertSketch2(True)

            # Verify sketch activated
            self._verify_condition(
                lambda: model.GetActiveSketch2() is not None,
                error_msg=f"Sketch activation timeout on {plane_name} plane"
            )

            print(f"[OK] Created sketch on {plane_name} plane")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create sketch: {e}")
            return False

    @log_tool
    def insert_sketch(self) -> bool:
        """
        Insert a new sketch on the currently selected plane or face

        Returns:
            True if sketch inserted successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc
            model.InsertSketch2(True)

            # Verify sketch activated
            self._verify_condition(
                lambda: model.GetActiveSketch2() is not None,
                error_msg="Sketch activation timeout"
            )

            print("[OK] Sketch inserted")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to insert sketch: {e}")
            return False

    @log_tool
    def close_sketch(self) -> bool:
        """
        Exit the active sketch

        Returns:
            True if successfully exited sketch
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc
            model.InsertSketch2(True)  # Toggle to close

            # Verify sketch closed
            self._verify_condition(
                lambda: model.GetActiveSketch2() is None,
                error_msg="Sketch close timeout"
            )

            print("[OK] Sketch closed")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to close sketch: {e}")
            return False

    @log_tool
    def get_active_sketch(self) -> Optional[Any]:
        """
        Get the currently active sketch

        Returns:
            Active sketch object or None
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                return None

            model = doc
            sketch = model.GetActiveSketch2()

            if sketch:
                print("[OK] Active sketch retrieved")
            else:
                print("[INFO] No active sketch")

            return sketch

        except Exception as e:
            print(f"[ERROR] Failed to get active sketch: {e}")
            return None

    # ========== Sketch Entities - Lines ==========

    @log_tool
    def create_line(self, x1: float, y1: float, x2: float, y2: float) -> bool:
        """
        Create a line in the active sketch

        Args:
            x1, y1: Start point coordinates (in meters)
            x2, y2: End point coordinates (in meters)

        Returns:
            True if line created successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Ensure a sketch is active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is None:
                raise Exception("No active sketch. Create a sketch first using create_sketch_on_plane()")

            sketch_manager = model.SketchManager

            # Create line (coordinates in meters)
            line = sketch_manager.CreateLine(x1, y1, 0.0, x2, y2, 0.0)

            if line is None:
                raise Exception("Failed to create line")

            print(f"[OK] Created line from ({x1}, {y1}) to ({x2}, {y2})")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create line: {e}")
            return False

    @log_tool
    def create_centerline(self, x1: float, y1: float, x2: float, y2: float) -> bool:
        """
        Create a centerline (construction line) in the active sketch

        Args:
            x1, y1: Start point coordinates (in meters)
            x2, y2: End point coordinates (in meters)

        Returns:
            True if centerline created successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Ensure a sketch is active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is None:
                raise Exception("No active sketch. Create a sketch first using create_sketch_on_plane()")

            sketch_manager = model.SketchManager

            # Create centerline
            line = sketch_manager.CreateCenterLine(x1, y1, 0.0, x2, y2, 0.0)

            if line is None:
                raise Exception("Failed to create centerline")

            print(f"[OK] Created centerline from ({x1}, {y1}) to ({x2}, {y2})")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create centerline: {e}")
            return False

    # ========== Sketch Entities - Circles and Arcs ==========

    @log_tool
    def create_circle(self, center_x: float, center_y: float, radius: float) -> bool:
        """
        Create a circle in the active sketch

        Args:
            center_x, center_y: Center point coordinates (in meters)
            radius: Circle radius (in meters)

        Returns:
            True if circle created successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Ensure a sketch is active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is None:
                raise Exception("No active sketch. Create a sketch first using create_sketch_on_plane()")

            sketch_manager = model.SketchManager

            # Create circle by center and radius
            circle = sketch_manager.CreateCircleByRadius(center_x, center_y, 0.0, radius)

            if circle is None:
                raise Exception("Failed to create circle")

            print(f"[OK] Created circle at ({center_x}, {center_y}) with radius {radius}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create circle: {e}")
            return False

    @log_tool
    def create_arc(self, center_x: float, center_y: float,
                   start_x: float, start_y: float,
                   end_x: float, end_y: float,
                   direction: int = 1) -> bool:
        """
        Create an arc in the active sketch

        Args:
            center_x, center_y: Center point coordinates (in meters)
            start_x, start_y: Start point coordinates (in meters)
            end_x, end_y: End point coordinates (in meters)
            direction: Arc direction (1 = counterclockwise, -1 = clockwise)

        Returns:
            True if arc created successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Ensure a sketch is active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is None:
                raise Exception("No active sketch. Create a sketch first using create_sketch_on_plane()")

            sketch_manager = model.SketchManager

            # Create arc
            arc = sketch_manager.CreateArc(
                center_x, center_y, 0.0,
                start_x, start_y, 0.0,
                end_x, end_y, 0.0,
                direction
            )

            if arc is None:
                raise Exception("Failed to create arc")

            print(f"[OK] Created arc centered at ({center_x}, {center_y})")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create arc: {e}")
            return False

    # ========== Sketch Entities - Rectangles ==========

    @log_tool
    def create_rectangle(self, x1: float, y1: float, x2: float, y2: float) -> bool:
        """
        Create a corner rectangle in the active sketch

        Args:
            x1, y1: First corner coordinates (in meters)
            x2, y2: Opposite corner coordinates (in meters)

        Returns:
            True if rectangle created successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Ensure a sketch is active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is None:
                raise Exception("No active sketch. Create a sketch first using create_sketch_on_plane()")

            sketch_manager = model.SketchManager

            # Create corner rectangle
            rectangle = sketch_manager.CreateCornerRectangle(x1, y1, 0.0, x2, y2, 0.0)

            if rectangle is None:
                raise Exception("Failed to create rectangle")

            print(f"[OK] Created rectangle from ({x1}, {y1}) to ({x2}, {y2})")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create rectangle: {e}")
            return False

    @log_tool
    def create_center_rectangle(self, center_x: float, center_y: float,
                                width: float, height: float) -> bool:
        """
        Create a center rectangle in the active sketch

        Args:
            center_x, center_y: Center point coordinates (in meters)
            width: Rectangle width (in meters)
            height: Rectangle height (in meters)

        Returns:
            True if rectangle created successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Ensure a sketch is active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is None:
                raise Exception("No active sketch. Create a sketch first using create_sketch_on_plane()")

            sketch_manager = model.SketchManager

            # Calculate corner from center and dimensions
            x2 = center_x + width / 2
            y2 = center_y + height / 2

            sketch_manager.CreateCenterRectangle(
                center_x, center_y, 0.0,
                x2, y2, 0.0
            )

            print(f"[OK] Created center rectangle at ({center_x}, {center_y}), size {width}x{height}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create center rectangle: {e}")
            return False

    # ========== Sketch Entities - Polygons ==========

    @log_tool
    def create_polygon(
        self,
        center_x: float,
        center_y: float,
        radius: float,
        num_sides: int
    ) -> bool:
        """
        Create a polygon in the active sketch

        Args:
            center_x: Center X coordinate (in meters)
            center_y: Center Y coordinate (in meters)
            radius: Distance from center to vertices (in meters)
            num_sides: Number of sides (3-100), required parameter

        Returns:
            True if polygon created successfully
        """
        try:
            if num_sides < 3 or num_sides > 100:
                raise Exception("Number of sides must be between 3 and 100")

            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Ensure a sketch is active
            active_sketch = model.GetActiveSketch2()
            if active_sketch is None:
                raise Exception("No active sketch. Create a sketch first using create_sketch_on_plane()")

            sketch_manager = model.SketchManager

            # Calculate point on polygon (Xp, Yp, Zp) from center and radius
            # Point at 0 degrees (to the right of center)
            Xp = center_x + radius
            Yp = center_y
            Zp = 0.0

            # Create polygon
            sketch_manager.CreatePolygon(
                XC=center_x,
                YC=center_y,
                Zc=0.0,
                Xp=Xp,
                Yp=Yp,
                Zp=Zp,
                Sides=num_sides,
                Inscribed=False  # False = circumscribed (point on vertex)
            )

            print(f"[OK] Created {num_sides}-sided polygon at ({center_x}, {center_y})")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to create polygon: {e}")
            return False

    # ========== Sketch Relations ==========

    # @log_tool
    def add_relation(self, relation_type: str) -> bool:
        """
        Add a geometric relation to selected sketch entities

        Args:
            relation_type: Type of relation - options:
                "Perpendicular", "Parallel", "Tangent", "Concentric",
                "Coincident", "Horizontal", "Vertical", "Equal",
                "Midpoint", "Symmetric", "Colinear"

        Returns:
            True if relation added successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc
            sketch_manager = model.SketchManager

            # Map relation type names to SolidWorks constants
            relation_map = {
                "perpendicular": "sgPERPENDICULAR",
                "parallel": "sgPARALLEL",
                "tangent": "sgTANGENT",
                "concentric": "sgCONCENTRIC",
                "coincident": "sgCOINCIDENT",
                "horizontal": "sgHORIZONTAL2D",
                "vertical": "sgVERTICAL2D",
                "equal": "sgSAMELENGTH",
                "midpoint": "sgATMIDDLE",
                "symmetric": "sgSYMMETRIC",
                "colinear": "sgCOLINEAR",
                "fix": "sgFIXED",

            }


    

            relation_key = relation_type.lower()
            if relation_key not in relation_map:
                raise Exception(f"Unknown relation type: {relation_type}")

            relation_const = relation_map[relation_key]

            # Add relation to selected entities
            # sketch_manager.SketchAddConstraints(relation_const)
            model.SketchAddConstraints(relation_const)

            print(f"[OK] Added {relation_type} relation")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to add relation: {e}")
            return False

    # ========== Sketch Dimensions ==========

    @log_tool
    def add_dimension(self, x: float, y: float) -> bool:
        """
        Add a smart dimension to selected sketch entities

        Args:
            x, y: Position for dimension text (in meters)

        Returns:
            True if dimension added successfully
        """
        try:
            doc = self.sw_app.IActiveDoc2
            if doc is None:
                raise Exception("No active document")

            model = doc

            # Add smart dimension at specified position
            model.AddDimension2(x, y, 0.0)

            print(f"[OK] Added dimension at ({x}, {y})")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to add dimension: {e}")
            return False

    # ========== Agent Integration ==========

    def agent(self):
        """
        Create an agent for sketch operations

        Returns:
            Agent configured with sketch tools
        """
        agent = Agent(
            name="SolidWorks Sketch Service",
            role="Service for creating and managing sketches in SolidWorks",
            tools=[
                self.create_sketch_on_plane,
                self.insert_sketch,
                self.close_sketch,
                self.create_line,
                self.create_centerline,
                self.create_circle,
                self.create_arc,
                self.create_rectangle,
                self.create_center_rectangle,
                self.create_polygon,
                self.add_relation,
                self.add_dimension,
            ],
        )
        return agent
