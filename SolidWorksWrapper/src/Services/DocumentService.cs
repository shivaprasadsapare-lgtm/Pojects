using Grpc.Core;
using SolidWorksWrapper.Grpc;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

namespace SolidWorksWrapper.Services
{
    public class DocumentService
    {
        private readonly ISldWorks _swApp;

        public DocumentService(ISldWorks swApp)
        {
            _swApp = swApp;
        }

        public Task<CreateNewPartResponse> CreateNewPart(CreateNewPartRequest request)
        {
            try
            {
                string templatePath = string.IsNullOrEmpty(request.TemplatePath)
                    ? _swApp.GetUserPreferenceStringValue((int)swUserPreferenceStringValue_e.swDefaultTemplatePart)
                    : request.TemplatePath;

                if (string.IsNullOrEmpty(templatePath))
                    return Fail<CreateNewPartResponse>("No default part template found. Please specify a template path.");

                var model = _swApp.NewDocument(templatePath, (int)swDocumentTypes_e.swDocPART, 0, 0) as ModelDoc2;
                if (model == null) return Fail<CreateNewPartResponse>("Failed to create new part document");

                return Success<CreateNewPartResponse>("Part document created successfully");
            }
            catch (Exception ex) { return Fail<CreateNewPartResponse>(ex.Message); }
        }

        public Task<SaveDocumentResponse> SaveDocument(SaveDocumentRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail<SaveDocumentResponse>("No active document");

                int result = model.SaveAs3(request.Path, 0, 0);
                if (result != 0) return Fail<SaveDocumentResponse>($"Save failed with error code: {result}");

                return Success<SaveDocumentResponse>($"Document saved to {request.Path}");
            }
            catch (Exception ex) { return Fail<SaveDocumentResponse>(ex.Message); }
        }

        public Task<CloseDocumentResponse> CloseDocument(CloseDocumentRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail<CloseDocumentResponse>("No active document");

                string docPath = model.GetPathName();
                if (request.Save && !string.IsNullOrEmpty(docPath))
                {
                    int errors = 0, warnings = 0;
                    model.Save3((int)swSaveAsOptions_e.swSaveAsOptions_Silent, ref errors, ref warnings);
                }

                _swApp.CloseDoc(docPath);
                return Success<CloseDocumentResponse>("Document closed successfully");
            }
            catch (Exception ex) { return Fail<CloseDocumentResponse>(ex.Message); }
        }

        public Task<GetDocumentInfoResponse> GetDocumentInfo(GetDocumentInfoRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new GetDocumentInfoResponse { Type = "None" });

                string path = model.GetPathName();
                return Task.FromResult(new GetDocumentInfoResponse
                {
                    Title = model.GetTitle(),
                    Path = path,
                    Type = GetDocType(model.GetType()),
                    Saved = !string.IsNullOrEmpty(path),
                    Modified = model.GetSaveFlag()
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new GetDocumentInfoResponse { Type = $"Error: {ex.Message}" });
            }
        }

        public Task<RebuildModelResponse> RebuildModel(RebuildModelRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new RebuildModelResponse { Success = false, Errors = { "No active document" } });

                bool result = model.ForceRebuild3(false);
                var response = new RebuildModelResponse { Success = result };
                if (!result) response.Errors.Add("Rebuild failed");

                return Task.FromResult(response);
            }
            catch (Exception ex)
            {
                return Task.FromResult(new RebuildModelResponse { Success = false, Errors = { ex.Message } });
            }
        }

        // ========== Helper Methods ==========

        private static string GetDocType(int docType) => docType switch
        {
            (int)swDocumentTypes_e.swDocPART => "Part",
            (int)swDocumentTypes_e.swDocASSEMBLY => "Assembly",
            (int)swDocumentTypes_e.swDocDRAWING => "Drawing",
            _ => "Unknown"
        };

        private static Task<T> Success<T>(string message) where T : new()
        {
            var response = new T();
            SetProperty(response, "Success", true);
            SetProperty(response, "Message", message);
            return Task.FromResult(response);
        }

        private static Task<T> Fail<T>(string message) where T : new()
        {
            var response = new T();
            SetProperty(response, "Success", false);
            SetProperty(response, "Message", message);
            return Task.FromResult(response);
        }

        private static void SetProperty<T>(T obj, string name, object value)
        {
            var prop = typeof(T).GetProperty(name);
            prop?.SetValue(obj, value);
        }
    }
}
