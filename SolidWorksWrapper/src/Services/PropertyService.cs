using Grpc.Core;
using SolidWorksWrapper.Grpc;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

namespace SolidWorksWrapper.Services
{
    public class PropertyService
    {
        private readonly ISldWorks _swApp;

        public PropertyService(ISldWorks swApp)
        {
            _swApp = swApp;
        }

        public Task<GetCustomPropertiesResponse> GetCustomProperties(GetCustomPropertiesRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return FailProps("No active document");

                var propMgr = model.Extension.get_CustomPropertyManager(request.Configuration ?? "");
                if (propMgr == null) return FailProps("Failed to get property manager");

                var response = new GetCustomPropertiesResponse { Success = true };
                var names = (string[])propMgr.GetNames();

                if (names != null)
                {
                    foreach (var name in names)
                    {
                        propMgr.Get5(name, false, out string valOut, out string resolvedValOut, out _);
                        response.Properties.Add(new CustomPropertyInfo
                        {
                            Name = name,
                            Value = valOut ?? "",
                            ResolvedValue = resolvedValOut ?? "",
                            Type = "TEXT"
                        });
                    }
                }

                response.Message = $"Found {response.Properties.Count} properties";
                return Task.FromResult(response);
            }
            catch (Exception ex) { return FailProps(ex.Message); }
        }

        public Task<OperationResult> SetCustomProperty(SetCustomPropertyRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return FailOp("No active document");

                var propMgr = model.Extension.get_CustomPropertyManager(request.Configuration ?? "");
                if (propMgr == null) return FailOp("Failed to get property manager");

                int result = propMgr.Set2(request.Name, request.Value);
                if (result != (int)swCustomInfoSetResult_e.swCustomInfoSetResult_OK)
                {
                    result = propMgr.Add3(request.Name, (int)swCustomInfoType_e.swCustomInfoText,
                        request.Value, (int)swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd);
                }

                bool success = result == (int)swCustomInfoSetResult_e.swCustomInfoSetResult_OK ||
                               result == (int)swCustomInfoAddResult_e.swCustomInfoAddResult_AddedOrChanged;

                return success
                    ? SuccessOp($"Property '{request.Name}' set to '{request.Value}'", request.Name)
                    : FailOp($"Failed to set property. Error code: {result}");
            }
            catch (Exception ex) { return FailOp(ex.Message); }
        }

        // ========== Helper Methods ==========

        private static Task<OperationResult> SuccessOp(string message, string entityName = "")
            => Task.FromResult(new OperationResult { Success = true, Message = message, EntityName = entityName });

        private static Task<OperationResult> FailOp(string message)
            => Task.FromResult(new OperationResult { Success = false, Message = message });

        private static Task<GetCustomPropertiesResponse> FailProps(string message)
            => Task.FromResult(new GetCustomPropertiesResponse { Success = false, Message = message });
    }
}
