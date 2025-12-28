using Grpc.Core;
using SolidWorksWrapper.Grpc;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

namespace SolidWorksWrapper.Services
{
    public class DimensionService
    {
        private readonly ISldWorks _swApp;

        public DimensionService(ISldWorks swApp)
        {
            _swApp = swApp;
        }

        public Task<GetDimensionsResponse> GetDimensions(GetDimensionsRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return FailDims("No active document");

                var response = new GetDimensionsResponse { Success = true };
                var featureTree = (object[])model.FeatureManager.GetFeatures(true);

                foreach (var featObj in featureTree)
                {
                    if (featObj is not Feature feature) continue;
                    if (!string.IsNullOrEmpty(request.FeatureName) && feature.Name != request.FeatureName) continue;

                    var dispDim = feature.GetFirstDisplayDimension() as DisplayDimension;
                    while (dispDim != null)
                    {
                        if (dispDim.GetDimension() is Dimension dim)
                        {
                            response.Dimensions.Add(new DimensionInfo
                            {
                                Name = dim.FullName,
                                Value = dim.Value,
                                FeatureName = feature.Name,
                                Type = GetDimType(dispDim)
                            });
                        }
                        dispDim = feature.GetNextDisplayDimension(dispDim) as DisplayDimension;
                    }
                }

                response.Message = $"Found {response.Dimensions.Count} dimensions";
                return Task.FromResult(response);
            }
            catch (Exception ex) { return FailDims(ex.Message); }
        }

        public Task<OperationResult> SetDimensionValue(SetDimensionValueRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return FailOp("No active document");

                var dim = model.Parameter(request.DimensionName) as Dimension ?? FindDimensionByName(model, request.DimensionName);
                if (dim == null) return FailOp($"Dimension '{request.DimensionName}' not found");

                int result = dim.SetSystemValue3(request.Value / 1000.0,
                    (int)swSetValueInConfiguration_e.swSetValue_InThisConfiguration, null);

                if (result != (int)swSetValueReturnStatus_e.swSetValue_Successful)
                    return FailOp($"Failed to set dimension. Error code: {result}");

                model.EditRebuild3();
                return SuccessOp($"Dimension '{request.DimensionName}' set to {request.Value}", dim.FullName);
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        // ========== Helper Methods ==========

        private Dimension FindDimensionByName(ModelDoc2 model, string name)
        {
            var featureTree = (object[])model.FeatureManager.GetFeatures(true);
            foreach (var featObj in featureTree)
            {
                if (featObj is not Feature feature) continue;
                var dispDim = feature.GetFirstDisplayDimension() as DisplayDimension;
                while (dispDim != null)
                {
                    if (dispDim.GetDimension() is Dimension dim &&
                        (dim.FullName == name || dim.FullName.Contains(name) || dim.Name == name))
                        return dim;
                    dispDim = feature.GetNextDisplayDimension(dispDim) as DisplayDimension;
                }
            }
            return null;
        }

        private static string GetDimType(DisplayDimension dispDim)
        {
            try
            {
                return dispDim.Type2 switch
                {
                    (int)swDimensionType_e.swLinearDimension => "LINEAR",
                    (int)swDimensionType_e.swAngularDimension => "ANGULAR",
                    (int)swDimensionType_e.swRadialDimension => "RADIUS",
                    (int)swDimensionType_e.swDiameterDimension => "DIAMETER",
                    var t => $"UNKNOWN_{t}"
                };
            }
            catch { return "UNKNOWN"; }
        }

        private static Task<OperationResult> SuccessOp(string message, string entityName = "")
            => Task.FromResult(new OperationResult { Success = true, Message = message, EntityName = entityName });

        private static Task<OperationResult> FailOp(string message)
            => Task.FromResult(new OperationResult { Success = false, Message = message });

        private static Task<GetDimensionsResponse> FailDims(string message)
            => Task.FromResult(new GetDimensionsResponse { Success = false, Message = message });
    }
}
