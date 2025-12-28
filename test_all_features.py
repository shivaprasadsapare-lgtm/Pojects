# test_all_features.py
# Direct test for ALL gRPC Feature APIs
# Run: python test_all_features.py

from src.services.grpc_sketch_service import GrpcSketchService
from src.services.grpc_feature_service import GrpcFeatureService
from src.services.grpc_document_service import GrpcDocumentService
import time

sketch = GrpcSketchService('localhost:50051')
feature = GrpcFeatureService('localhost:50051')
doc = GrpcDocumentService('localhost:50051')

def test(name, result):
    success = result.get("success", False)
    msg = result.get("message", str(result))
    feat = result.get("feature_name", result.get("sketch_name", ""))
    status = "✓" if success else "✗"
    print(f"  {status} {name}: {msg} {f'[{feat}]' if feat else ''}")
    return success

def pause(msg=""):
    input(f"\n>>> {msg} Press ENTER to continue...")
    print()

print("\n" + "="*60)
print("SOLIDWORKS FEATURE API TEST SUITE")
print("="*60)

# ============================================================
pause("Open SolidWorks with a NEW PART.")

print("\n[TEST 1] EXTRUDE BOSS")
print("-"*40)
test("Create sketch", sketch.create_sketch_on_plane("Front Plane"))
test("Create rectangle", sketch.create_rectangle("base", 0.025, 0.025, 0.05, 0.05))
test("Extrude boss 30mm", feature.extrude_boss(depth=0.03))

# ============================================================
print("\n[TEST 2] REFERENCE PLANE")
print("-"*40)
test("Create plane +30mm", feature.create_reference_plane("Front Plane", 8, 0.03))

# ============================================================
print("\n[TEST 3] EXTRUDE CUT")
print("-"*40)
test("Create sketch on Plane1", sketch.create_sketch_on_plane("Plane1"))
test("Create circle", sketch.create_circle("hole", 0.025, 0.025, 0.008))
test("Extrude cut through all", feature.extrude_cut(through_all=True))

# ============================================================
print("\n[TEST 4] FILLET")
print("-"*40)
test("Create fillet 3mm", feature.create_fillet(radius=0.003, edge_points=[[0.05, 0.025, 0.015]]))

# ============================================================
print("\n[TEST 5] CHAMFER")
print("-"*40)
test("Create chamfer 2mm", feature.create_chamfer(width=0.002, edge_points=[[0, 0.025, 0.015]]))

# ============================================================
print("\n[TEST 6] REFERENCE AXIS")
print("-"*40)
test("Create axis", feature.create_reference_axis("Front Plane", "PLANE", "Top Plane", "PLANE"))

# ============================================================
print("\n[TEST 7] SHELL")
print("-"*40)
test("Create shell 2mm", feature.create_shell(thickness=0.002, face_points=[[0.025, 0.025, 0.03]]))

pause("Check results so far. Create NEW PART for next tests.")

# ============================================================
print("\n[TEST 8] MIRROR")
print("-"*40)
test("Create sketch", sketch.create_sketch_on_plane("Front Plane"))
test("Create circle", sketch.create_circle("cyl", 0.03, 0.02, 0.01))
result = feature.extrude_boss(depth=0.02)
test("Extrude boss", result)
feat_name = result.get("feature_name", "Boss-Extrude1")
test(f"Mirror {feat_name}", feature.create_mirror(feature_name=feat_name, mirror_plane="Right Plane"))

pause("Check mirror. Create NEW PART for revolve test.")

# ============================================================
print("\n[TEST 9] REVOLVE")
print("-"*40)
test("Create sketch", sketch.create_sketch_on_plane("Front Plane"))
test("Line 1 (bottom)", sketch.create_line("l1", 0.01, 0, 0.03, 0, False))
test("Line 2 (right)", sketch.create_line("l2", 0.03, 0, 0.03, 0.05, False))
test("Line 3 (top)", sketch.create_line("l3", 0.03, 0.05, 0.01, 0.05, False))
test("Line 4 (left)", sketch.create_line("l4", 0.01, 0.05, 0.01, 0, False))
test("Centerline (axis)", sketch.create_centerline("axis", 0, 0, 0, 0.06))
test("Revolve boss 360°", feature.revolve_boss(angle=360))

