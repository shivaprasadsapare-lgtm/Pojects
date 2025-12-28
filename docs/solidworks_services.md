  Core Creation Services (Must-Have):

  1. sketch_service.py ⭐⭐⭐
    - Create/activate sketches on planes
    - Add sketch entities (lines, circles, arcs, rectangles, polygons)     
    - Add sketch relations (perpendicular, parallel, tangent)
    - Add sketch dimensions
    - Close/edit sketches
  2. feature_service.py ⭐⭐⭐
    - Extrude (boss, cut)
    - Revolve
    - Sweep, loft
    - Fillet, chamfer
    - Hole wizard
    - Linear/circular patterns
    - Mirror features
  3. assembly_service.py ⭐⭐⭐
    - Insert components
    - Add mates (coincident, parallel, perpendicular, distance, angle)     
    - Component transformations (move, rotate)
    - Assembly features (cuts, holes across components)
    - Exploded views
  4. drawing_service.py ⭐⭐
    - Create drawing sheets
    - Insert standard views (front, top, right, isometric)
    - Insert section views
    - Add dimensions and annotations
    - Insert BOM tables
    - Balloons and leaders

  ---
  Intelligence & Geometry Services:

  5. geometry_service.py ⭐⭐
    - Get face/edge/vertex data
    - Calculate face normals
    - Get bounding boxes
    - Surface area, volume calculations
    - Geometric queries
  6. reference_geometry_service.py ⭐
    - Create reference planes
    - Create axes
    - Create coordinate systems
    - Create points
  7. measurement_service.py ⭐
    - Measure distances
    - Measure angles
    - Check clearances
    - Interference detection

  ---
  Design Management Services:

  8. dimension_service.py ⭐⭐
    - Read/write dimensions
    - Manage equations
    - Global variables
    - Design tables
  9. material_service.py ⭐
    - Assign materials
    - Get material properties
    - Custom materials
  10. validation_service.py
    - Check for errors
    - Feature rebuild status
    - Design rule checks

  ---
  Utility Services:

  11. selection_service.py
    - Select by coordinates
    - Select by name/ID
    - Selection filters
    - Selection sets
  12. view_service.py
    - Camera control
    - Zoom, rotate, pan
    - View orientations
    - Display states

  ---
  Recommended Priority Order:

  Phase 1 (Foundation):
  1. sketch_service.py
  2. feature_service.py
  3. geometry_service.py
  4. reference_geometry_service.py

  Phase 2 (Assembly):
  5. assembly_service.py
  6. measurement_service.py
  7. dimension_service.py

  Phase 3 (Documentation):
  8. drawing_service.py
  9. material_service.py
  10. validation_service.py
