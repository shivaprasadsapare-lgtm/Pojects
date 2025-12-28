using Grpc.Core;
using SolidWorksWrapper.Grpc;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

namespace SolidWorksWrapper.Services
{
    public class SketchService
    {
        private readonly ISldWorks _swApp;

        public SketchService(ISldWorks swApp)
        {
            _swApp = swApp;
        }

        // ========== Sketch Plane Operations ==========

        public Task<CreateSketchOnPlaneResponse> CreateSketchOnPlane(CreateSketchOnPlaneRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;

                if (model == null || model.GetType() != (int)swDocumentTypes_e.swDocPART)
                {
                    return Task.FromResult(new CreateSketchOnPlaneResponse
                    {
                        Success = false,
                        Message = "Open a PART document in SolidWorks."
                    });
                }

                // Close any active sketch
                if (model.SketchManager.ActiveSketch != null)
                {
                    model.SketchManager.InsertSketch(true);
                }

                // Try to select the plane with exact name first
                string planeName = request.PlaneName;
                bool selected = model.Extension.SelectByID2(
                    planeName,
                    "PLANE",
                    0, 0, 0,
                    false,
                    0,
                    null,
                    0
                );

                // If failed and name doesn't end with " Plane", try adding suffix
                // (for backward compatibility: "Front" → "Front Plane")
                if (!selected && !planeName.EndsWith(" Plane", StringComparison.OrdinalIgnoreCase))
                {
                    string planeNameWithSuffix = planeName + " Plane";
                    selected = model.Extension.SelectByID2(
                        planeNameWithSuffix,
                        "PLANE",
                        0, 0, 0,
                        false,
                        0,
                        null,
                        0
                    );
                    if (selected) planeName = planeNameWithSuffix;
                }

                if (!selected)
                {
                    return Task.FromResult(new CreateSketchOnPlaneResponse
                    {
                        Success = false,
                        Message = $"Failed to select plane: {request.PlaneName}. Try exact name like 'Plane1' or 'Front Plane'"
                    });
                }

                // Start sketch
                model.SketchManager.InsertSketch(true);

                return Task.FromResult(new CreateSketchOnPlaneResponse
                {
                    Success = true,
                    Message = $"Sketch created on {request.PlaneName}"
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new CreateSketchOnPlaneResponse
                {
                    Success = false,
                    Message = ex.Message
                });
            }
        }

        public Task<CloseSketchResponse> CloseSketch(CloseSketchRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;

                if (model == null)
                {
                    return Task.FromResult(new CloseSketchResponse
                    {
                        Success = false,
                        Message = "No active document"
                    });
                }

                // Get sketch name before closing (for selection after)
                var activeSketch = model.SketchManager.ActiveSketch;
                string sketchName = "";
                if (activeSketch != null)
                {
                    // Get the sketch as a Feature to access its name
                    var sketchFeature = activeSketch as Feature;
                    sketchName = sketchFeature?.Name ?? "";
                }

                // Exit sketch
                model.SketchManager.InsertSketch(true);

                // CRITICAL: Rebuild model to register sketch in Feature Tree
                model.EditRebuild3();

                // Select the closed sketch so it's ready for feature operations
                if (!string.IsNullOrEmpty(sketchName))
                {
                    model.ClearSelection2(true);
                    model.Extension.SelectByID2(
                        sketchName,
                        "SKETCH",
                        0, 0, 0,
                        false,
                        0,
                        null,
                        0
                    );
                }

                return Task.FromResult(new CloseSketchResponse
                {
                    Success = true,
                    Message = $"Sketch '{sketchName}' closed and selected",
                    SketchName = sketchName
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new CloseSketchResponse
                {
                    Success = false,
                    Message = ex.Message
                });
            }
        }

        public Task<InsertSketchResponse> InsertSketch(InsertSketchRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;

                if (model == null)
                {
                    return Task.FromResult(new InsertSketchResponse
                    {
                        Success = false,
                        Message = "No active document"
                    });
                }

                // Insert sketch on selected face/plane
                model.SketchManager.InsertSketch(true);

                var sketch = model.SketchManager.ActiveSketch;
                string sketchName = sketch != null ? ((Feature)sketch).Name : "";

                return Task.FromResult(new InsertSketchResponse
                {
                    Success = true,
                    Message = "Sketch inserted successfully",
                    SketchName = sketchName
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new InsertSketchResponse
                {
                    Success = false,
                    Message = ex.Message
                });
            }
        }