pause("Check revolve. Create NEW PART for sweep test.")

# ============================================================
print("\n[TEST 10] SWEEP")
print("-"*40)
test("Create path sketch", sketch.create_sketch_on_plane("Front Plane"))
test("Create path line", sketch.create_line("path", 0, 0, 0.1, 0, False))
path_result = sketch.close_sketch()
test("Close path sketch", path_result)
path_name = path_result.get("sketch_name", "Sketch1")

test("Create profile sketch", sketch.create_sketch_on_plane("Right Plane"))
test("Create profile circle", sketch.create_circle("profile", 0, 0, 0.01))
profile_result = sketch.close_sketch()
test("Close profile sketch", profile_result)
profile_name = profile_result.get("sketch_name", "Sketch2")

print(f"    Using: profile={profile_name}, path={path_name}")
test("Create sweep boss", feature.create_sweep_boss(profile_name=profile_name, path_name=path_name))

pause("Check sweep. Create NEW PART for loft test.")

# ============================================================
print("\n[TEST 11] LOFT")
print("-"*40)
test("Create sketch 1", sketch.create_sketch_on_plane("Front Plane"))
test("Create circle r=20mm", sketch.create_circle("loft1", 0, 0, 0.02))
test("Close sketch 1", sketch.close_sketch())

test("Create ref plane +50mm", feature.create_reference_plane("Front Plane", 8, 0.05))

test("Create sketch 2", sketch.create_sketch_on_plane("Plane1"))
test("Create rectangle", sketch.create_rectangle("loft2", 0, 0, 0.03, 0.03))
test("Close sketch 2", sketch.close_sketch())

test("Select Sketch1", feature.select_by_name("Sketch1", "SKETCH", mark=1))
test("Select Sketch2", feature.select_by_name("Sketch2", "SKETCH", mark=1, append=True))
test("Create loft boss", feature.create_loft_boss())

pause("Check loft. Create NEW PART for pattern tests.")

# ============================================================
print("\n[TEST 12] CIRCULAR PATTERN")
print("-"*40)
test("Create sketch", sketch.create_sketch_on_plane("Front Plane"))
test("Create base circle", sketch.create_circle("base", 0, 0, 0.04))
test("Extrude base", feature.extrude_boss(depth=0.01))

test("Create ref plane +10mm", feature.create_reference_plane("Front Plane", 8, 0.01))
test("Create axis", feature.create_reference_axis("Front Plane", "PLANE", "Right Plane", "PLANE"))

test("Create sketch for hole", sketch.create_sketch_on_plane("Plane1"))
test("Create hole circle", sketch.create_circle("hole", 0.025, 0, 0.003))
cut_result = feature.extrude_cut(through_all=True)
test("Extrude cut", cut_result)
cut_name = cut_result.get("feature_name", "Cut-Extrude1")

test("Circular pattern 6x", feature.create_circular_pattern(
    spacing=360,
    instances=6,
    feature_name=cut_name,
    axis_name="Axis1",
    equal_spacing=True
))

pause("Check circular pattern. Create NEW PART for linear pattern.")

# ============================================================
print("\n[TEST 13] LINEAR PATTERN")
print("-"*40)
test("Create sketch", sketch.create_sketch_on_plane("Front Plane"))
test("Create rectangle", sketch.create_rectangle("base", 0.05, 0.025, 0.1, 0.05))
test("Extrude base", feature.extrude_boss(depth=0.01))

test("Create ref plane +10mm", feature.create_reference_plane("Front Plane", 8, 0.01))
test("Create axis", feature.create_reference_axis("Front Plane", "PLANE", "Top Plane", "PLANE"))

test("Create sketch for hole", sketch.create_sketch_on_plane("Plane1"))
test("Create hole", sketch.create_circle("hole", 0.01, 0.025, 0.003))
cut_result = feature.extrude_cut(through_all=True)
test("Extrude cut", cut_result)
cut_name = cut_result.get("feature_name", "Cut-Extrude1")

test("Linear pattern 5x", feature.create_linear_pattern(
    d1_spacing=0.02,
    d1_instances=5,
    feature_name=cut_name,
    direction1_axis="Axis1"
))

# ============================================================
print("\n" + "="*60)
print("ALL TESTS COMPLETE!")
print("="*60)
