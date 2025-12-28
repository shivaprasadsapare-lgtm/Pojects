using Grpc.Core;
using SolidWorksWrapper.Grpc;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

namespace SolidWorksWrapper.Services
{
    public class SelectionService
    {
        private readonly ISldWorks _swApp;

        public SelectionService(ISldWorks swApp)
        {
            _swApp = swApp;
        }

        public Task<SelectEntitiesResponse> SelectEntities(SelectEntitiesRequest request)
            => Task.FromResult(new SelectEntitiesResponse { Success = false, Message = "SelectEntities not fully implemented yet" });

        public Task<ClearSelectionResponse> ClearSelection(ClearSelectionRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Task.FromResult(new ClearSelectionResponse { Success = false });

                model.ClearSelection2(true);
                return Task.FromResult(new ClearSelectionResponse { Success = true });
            }
            catch { return Task.FromResult(new ClearSelectionResponse { Success = false }); }
        }

        public Task<GetSelectedObjectCountResponse> GetSelectedObjectCount(GetSelectedObjectCountRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                var selMgr = model?.SelectionManager as ISelectionMgr;
                int count = selMgr?.GetSelectedObjectCount2(request.Mark) ?? 0;
                return Task.FromResult(new GetSelectedObjectCountResponse { Count = count });
            }
            catch { return Task.FromResult(new GetSelectedObjectCountResponse { Count = 0 }); }
        }

        public Task<GetSelectedObjectsInfoResponse> GetSelectedObjectsInfo(GetSelectedObjectsInfoRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return FailInfo("No active document");

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null) return FailInfo("Selection manager not available");

                int count = selMgr.GetSelectedObjectCount2(request.Mark);
                var response = new GetSelectedObjectsInfoResponse
                {
                    Success = true,
                    Count = count,
                    Message = $"Found {count} selected objects"
                };

                for (int i = 1; i <= count; i++)
                {
                    var objInfo = BuildObjectInfo(selMgr, i, request.Mark);
                    response.Objects.Add(objInfo);
                }

                return Task.FromResult(response);
            }
            catch (Exception ex) { return FailInfo(ex.Message); }
        }

        public Task<OperationResult> SelectEdgeAt(SelectEdgeAtRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "No active document" });

                double radius = request.Radius > 0 ? request.Radius : 0.001; // Default 1mm

                // Clear selection if not appending
                if (!request.Append)
                    model.ClearSelection2(true);

                // Use SelectByRay to select edge at coordinate
                // Ray direction pointing into the model (try multiple directions)
                bool selected = false;
                double[][] rayDirs = new double[][] {
                    new double[] { 0, 0, -1 },  // -Z
                    new double[] { 0, 0, 1 },   // +Z
                    new double[] { 0, -1, 0 },  // -Y
                    new double[] { 0, 1, 0 },   // +Y
                    new double[] { -1, 0, 0 },  // -X
                    new double[] { 1, 0, 0 }    // +X
                };

                foreach (var dir in rayDirs)
                {
                    selected = model.Extension.SelectByRay(
                        request.X, request.Y, request.Z,  // Start point
                        dir[0], dir[1], dir[2],           // Ray direction
                        radius,                            // Hit radius
                        (int)swSelectType_e.swSelEDGES,   // Select edges
                        request.Append,                    // Append
                        request.Mark,                      // Mark
                        0                                  // Options
                    );
                    if (selected) break;
                }

                return Task.FromResult(new OperationResult
                {
                    Success = selected,
                    Message = selected ? $"Edge selected at ({request.X}, {request.Y}, {request.Z})" : "No edge found at specified location",
                    EntityName = selected ? "Edge" : ""
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new OperationResult { Success = false, Message = ex.Message });
            }
        }

        public Task<OperationResult> SelectFaceAt(SelectFaceAtRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "No active document" });

                double radius = request.Radius > 0 ? request.Radius : 0.001; // Default 1mm

                // Clear selection if not appending
                if (!request.Append)
                    model.ClearSelection2(true);

                // Use SelectByRay to select face at coordinate
                bool selected = false;
                double[][] rayDirs = new double[][] {
                    new double[] { 0, 0, -1 },  // -Z
                    new double[] { 0, 0, 1 },   // +Z
                    new double[] { 0, -1, 0 },  // -Y
                    new double[] { 0, 1, 0 },   // +Y
                    new double[] { -1, 0, 0 },  // -X
                    new double[] { 1, 0, 0 }    // +X
                };

                foreach (var dir in rayDirs)
                {
                    selected = model.Extension.SelectByRay(
                        request.X, request.Y, request.Z,  // Start point
                        dir[0], dir[1], dir[2],           // Ray direction
                        radius,                            // Hit radius
                        (int)swSelectType_e.swSelFACES,   // Select faces
                        request.Append,                    // Append
                        request.Mark,                      // Mark
                        0                                  // Options
                    );
                    if (selected) break;
                }

                return Task.FromResult(new OperationResult
                {
                    Success = selected,
                    Message = selected ? $"Face selected at ({request.X}, {request.Y}, {request.Z})" : "No face found at specified location",
                    EntityName = selected ? "Face" : ""
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new OperationResult { Success = false, Message = ex.Message });
            }
        }

        public Task<OperationResult> SelectVertexAt(SelectVertexAtRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "No active document" });

                double radius = request.Radius > 0 ? request.Radius : 0.001;

                if (!request.Append)
                    model.ClearSelection2(true);

                bool selected = false;
                double[][] rayDirs = new double[][] {
                    new double[] { 0, 0, -1 }, new double[] { 0, 0, 1 },
                    new double[] { 0, -1, 0 }, new double[] { 0, 1, 0 },
                    new double[] { -1, 0, 0 }, new double[] { 1, 0, 0 }
                };

                foreach (var dir in rayDirs)
                {
                    selected = model.Extension.SelectByRay(
                        request.X, request.Y, request.Z,
                        dir[0], dir[1], dir[2],
                        radius,
                        (int)swSelectType_e.swSelVERTICES,
                        request.Append,
                        request.Mark,
                        0
                    );
                    if (selected) break;
                }

                return Task.FromResult(new OperationResult
                {
                    Success = selected,
                    Message = selected ? $"Vertex selected at ({request.X}, {request.Y}, {request.Z})" : "No vertex found at specified location",
                    EntityName = selected ? "Vertex" : ""
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new OperationResult { Success = false, Message = ex.Message });
            }
        }

        public Task<OperationResult> AddToSelection(AddToSelectionRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "No active document" });

                bool selected = model.Extension.SelectByID2(
                    request.Name,
                    request.Type.ToUpper(),
                    0, 0, 0,
                    true,  // Append
                    request.Mark,
                    null,
                    0
                );

                return Task.FromResult(new OperationResult
                {
                    Success = selected,
                    Message = selected ? $"Added '{request.Name}' to selection with Mark {request.Mark}" : $"Failed to select '{request.Name}'",
                    EntityName = selected ? request.Name : ""
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new OperationResult { Success = false, Message = ex.Message });
            }
        }

        public Task<OperationResult> SetSelectionMark(SetSelectionMarkRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "No active document" });

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "Selection manager not available" });

                int count = selMgr.GetSelectedObjectCount2(request.CurrentMark);
                if (request.Index < 0 || request.Index >= count)
                    return Task.FromResult(new OperationResult { Success = false, Message = $"Invalid index {request.Index}. Selection count: {count}" });

                // SolidWorks uses 1-based index
                bool result = selMgr.SetSelectedObjectMark(request.Index + 1, request.NewMark, request.CurrentMark);

                return Task.FromResult(new OperationResult
                {
                    Success = result,
                    Message = result ? $"Set selection {request.Index} mark to {request.NewMark}" : "Failed to set selection mark",
                    EntityName = ""
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new OperationResult { Success = false, Message = ex.Message });
            }
        }

        public Task<OperationResult> Deselect(DeselectRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "No active document" });

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "Selection manager not available" });

                if (request.Index < 0)
                {
                    // Clear all selections
                    model.ClearSelection2(true);
                    return Task.FromResult(new OperationResult { Success = true, Message = "Cleared all selections" });
                }

                // Deselect specific item (1-based index)
                int result = selMgr.DeSelect2(request.Index + 1, request.Mark);
                bool success = result >= 0;  // DeSelect2 returns count deselected or -1 on error

                return Task.FromResult(new OperationResult
                {
                    Success = success,
                    Message = success ? $"Deselected item at index {request.Index}" : "Failed to deselect",
                    EntityName = ""
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new OperationResult { Success = false, Message = ex.Message });
            }
        }

        public Task<GetSelectionPointsResponse> GetSelectionPoints(GetSelectionPointsRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new GetSelectionPointsResponse { Success = false, Message = "No active document" });

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null)
                    return Task.FromResult(new GetSelectionPointsResponse { Success = false, Message = "Selection manager not available" });

                int count = selMgr.GetSelectedObjectCount2(request.Mark);
                var response = new GetSelectionPointsResponse
                {
                    Success = true,
                    Message = $"Found {count} selections",
                    Count = count
                };

                for (int i = 1; i <= count; i++)
                {
                    try
                    {
                        var point = (double[])selMgr.GetSelectionPoint2(i, request.Mark);
                        if (point?.Length >= 3)
                        {
                            response.Points.Add(new Point3D { X = point[0], Y = point[1], Z = point[2] });
                        }
                    }
                    catch { }
                }

                return Task.FromResult(response);
            }
            catch (Exception ex)
            {
                return Task.FromResult(new GetSelectionPointsResponse { Success = false, Message = ex.Message });
            }
        }

        public Task<OperationResult> SelectByName(SelectByNameRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "No active document" });

                if (!request.Append)
                    model.ClearSelection2(true);

                bool selected = model.Extension.SelectByID2(
                    request.Name,
                    request.Type.ToUpper(),
                    0, 0, 0,
                    request.Append,
                    request.Mark,
                    null,
                    0
                );

                return Task.FromResult(new OperationResult
                {
                    Success = selected,
                    Message = selected ? $"Selected '{request.Name}'" : $"Failed to select '{request.Name}'",
                    EntityName = selected ? request.Name : ""
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new OperationResult { Success = false, Message = ex.Message });
            }
        }

        // ========== Private Methods ==========

        private SelectedObjectInfo BuildObjectInfo(ISelectionMgr selMgr, int i, int mark)
        {
            var info = new SelectedObjectInfo { Index = i };

            int typeCode = selMgr.GetSelectedObjectType3(i, mark);
            info.TypeCode = typeCode;
            info.Type = GetTypeName(typeCode);
            info.Mark = selMgr.GetSelectedObjectMark(i);

            try
            {
                var point = (double[])selMgr.GetSelectionPoint2(i, mark);
                if (point?.Length >= 3)
                    info.SelectionPoint = new Point3D { X = point[0], Y = point[1], Z = point[2] };
            }
            catch { }

            try
            {
                if (selMgr.GetSelectedObjectsComponent4(i, mark) is Component2 comp)
                    info.ComponentName = comp.Name2;
            }
            catch { }

            try
            {
                var obj = selMgr.GetSelectedObject6(i, mark);
                if (obj is Feature feature) info.Name = feature.Name;
                else if (obj is SketchSegment segment) PopulateSegmentInfo(info, segment, i);
                else if (obj is Face2 face && face.GetFeature() is Feature f) info.Name = f.Name;
                else if (obj is Edge) info.Name = $"Edge_{i}";
                else if (obj is Vertex) info.Name = $"Vertex_{i}";
            }
            catch { }

            return info;
        }

        private void PopulateSegmentInfo(SelectedObjectInfo info, SketchSegment segment, int i)
        {
            info.Name = $"SketchSegment_{i}";
            info.IsConstruction = segment.ConstructionGeometry;
            info.Length = segment.GetLength();

            int segType = segment.GetType();
            info.SegmentType = GetSegmentTypeName(segType);

            var curve = segment.GetCurve() as Curve;
            if (curve == null) return;

            if (segType == 1 || (curve.IsCircle() && segType != 0)) // Arc or Circle
            {
                info.SegmentType = segType == 1 ? "ARC" : "CIRCLE";
                var circleParams = (double[])curve.CircleParams;
                if (circleParams?.Length >= 7)
                {
                    info.CenterPoint = new Point3D { X = circleParams[0], Y = circleParams[1], Z = circleParams[2] };
                    info.Radius = circleParams[6];
                }
            }

            if (segType == 0 || segType == 1) // Line or Arc - get endpoints
            {
                if (segType == 0) info.SegmentType = "LINE";
                curve.GetEndParams(out double startParam, out double endParam, out _, out _);

                var startPt = (double[])curve.Evaluate2(startParam, 0);
                var endPt = (double[])curve.Evaluate2(endParam, 0);

                if (startPt?.Length >= 3)
                    info.StartPoint = new Point3D { X = startPt[0], Y = startPt[1], Z = startPt[2] };
                if (endPt?.Length >= 3)
                    info.EndPoint = new Point3D { X = endPt[0], Y = endPt[1], Z = endPt[2] };
            }
        }

        private static string GetTypeName(int typeCode) => typeCode switch
        {
            0 => "NOTHING", 1 => "EDGE", 2 => "FACE", 3 => "VERTEX",
            4 => "SKETCH_SEGMENT", 5 => "SKETCH_POINT", 6 => "DATUM_PLANE",
            7 => "DATUM_AXIS", 8 => "DATUM_POINT", 9 => "BODY",
            10 => "COMPONENT", 11 => "SKETCH", 12 => "DIMENSION",
            13 => "NOTE", 14 => "ANNOTATION", 15 => "DRAWING_VIEW",
            16 => "SECTION_LINE", 17 => "DETAIL_CIRCLE", 18 => "MATE",
            19 => "FEATURE", 20 => "REFERENCE_CURVE",
            _ => $"UNKNOWN_{typeCode}"
        };

        private static string GetSegmentTypeName(int segType) => segType switch
        {
            0 => "LINE", 1 => "ARC", 2 => "ELLIPSE",
            3 => "SPLINE", 4 => "TEXT", 5 => "PARABOLA",
            _ => $"UNKNOWN_{segType}"
        };

        private static Task<GetSelectedObjectsInfoResponse> FailInfo(string message)
            => Task.FromResult(new GetSelectedObjectsInfoResponse { Success = false, Count = 0, Message = message });
    }
}
