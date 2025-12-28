using Grpc.Core;
using SolidWorksWrapper.Grpc;
using SolidWorks.Interop.sldworks;

namespace SolidWorksWrapper.Services
{
    public class SolidWorksGrpcService : SolidWorksService.SolidWorksServiceBase
    {
        private readonly SolidWorksConnect _connector = new SolidWorksConnect();
        private readonly DocumentService _documentService;
        private readonly SketchService _sketchService;
        private readonly SelectionService _selectionService;
        private readonly DimensionService _dimensionService;
        private readonly PropertyService _propertyService;
        private readonly FeatureService _featureService;

        public SolidWorksGrpcService()
        {
            var swApp = GetSolidWorks();
            _documentService = new DocumentService(swApp);
            _sketchService = new SketchService(swApp);
            _selectionService = new SelectionService(swApp);
            _dimensionService = new DimensionService(swApp);
            _propertyService = new PropertyService(swApp);
            _featureService = new FeatureService(swApp);
        }

        private ISldWorks GetSolidWorks()
        {
            try
            {
                return _connector.Connect();
            }
            catch (Exception ex)
            {
                throw new Exception(
                    $"SolidWorks is not running. Please start SolidWorks manually first. Error: {ex.Message}"
                );
            }
        }

        // ========== Document Operations ==========

        public override Task<CreateNewPartResponse> CreateNewPart(
            CreateNewPartRequest request,
            ServerCallContext context)
        {
            return _documentService.CreateNewPart(request);
        }

        public override Task<SaveDocumentResponse> SaveDocument(
            SaveDocumentRequest request,
            ServerCallContext context)
        {
            return _documentService.SaveDocument(request);
        }

        public override Task<CloseDocumentResponse> CloseDocument(
            CloseDocumentRequest request,
            ServerCallContext context)
        {
            return _documentService.CloseDocument(request);
        }

        public override Task<GetDocumentInfoResponse> GetDocumentInfo(
            GetDocumentInfoRequest request,
            ServerCallContext context)
        {
            return _documentService.GetDocumentInfo(request);
        }

        public override Task<RebuildModelResponse> RebuildModel(
            RebuildModelRequest request,
            ServerCallContext context)
        {
            return _documentService.RebuildModel(request);
        }

        // ========== Sketch Plane Operations ==========

        public override Task<CreateSketchOnPlaneResponse> CreateSketchOnPlane(
            CreateSketchOnPlaneRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreateSketchOnPlane(request);
        }

        public override Task<CloseSketchResponse> CloseSketch(
            CloseSketchRequest request,
            ServerCallContext context)
        {
            return _sketchService.CloseSketch(request);
        }

        public override Task<InsertSketchResponse> InsertSketch(
            InsertSketchRequest request,
            ServerCallContext context)
        {
            return _sketchService.InsertSketch(request);
        }

        public override Task<GetActiveSketchResponse> GetActiveSketch(
            GetActiveSketchRequest request,
            ServerCallContext context)
        {
            return _sketchService.GetActiveSketch(request);
        }

        // ========== Sketch Entity Creation ==========

        public override Task<OperationResult> CreateLine(
            CreateLineRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreateLine(request);
        }

        public override Task<OperationResult> CreateCircle(
            CreateCircleRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreateCircle(request);
        }

        public override Task<OperationResult> CreateRectangle(
            CreateRectangleRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreateRectangle(request);
        }

        public override Task<OperationResult> CreateCornerRectangle(
            CreateCornerRectangleRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreateCornerRectangle(request);
        }

        public override Task<OperationResult> CreateCenterline(
            CreateCenterlineRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreateCenterline(request);
        }

        public override Task<OperationResult> CreatePolygon(
            CreatePolygonRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreatePolygon(request);
        }

        public override Task<OperationResult> CreateArc(
            CreateArcRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreateArc(request);
        }

        public override Task<OperationResult> CreateSpline(
            CreateSplineRequest request,
            ServerCallContext context)
        {
            return _sketchService.CreateSpline(request);
        }

        // ========== Selection Operations ==========

        public override Task<SelectEntitiesResponse> SelectEntities(
            SelectEntitiesRequest request,
            ServerCallContext context)
        {
            return _selectionService.SelectEntities(request);
        }

        public override Task<ClearSelectionResponse> ClearSelection(
            ClearSelectionRequest request,
            ServerCallContext context)
        {
            return _selectionService.ClearSelection(request);
        }

        public override Task<GetSelectedObjectCountResponse> GetSelectedObjectCount(
            GetSelectedObjectCountRequest request,
            ServerCallContext context)
        {
            return _selectionService.GetSelectedObjectCount(request);
        }

        public override Task<GetSelectedObjectsInfoResponse> GetSelectedObjectsInfo(
            GetSelectedObjectsInfoRequest request,
            ServerCallContext context)
        {
            return _selectionService.GetSelectedObjectsInfo(request);
        }

        // ========== Sketch Modifications ==========

        public override Task<OperationResult> SketchFillet(
            SketchFilletRequest request,
            ServerCallContext context)
        {
            return _sketchService.SketchFillet(request);
        }

        public override Task<OperationResult> AddRelation(
            AddRelationRequest request,
            ServerCallContext context)
        {
            return _sketchService.AddRelation(request);
        }