        public Task<GetActiveSketchResponse> GetActiveSketch(GetActiveSketchRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;

                if (model == null)
                {
                    return Task.FromResult(new GetActiveSketchResponse
                    {
                        HasActiveSketch = false,
                        Message = "No active document"
                    });
                }

                var sketch = model.SketchManager.ActiveSketch;
                bool hasSketch = sketch != null;
                string sketchName = hasSketch ? ((Feature)sketch).Name : "";

                return Task.FromResult(new GetActiveSketchResponse
                {
                    HasActiveSketch = hasSketch,
                    SketchName = sketchName,
                    Message = hasSketch ? $"Active sketch: {sketchName}" : "No active sketch"
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new GetActiveSketchResponse
                {
                    HasActiveSketch = false,
                    Message = ex.Message
                });
            }
        }

        // ========== Sketch Entity Creation ==========

        public Task<OperationResult> CreateLine(CreateLineRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                var line = model.SketchManager.CreateLine(request.X1, request.Y1, 0, request.X2, request.Y2, 0);
                if (line == null) return FailOp("Failed to create line");

                var segment = (SketchSegment)line;
                segment.ConstructionGeometry = request.Construction;

                return SuccessOp("Line created successfully", request.Name);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        public Task<OperationResult> CreateCircle(CreateCircleRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                var circle = model.SketchManager.CreateCircleByRadius(request.CenterX, request.CenterY, 0, request.Radius);
                if (circle == null) return FailOp("Failed to create circle");

                return SuccessOp("Circle created successfully", request.Name);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        public Task<OperationResult> CreateRectangle(CreateRectangleRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                double halfWidth = request.Width / 2.0;
                double halfHeight = request.Height / 2.0;
                var rect = model.SketchManager.CreateCenterRectangle(
                    request.CenterX, request.CenterY, 0,
                    request.CenterX + halfWidth, request.CenterY + halfHeight, 0);

                if (rect == null) return FailOp("Failed to create rectangle");
                return SuccessOp("Rectangle created successfully", request.Name);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        public Task<OperationResult> CreateCornerRectangle(CreateCornerRectangleRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                var rect = model.SketchManager.CreateCornerRectangle(request.X1, request.Y1, 0, request.X2, request.Y2, 0);
                if (rect == null) return FailOp("Failed to create corner rectangle");

                return SuccessOp("Corner rectangle created successfully", request.Name);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        public Task<OperationResult> CreateCenterline(CreateCenterlineRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                var line = model.SketchManager.CreateCenterLine(request.X1, request.Y1, 0, request.X2, request.Y2, 0);
                if (line == null) return FailOp("Failed to create centerline");

                return SuccessOp("Centerline created successfully", request.Name);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        public Task<OperationResult> CreatePolygon(CreatePolygonRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                var polygon = model.SketchManager.CreatePolygon(
                    request.CenterX, request.CenterY, 0,
                    request.CenterX + request.Radius, request.CenterY, 0,
                    request.Sides, request.Inscribed);

                if (polygon == null) return FailOp("Failed to create polygon");
                return SuccessOp($"{request.Sides}-sided polygon created successfully", request.Name);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        public Task<OperationResult> CreateArc(CreateArcRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                var arc = model.SketchManager.Create3PointArc(
                    request.Start.X, request.Start.Y, request.Start.Z,
                    request.End.X, request.End.Y, request.End.Z,
                    request.Mid.X, request.Mid.Y, request.Mid.Z);

                if (arc == null) return FailOp("Failed to create arc");
                return SuccessOp("Arc created successfully", request.Name);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        public Task<OperationResult> CreateSpline(CreateSplineRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                if (request.Points == null || request.Points.Count < 2)
                    return FailOp("Spline requires at least 2 points");

                double[] pointArray = new double[request.Points.Count * 3];
                for (int i = 0; i < request.Points.Count; i++)
                {
                    pointArray[i * 3] = request.Points[i].X;
                    pointArray[i * 3 + 1] = request.Points[i].Y;
                    pointArray[i * 3 + 2] = request.Points[i].Z;
                }

                var spline = model.SketchManager.CreateSpline(pointArray);
                if (spline == null) return FailOp("Failed to create spline");

                return SuccessOp($"Spline created with {request.Points.Count} points", request.Name);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        // ========== Sketch Selection ==========

        public Task<OperationResult> SelectSketchSegmentAt(SelectSketchSegmentAtRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return FailOp("No active document");

                if (!request.Append)
                    model.ClearSelection2(true);

                // Use SelectByRay to select sketch segment at coordinate
                bool selected = false;
                double radius = request.Radius > 0 ? request.Radius : 0.001;

                double[][] rayDirs = new double[][] {
                    new double[] { 0, 0, -1 }, new double[] { 0, 0, 1 },
                    new double[] { 0, -1, 0 }, new double[] { 0, 1, 0 },
                    new double[] { -1, 0, 0 }, new double[] { 1, 0, 0 }
                };

                foreach (var dir in rayDirs)
                {
                    // Try selecting sketch segment
                    selected = model.Extension.SelectByRay(
                        request.X, request.Y, request.Z,
                        dir[0], dir[1], dir[2],
                        radius,
                        (int)swSelectType_e.swSelSKETCHSEGS,
                        request.Append,
                        0, 0
                    );
                    if (selected) break;

                    // Also try sketch point
                    selected = model.Extension.SelectByRay(
                        request.X, request.Y, request.Z,
                        dir[0], dir[1], dir[2],
                        radius,
                        (int)swSelectType_e.swSelSKETCHPOINTS,
                        request.Append,
                        0, 0
                    );
                    if (selected) break;
                }

                return Task.FromResult(new OperationResult
                {
                    Success = selected,
                    Message = selected ? $"Sketch entity selected at ({request.X}, {request.Y}, {request.Z})" : "No sketch entity found",
                    EntityName = selected ? "SketchSegment" : ""
                });
            }
            catch (Exception ex)
            {
                return FailOp(ex.Message);
            }
        }

        // ========== Sketch Modifications ==========

        public Task<OperationResult> SketchFillet(SketchFilletRequest request)
            => FailOp("SketchFillet not implemented yet");

        public Task<OperationResult> AddRelation(AddRelationRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                // Map relation type to SolidWorks constraint string
                var constraintString = request.RelationType.ToUpper() switch
                {
                    "COINCIDENT" => "sgCOINCIDENT",
                    "PARALLEL" => "sgPARALLEL",
                    "PERPENDICULAR" => "sgPERPENDICULAR",
                    "TANGENT" => "sgTANGENT",
                    "CONCENTRIC" => "sgCONCENTRIC",
                    "COLINEAR" => "sgCOLINEAR",
                    "HORIZONTAL" => "sgHORIZONTAL2D",
                    "VERTICAL" => "sgVERTICAL2D",
                    "FIXED" => "sgFIXED",
                    "MIDPOINT" => "sgATMIDDLE",
                    "EQUAL" => "sgSAMELENGTH",
                    "CORADIAL" => "sgCORADIAL",
                    _ => null
                };

                if (constraintString == null)
                    return FailOp($"Unknown relation type: {request.RelationType}. Use: COINCIDENT, PARALLEL, PERPENDICULAR, TANGENT, CONCENTRIC, COLINEAR, HORIZONTAL, VERTICAL, FIXED, MIDPOINT, EQUAL");

                // Check if entities are selected
                var selMgr = model.SelectionManager as ISelectionMgr;
                int selCount = selMgr?.GetSelectedObjectCount2(-1) ?? 0;

                if (selCount == 0)
                    return FailOp("No entities selected. Select sketch entities before adding relation.");

                // Apply the constraint to selected entities
                model.SketchAddConstraints(constraintString);

                return SuccessOp($"Relation {request.RelationType} applied to {selCount} selected entities");
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        public Task<OperationResult> AddDimension(AddDimensionRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;

                if (model == null || model.SketchManager.ActiveSketch == null)
                    return FailOp("No active sketch. Call CreateSketchOnPlane first.");

                // Check if entities are selected
                var selMgr = model.SelectionManager as ISelectionMgr;
                int selCount = selMgr?.GetSelectedObjectCount2(-1) ?? 0;

                if (selCount == 0)
                    return FailOp("No entities selected. Select sketch entity before adding dimension.");

                // Position for dimension text (offset from origin)
                double posX = request.PositionX != 0 ? request.PositionX : 0.02;
                double posY = request.PositionY != 0 ? request.PositionY : 0.02;

                // Add the dimension at specified position
                var displayDim = model.AddDimension2(posX, posY, 0) as DisplayDimension;

                if (displayDim == null)
                    return FailOp("Failed to create dimension. Ensure valid entity is selected.");

                // Get the dimension object and set the value
                var dimension = displayDim.GetDimension2(0);
                if (dimension != null && request.Value > 0)
                {
                    // Set value in current configuration (value must be in meters for length, radians for angle)
                    int result = dimension.SetSystemValue3(
                        request.Value,
                        (int)swSetValueInConfiguration_e.swSetValue_InThisConfiguration,
                        null
                    );

                    if (result != (int)swSetValueReturnStatus_e.swSetValue_Successful)
                        return SuccessOp($"Dimension created but value not set (status: {result}). Current value: {dimension.Value}");
                }

                // Rebuild to apply changes
                model.EditRebuild3();

                string dimName = dimension?.FullName ?? "Dimension";
                return SuccessOp($"Dimension '{dimName}' set to {request.Value}m", dimName);
            }
            catch (Exception ex)
            {
                return FailOp(ex.Message);
            }
        }

        // ========== Helper Methods ==========

        private static Task<OperationResult> SuccessOp(string message, string entityName = "")
            => Task.FromResult(new OperationResult { Success = true, Message = message, EntityName = entityName });

        private static Task<OperationResult> FailOp(string message)
            => Task.FromResult(new OperationResult { Success = false, Message = message });
    }
}