        public override Task<OperationResult> AddDimension(
            AddDimensionRequest request,
            ServerCallContext context)
        {
            return _sketchService.AddDimension(request);
        }

        public override Task<OperationResult> SelectSketchSegmentAt(
            SelectSketchSegmentAtRequest request,
            ServerCallContext context)
        {
            return _sketchService.SelectSketchSegmentAt(request);
        }

        // ========== Dimension Operations ==========

        public override Task<GetDimensionsResponse> GetDimensions(
            GetDimensionsRequest request,
            ServerCallContext context)
        {
            return _dimensionService.GetDimensions(request);
        }

        public override Task<OperationResult> SetDimensionValue(
            SetDimensionValueRequest request,
            ServerCallContext context)
        {
            return _dimensionService.SetDimensionValue(request);
        }

        // ========== Property Operations ==========

        public override Task<GetCustomPropertiesResponse> GetCustomProperties(
            GetCustomPropertiesRequest request,
            ServerCallContext context)
        {
            return _propertyService.GetCustomProperties(request);
        }

        public override Task<OperationResult> SetCustomProperty(
            SetCustomPropertyRequest request,
            ServerCallContext context)
        {
            return _propertyService.SetCustomProperty(request);
        }

        // ========== Feature Operations ==========

        public override Task<FeatureResult> ExtrudeBoss(ExtrudeBossRequest request, ServerCallContext context)
            => _featureService.ExtrudeBoss(request);

        public override Task<FeatureResult> ExtrudeCut(ExtrudeCutRequest request, ServerCallContext context)
            => _featureService.ExtrudeCut(request);

        public override Task<FeatureResult> RevolveBoss(RevolveBossRequest request, ServerCallContext context)
            => _featureService.RevolveBoss(request);

        public override Task<FeatureResult> RevolveCut(RevolveCutRequest request, ServerCallContext context)
            => _featureService.RevolveCut(request);

        public override Task<FeatureResult> CreateFillet(CreateFilletRequest request, ServerCallContext context)
            => _featureService.CreateFillet(request);

        public override Task<FeatureResult> CreateChamfer(CreateChamferRequest request, ServerCallContext context)
            => _featureService.CreateChamfer(request);

        public override Task<FeatureResult> CreateLinearPattern(LinearPatternRequest request, ServerCallContext context)
            => _featureService.CreateLinearPattern(request);

        public override Task<FeatureResult> CreateCircularPattern(CircularPatternRequest request, ServerCallContext context)
            => _featureService.CreateCircularPattern(request);

        public override Task<FeatureResult> CreateSweepBoss(SweepBossRequest request, ServerCallContext context)
            => _featureService.CreateSweepBoss(request);

        public override Task<FeatureResult> CreateSweepCut(SweepCutRequest request, ServerCallContext context)
            => _featureService.CreateSweepCut(request);

        public override Task<FeatureResult> CreateMirror(MirrorRequest request, ServerCallContext context)
            => _featureService.CreateMirror(request);

        public override Task<FeatureResult> CreateShell(ShellRequest request, ServerCallContext context)
            => _featureService.CreateShell(request);

        public override Task<FeatureResult> CreateRib(RibRequest request, ServerCallContext context)
            => _featureService.CreateRib(request);

        public override Task<FeatureResult> CreateDraft(DraftRequest request, ServerCallContext context)
            => _featureService.CreateDraft(request);

        public override Task<FeatureResult> CreateLoftBoss(LoftBossRequest request, ServerCallContext context)
            => _featureService.CreateLoftBoss(request);

        public override Task<FeatureResult> CreateLoftCut(LoftCutRequest request, ServerCallContext context)
            => _featureService.CreateLoftCut(request);

        // ========== Reference Geometry Operations ==========

        public override Task<FeatureResult> CreateReferencePlane(CreateReferencePlaneRequest request, ServerCallContext context)
            => _featureService.CreateReferencePlane(request);

        public override Task<FeatureResult> CreateReferenceAxis(CreateReferenceAxisRequest request, ServerCallContext context)
            => _featureService.CreateReferenceAxis(request);

        public override Task<OperationResult> SelectByName(SelectByNameRequest request, ServerCallContext context)
            => _selectionService.SelectByName(request);

        // ========== Coordinate-based Selection ==========

        public override Task<OperationResult> SelectEdgeAt(SelectEdgeAtRequest request, ServerCallContext context)
            => _selectionService.SelectEdgeAt(request);

        public override Task<OperationResult> SelectFaceAt(SelectFaceAtRequest request, ServerCallContext context)
            => _selectionService.SelectFaceAt(request);

        public override Task<OperationResult> SelectVertexAt(SelectVertexAtRequest request, ServerCallContext context)
            => _selectionService.SelectVertexAt(request);

        // ========== Advanced Selection Operations ==========

        public override Task<OperationResult> AddToSelection(AddToSelectionRequest request, ServerCallContext context)
            => _selectionService.AddToSelection(request);

        public override Task<OperationResult> SetSelectionMark(SetSelectionMarkRequest request, ServerCallContext context)
            => _selectionService.SetSelectionMark(request);

        public override Task<OperationResult> Deselect(DeselectRequest request, ServerCallContext context)
            => _selectionService.Deselect(request);

        public override Task<GetSelectionPointsResponse> GetSelectionPoints(GetSelectionPointsRequest request, ServerCallContext context)
            => _selectionService.GetSelectionPoints(request);
    }
}
