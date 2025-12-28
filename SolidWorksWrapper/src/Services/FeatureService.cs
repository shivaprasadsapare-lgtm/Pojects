using Grpc.Core;
using SolidWorksWrapper.Grpc;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;
using System;
using System.Threading.Tasks;

namespace SolidWorksWrapper.Services
{
    public class FeatureService
    {
        private readonly ISldWorks _swApp;

        public FeatureService(ISldWorks swApp)
        {
            _swApp = swApp;
        }

        // ========== Extrude Operations ==========

        public Task<FeatureResult> ExtrudeBoss(ExtrudeBossRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double depth = request.Depth;
                if (depth <= 0) return Fail($"Depth must be > 0, got {depth}");

                double draftAngle = request.DraftAngle;
                if (draftAngle < -89 || draftAngle > 89) return Fail($"Draft angle must be -89 to 89, got {draftAngle}");

                // Close sketch if active AND select it for extrusion
                var activeSketch = model.SketchManager.ActiveSketch;
                if (activeSketch != null)
                {
                    var sketchFeature = activeSketch as Feature;
                    string sketchName = sketchFeature?.Name ?? "";

                    // Close the sketch
                    model.SketchManager.InsertSketch(true);

                    // CRITICAL: Rebuild model to register sketch in Feature Tree
                    model.EditRebuild3();

                    // Select the closed sketch so FeatureExtrusion3 can use it
                    if (!string.IsNullOrEmpty(sketchName))
                    {
                        model.ClearSelection2(true);
                        model.Extension.SelectByID2(sketchName, "SKETCH", 0, 0, 0, false, 0, null, 0);
                    }
                }

                double draftRad = Math.Abs(draftAngle) * Math.PI / 180.0;
                bool hasDraft = draftAngle != 0;
                bool bothDir = request.BothDirections;
                bool merge = request.Merge || !request.HasMerge(); // Default true

                var feature = model.FeatureManager.FeatureExtrusion3(
                    !bothDir,           // Sd: single direction
                    false,              // Flip
                    request.Reverse,    // Dir
                    0, 0,               // T1, T2: blind end condition
                    depth,              // D1
                    bothDir ? depth : 0,// D2
                    hasDraft,           // Dchk1
                    hasDraft && bothDir,// Dchk2
                    false, false,       // Ddir1, Ddir2
                    draftRad, draftRad, // Dang1, Dang2
                    false, false,       // OffsetReverse1, OffsetReverse2
                    false, false,       // TranslateSurface1, TranslateSurface2
                    merge,              // Merge
                    false, true,        // UseFeatScope, UseAutoSelect
                    0, 0.0, false       // T0, StartOffset, FlipStartOffset
                );

                if (feature == null) return Fail("FeatureExtrusion3 failed - check sketch is closed and valid");

                string name = (feature as Feature)?.Name ?? "Extrusion";
                return Success($"Boss extrusion created: depth={depth}m", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        public Task<FeatureResult> ExtrudeCut(ExtrudeCutRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                bool throughAll = request.ThroughAll;
                double depth = request.Depth;

                // Only validate depth if not using through_all
                if (!throughAll && depth <= 0) return Fail($"Depth must be > 0, got {depth}");

                double draftAngle = request.DraftAngle;
                if (draftAngle < -89 || draftAngle > 89) return Fail($"Draft angle must be -89 to 89, got {draftAngle}");

                string sketchNameToUse = "";

                // Close sketch if active AND select it for cut
                var activeSketch = model.SketchManager.ActiveSketch;
                if (activeSketch != null)
                {
                    var sketchFeature = activeSketch as Feature;
                    sketchNameToUse = sketchFeature?.Name ?? "";

                    // Close the sketch
                    model.SketchManager.InsertSketch(true);

                    // CRITICAL: Rebuild model to register sketch in Feature Tree
                    model.EditRebuild3();
                }

                // Try to use SketchName from request if provided (check via reflection for backwards compat)
                try
                {
                    var sketchNameProp = request.GetType().GetProperty("SketchName");
                    if (sketchNameProp != null)
                    {
                        var val = sketchNameProp.GetValue(request) as string;
                        if (!string.IsNullOrEmpty(val)) sketchNameToUse = val;
                    }
                }
                catch { }

                // Select the sketch for cut
                if (!string.IsNullOrEmpty(sketchNameToUse))
                {
                    model.ClearSelection2(true);
                    bool selected = model.Extension.SelectByID2(sketchNameToUse, "SKETCH", 0, 0, 0, false, 0, null, 0);
                    if (!selected)
                        return Fail($"Failed to select sketch '{sketchNameToUse}' - verify name matches Feature Tree exactly");
                }

                double draftRad = Math.Abs(draftAngle) * Math.PI / 180.0;
                bool hasDraft = draftAngle != 0;
                bool bothDir = request.BothDirections;

                // End condition types: 0=Blind, 1=ThroughAll, 2=ThroughAllBoth
                int endCondition1 = throughAll ? 1 : 0;
                int endCondition2 = (throughAll && bothDir) ? 1 : 0;

                var feature = model.FeatureManager.FeatureCut4(
                    !bothDir,           // Sd (single direction)
                    false,              // Flip
                    request.Reverse,    // Dir
                    endCondition1,      // T1: 0=Blind, 1=ThroughAll
                    endCondition2,      // T2: end condition for direction 2
                    throughAll ? 0 : depth,              // D1 (ignored if ThroughAll)
                    bothDir ? (throughAll ? 0 : depth) : 0, // D2
                    hasDraft,           // Dchk1
                    hasDraft && bothDir,// Dchk2
                    false, false,       // Ddir1, Ddir2
                    draftRad, draftRad, // Dang1, Dang2
                    false, false,       // OffsetReverse1, OffsetReverse2
                    false, false,       // TranslateSurface1, TranslateSurface2
                    false,              // NormalCut
                    false, true,        // UseFeatScope, UseAutoSelect
                    false, false, false,// Assembly options
                    0, 0.0, false,      // T0, StartOffset, FlipStartOffset
                    false               // OptimizeGeometry
                );

                if (feature == null) return Fail("FeatureCut4 failed - check sketch and existing body");

                string name = (feature as Feature)?.Name ?? "Cut-Extrude";
                string msg = throughAll ? "Cut extrusion created: Through All" : $"Cut extrusion created: depth={depth}m";
                return Success(msg, name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Revolve Operations ==========

        public Task<FeatureResult> RevolveBoss(RevolveBossRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double angle = request.Angle > 0 ? request.Angle : 360.0; // Default 360
                if (angle <= 0 || angle > 360) return Fail($"Angle must be 0-360, got {angle}");

                double angleRad = angle * Math.PI / 180.0;
                bool bothDir = request.BothDirections;
                bool merge = request.Merge || !request.HasMerge();

                var feature = model.FeatureManager.FeatureRevolve2(
                    !bothDir,           // SingleDir
                    true,               // IsSolid
                    false,              // IsThin
                    false,              // IsCut (boss)
                    request.Reverse,    // ReverseDir
                    false,              // BothDirectionUpToSameEntity
                    0, 0,               // Dir1Type, Dir2Type (blind)
                    angleRad,           // Dir1Angle
                    bothDir ? angleRad : 0, // Dir2Angle
                    false, false,       // OffsetReverse1, OffsetReverse2
                    0.0, 0.0,           // OffsetDistance1, OffsetDistance2
                    0, 0.0, 0.0,        // ThinType, ThinThickness1, ThinThickness2
                    merge,              // Merge
                    false, true         // UseFeatScope, UseAutoSelect
                );

                if (feature == null) return Fail("FeatureRevolve2 failed - ensure axis is selected with Mark=4");

                string name = (feature as Feature)?.Name ?? "Revolve";
                return Success($"Boss revolve created: angle={angle}°", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        public Task<FeatureResult> RevolveCut(RevolveCutRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double angle = request.Angle > 0 ? request.Angle : 360.0;
                if (angle <= 0 || angle > 360) return Fail($"Angle must be 0-360, got {angle}");

                double angleRad = angle * Math.PI / 180.0;
                bool bothDir = request.BothDirections;

                var feature = model.FeatureManager.FeatureRevolve2(
                    !bothDir, true, false,
                    true,               // IsCut (cut)
                    request.Reverse, false,
                    0, 0, angleRad, bothDir ? angleRad : 0,
                    false, false, 0.0, 0.0,
                    0, 0.0, 0.0, true, false, true
                );

                if (feature == null) return Fail("FeatureRevolve2 cut failed - ensure axis is selected with Mark=4");

                string name = (feature as Feature)?.Name ?? "Cut-Revolve";
                return Success($"Cut revolve created: angle={angle}°", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Fillet/Chamfer Operations ==========

        public Task<FeatureResult> CreateFillet(CreateFilletRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double radius = request.Radius;
                if (radius <= 0) return Fail($"Radius must be > 0, got {radius}");

                // Auto-select edges if edge_points provided
                if (request.EdgePoints != null && request.EdgePoints.Count > 0)
                {
                    model.ClearSelection2(true);
                    foreach (var pt in request.EdgePoints)
                    {
                        bool selected = SelectEdgeAtPoint(model, pt.X, pt.Y, pt.Z, 0, true);
                        if (!selected)
                            return Fail($"Failed to select edge at ({pt.X}, {pt.Y}, {pt.Z})");
                    }
                }

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) == 0)
                    return Fail("No edges selected - provide edge_points or pre-select edges");

                var emptyArray = new object[0];
                var feature = model.FeatureManager.FeatureFillet3(
                    195, radius, radius, 0, 0, 0, 0,
                    emptyArray, emptyArray, emptyArray, emptyArray,
                    emptyArray, emptyArray, emptyArray
                );

                if (feature == null) return Fail("FeatureFillet3 failed");

                string name = (feature as Feature)?.Name ?? "Fillet";
                return Success($"Fillet created: radius={radius}m", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        public Task<FeatureResult> CreateChamfer(CreateChamferRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double width = request.Width;
                if (width <= 0) return Fail($"Width must be > 0, got {width}");

                double angle = request.Angle > 0 ? request.Angle : 45.0; // Default 45
                if (angle <= 0 || angle >= 90) return Fail($"Angle must be 0-90, got {angle}");

                // Auto-select edges if edge_points provided
                if (request.EdgePoints != null && request.EdgePoints.Count > 0)
                {
                    model.ClearSelection2(true);
                    foreach (var pt in request.EdgePoints)
                    {
                        bool selected = SelectEdgeAtPoint(model, pt.X, pt.Y, pt.Z, 0, true);
                        if (!selected)
                            return Fail($"Failed to select edge at ({pt.X}, {pt.Y}, {pt.Z})");
                    }
                }

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) == 0)
                    return Fail("No edges selected - provide edge_points or pre-select edges");

                double angleRad = angle * Math.PI / 180.0;
                model.FeatureChamfer(width, angleRad, request.Flip);

                return Success($"Chamfer created: width={width}m, angle={angle}°", "Chamfer");
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // Helper method for selecting edge at coordinate
        private bool SelectEdgeAtPoint(ModelDoc2 model, double x, double y, double z, int mark, bool append)
        {
            double[][] rayDirs = new double[][] {
                new double[] { 0, 0, -1 }, new double[] { 0, 0, 1 },
                new double[] { 0, -1, 0 }, new double[] { 0, 1, 0 },
                new double[] { -1, 0, 0 }, new double[] { 1, 0, 0 }
            };

            foreach (var dir in rayDirs)
            {
                bool selected = model.Extension.SelectByRay(
                    x, y, z, dir[0], dir[1], dir[2], 0.001,
                    (int)swSelectType_e.swSelEDGES, append, mark, 0);
                if (selected) return true;
            }
            return false;
        }

        // Helper method for selecting face at coordinate
        private bool SelectFaceAtPoint(ModelDoc2 model, double x, double y, double z, int mark, bool append)
        {
            double[][] rayDirs = new double[][] {
                new double[] { 0, 0, -1 }, new double[] { 0, 0, 1 },
                new double[] { 0, -1, 0 }, new double[] { 0, 1, 0 },
                new double[] { -1, 0, 0 }, new double[] { 1, 0, 0 }
            };

            foreach (var dir in rayDirs)
            {
                bool selected = model.Extension.SelectByRay(
                    x, y, z, dir[0], dir[1], dir[2], 0.001,
                    (int)swSelectType_e.swSelFACES, append, mark, 0);
                if (selected) return true;
            }
            return false;
        }

        // ========== Pattern Operations ==========

        public Task<FeatureResult> CreateLinearPattern(LinearPatternRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                if (request.D1Spacing <= 0) return Fail($"D1 spacing must be > 0");
                if (request.D1Instances < 2) return Fail($"D1 instances must be >= 2");
                if (request.D2Instances > 1 && request.D2Spacing <= 0)
                    return Fail($"D2 spacing must be > 0 when d2_instances > 1");

                // Auto-select feature and direction axis if provided
                if (!string.IsNullOrEmpty(request.FeatureName) && !string.IsNullOrEmpty(request.Direction1Axis))
                {
                    model.ClearSelection2(true);

                    // Select feature with Mark 4
                    bool featureSelected = model.Extension.SelectByID2(
                        request.FeatureName, "BODYFEATURE", 0, 0, 0, false, 4, null, 0);

                    if (!featureSelected)
                        return Fail($"Failed to select feature: {request.FeatureName}");

                    // Select direction 1 axis with Mark 1 (append)
                    bool axis1Selected = model.Extension.SelectByID2(
                        request.Direction1Axis, "AXIS", 0, 0, 0, true, 1, null, 0);

                    if (!axis1Selected)
                    {
                        // Try as edge
                        axis1Selected = model.Extension.SelectByID2(
                            request.Direction1Axis, "EDGE", 0, 0, 0, true, 1, null, 0);
                    }

                    if (!axis1Selected)
                        return Fail($"Failed to select direction1 axis: {request.Direction1Axis}");

                    // Select direction 2 axis if provided (Mark 2)
                    if (!string.IsNullOrEmpty(request.Direction2Axis))
                    {
                        bool axis2Selected = model.Extension.SelectByID2(
                            request.Direction2Axis, "AXIS", 0, 0, 0, true, 2, null, 0);

                        if (!axis2Selected)
                        {
                            axis2Selected = model.Extension.SelectByID2(
                                request.Direction2Axis, "EDGE", 0, 0, 0, true, 2, null, 0);
                        }
                        // Direction 2 is optional, don't fail if not found
                    }
                }
                else
                {
                    var selMgr = model.SelectionManager as ISelectionMgr;
                    if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) < 2)
                        return Fail("Need feature_name and direction1_axis, OR pre-select feature (Mark 4) and edge (Mark 1)");
                }

                const int swFmLPattern = 6;
                var patternDef = model.FeatureManager.CreateDefinition(swFmLPattern);
                if (patternDef == null) return Fail("Failed to create pattern definition");

                dynamic def = patternDef;
                def.D1EndCondition = 1; // SpacingAndInstances
                def.D1Spacing = request.D1Spacing;
                def.D1TotalInstances = request.D1Instances;
                def.D1ReverseDirection = request.D1Reverse;
                def.D2EndCondition = 1;
                def.D2Spacing = request.D2Spacing;
                def.D2TotalInstances = request.D2Instances > 0 ? request.D2Instances : 1;
                def.D2ReverseDirection = request.D2Reverse;
                def.GeometryPattern = request.GeometryPattern;

                var feature = model.FeatureManager.CreateFeature(patternDef);
                if (feature == null) return Fail("CreateFeature failed for linear pattern");

                string name = (feature as Feature)?.Name ?? "LPattern";
                return Success($"Linear pattern: D1={request.D1Instances}x{request.D1Spacing}m", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        public Task<FeatureResult> CreateCircularPattern(CircularPatternRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double spacing = request.Spacing;
                if (spacing <= 0 || spacing > 360) return Fail($"Spacing must be 0-360 degrees");
                if (request.Instances < 2) return Fail($"Instances must be >= 2");

                // If feature_name and axis_name provided, auto-select them
                if (!string.IsNullOrEmpty(request.FeatureName) && !string.IsNullOrEmpty(request.AxisName))
                {
                    // Clear existing selection
                    model.ClearSelection2(true);

                    // Select feature with Mark 4
                    bool featureSelected = model.Extension.SelectByID2(
                        request.FeatureName, "BODYFEATURE", 0, 0, 0, false, 4, null, 0);

                    if (!featureSelected)
                    {
                        // Try as sketch feature
                        featureSelected = model.Extension.SelectByID2(
                            request.FeatureName, "SKETCH", 0, 0, 0, false, 4, null, 0);
                    }

                    if (!featureSelected)
                        return Fail($"Failed to select feature: {request.FeatureName}");

                    // Select axis with Mark 1 (append to selection)
                    bool axisSelected = model.Extension.SelectByID2(
                        request.AxisName, "AXIS", 0, 0, 0, true, 1, null, 0);

                    if (!axisSelected)
                        return Fail($"Failed to select axis: {request.AxisName}");
                }
                else
                {
                    // Fallback: check if already selected
                    var selMgr = model.SelectionManager as ISelectionMgr;
                    if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) < 2)
                        return Fail("Need feature_name and axis_name, OR pre-select feature (Mark 4) and axis (Mark 1)");
                }

                double spacingRad = spacing * Math.PI / 180.0;
                double spacing2Rad = request.Spacing2 * Math.PI / 180.0;

                const int swFmCirPattern = 5;
                var patternDef = model.FeatureManager.CreateDefinition(swFmCirPattern);
                if (patternDef == null) return Fail("Failed to create pattern definition");

                dynamic def = patternDef;
                def.Spacing = spacingRad;
                def.TotalInstances = request.Instances;
                def.EqualSpacing = request.EqualSpacing || !request.HasEqualSpacing();
                def.BodyPattern = false;

                if (request.Instances2 > 1)
                {
                    def.Direction2 = true;
                    def.Spacing2 = spacing2Rad;
                    def.TotalInstances2 = request.Instances2;
                }

                var feature = model.FeatureManager.CreateFeature(patternDef);
                if (feature == null) return Fail("CreateFeature failed for circular pattern - verify feature and axis are valid");

                string name = (feature as Feature)?.Name ?? "CirPattern";
                return Success($"Circular pattern: {request.Instances}x{spacing}°", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Sweep Operations ==========

        public Task<FeatureResult> CreateSweepBoss(SweepBossRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                // Auto-select profile and path if provided
                if (!string.IsNullOrEmpty(request.ProfileName) && !string.IsNullOrEmpty(request.PathName))
                {
                    model.ClearSelection2(true);

                    // VBA pattern: BOTH use Append=true, Profile (Mark 1) first, Path (Mark 4) second
                    bool profileSelected = model.Extension.SelectByID2(
                        request.ProfileName, "SKETCH", 0, 0, 0, true, 1, null, 0);

                    if (!profileSelected)
                        return Fail($"Failed to select profile sketch '{request.ProfileName}' - check name matches Feature Tree exactly");

                    bool pathSelected = model.Extension.SelectByID2(
                        request.PathName, "SKETCH", 0, 0, 0, true, 4, null, 0);

                    if (!pathSelected)
                        return Fail($"Failed to select path sketch '{request.PathName}' - check name matches Feature Tree exactly");

                    // Verify selections
                    var selMgr = model.SelectionManager as ISelectionMgr;
                    int selCount = selMgr?.GetSelectedObjectCount2(-1) ?? 0;
                    if (selCount < 2)
                        return Fail($"Selection verification failed: only {selCount} items selected, need 2");
                }
                else
                {
                    var selMgr = model.SelectionManager as ISelectionMgr;
                    if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) < 2)
                        return Fail("Need profile_name and path_name, OR pre-select profile (Mark 1) and path (Mark 4)");
                }

                // Try CreateDefinition approach first
                const int swFmSweep = 22; // swFeatureNameID_e.swFmSweep
                var sweepDef = model.FeatureManager.CreateDefinition(swFmSweep);

                if (sweepDef != null)
                {
                    var sweepData = sweepDef as SweepFeatureData;
                    if (sweepData != null)
                    {
                        sweepData.AdvancedSmoothing = false;
                        sweepData.AlignWithEndFaces = false;
                        sweepData.AutoSelect = true;
                        sweepData.Merge = true;
                        sweepData.TangentPropagation = false;
                    }

                    var feature = model.FeatureManager.CreateFeature(sweepDef);
                    if (feature != null)
                    {
                        string name = (feature as Feature)?.Name ?? "Sweep";
                        return Success("Sweep boss created", name);
                    }
                }

                return Fail("CreateFeature failed - ensure: 1) Profile is CLOSED 2) Profile touches path START 3) Profile is PERPENDICULAR to path");
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        public Task<FeatureResult> CreateSweepCut(SweepCutRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                // Auto-select profile and path if provided
                if (!string.IsNullOrEmpty(request.ProfileName) && !string.IsNullOrEmpty(request.PathName))
                {
                    model.ClearSelection2(true);

                    // VBA pattern: BOTH use Append=true, Profile (Mark 1) first, Path (Mark 4) second
                    bool profileSelected = model.Extension.SelectByID2(
                        request.ProfileName, "SKETCH", 0, 0, 0, true, 1, null, 0);

                    if (!profileSelected)
                        return Fail($"Failed to select profile sketch '{request.ProfileName}' - check name matches Feature Tree exactly");

                    bool pathSelected = model.Extension.SelectByID2(
                        request.PathName, "SKETCH", 0, 0, 0, true, 4, null, 0);

                    if (!pathSelected)
                        return Fail($"Failed to select path sketch '{request.PathName}' - check name matches Feature Tree exactly");

                    // Verify selections
                    var selMgr = model.SelectionManager as ISelectionMgr;
                    int selCount = selMgr?.GetSelectedObjectCount2(-1) ?? 0;
                    if (selCount < 2)
                        return Fail($"Selection verification failed: only {selCount} items selected, need 2");
                }
                else
                {
                    var selMgr = model.SelectionManager as ISelectionMgr;
                    if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) < 2)
                        return Fail("Need profile_name and path_name, OR pre-select profile (Mark 1) and path (Mark 4)");
                }

                // Try CreateDefinition approach first
                const int swFmSweepCut = 23; // swFeatureNameID_e.swFmSweepCut
                var sweepDef = model.FeatureManager.CreateDefinition(swFmSweepCut);

                if (sweepDef != null)
                {
                    var sweepData = sweepDef as SweepFeatureData;
                    if (sweepData != null)
                    {
                        sweepData.AdvancedSmoothing = false;
                        sweepData.AlignWithEndFaces = false;
                        sweepData.AutoSelect = true;
                        sweepData.TangentPropagation = false;
                    }

                    var feature = model.FeatureManager.CreateFeature(sweepDef);
                    if (feature != null)
                    {
                        string name = (feature as Feature)?.Name ?? "Cut-Sweep";
                        return Success("Sweep cut created", name);
                    }
                }

                return Fail("CreateFeature failed - ensure: 1) Profile is CLOSED 2) Profile touches path START 3) Profile is PERPENDICULAR to path 4) Existing body to cut from");
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Mirror Operations ==========

        public Task<FeatureResult> CreateMirror(MirrorRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                // Auto-select feature and mirror plane if provided
                if (!string.IsNullOrEmpty(request.FeatureName) && !string.IsNullOrEmpty(request.MirrorPlane))
                {
                    model.ClearSelection2(true);

                    // For Mirror: Features need Mark 4, Plane needs Mark 2
                    // First select mirror plane with Mark 2
                    string planeName = request.MirrorPlane;
                    bool planeSelected = model.Extension.SelectByID2(
                        planeName, "PLANE", 0, 0, 0, false, 2, null, 0);

                    if (!planeSelected)
                    {
                        // Try with " Plane" suffix for standard planes
                        planeSelected = model.Extension.SelectByID2(
                            planeName + " Plane", "PLANE", 0, 0, 0, false, 2, null, 0);
                    }

                    if (!planeSelected)
                        return Fail($"Failed to select mirror plane: {request.MirrorPlane}");

                    // Then select feature(s) to mirror with Mark 4 (append)
                    bool featureSelected = model.Extension.SelectByID2(
                        request.FeatureName, "BODYFEATURE", 0, 0, 0, true, 4, null, 0);

                    if (!featureSelected)
                    {
                        // Try as solid body for body mirror
                        featureSelected = model.Extension.SelectByID2(
                            request.FeatureName, "SOLIDBODY", 0, 0, 0, true, 4, null, 0);
                    }

                    if (!featureSelected)
                        return Fail($"Failed to select feature: {request.FeatureName}");
                }
                else
                {
                    var selMgr = model.SelectionManager as ISelectionMgr;
                    if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) < 2)
                        return Fail("Need feature_name and mirror_plane, OR pre-select feature (Mark 4) and plane (Mark 2)");
                }

                bool merge = request.Merge || !request.HasMerge();

                var feature = model.FeatureManager.InsertMirrorFeature2(
                    request.MirrorBodies,
                    request.GeometryPattern,
                    merge,
                    request.Knit,
                    1 // swFeatureScope_AllBodies
                );

                if (feature == null) return Fail("InsertMirrorFeature2 failed - check feature and plane selection");

                string name = (feature as Feature)?.Name ?? "Mirror";
                string type = request.MirrorBodies ? "bodies" : "features";
                return Success($"Mirror created: {type}", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Selection Helper ==========

        public Task<OperationResult> SelectByName(SelectByNameRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null)
                    return Task.FromResult(new OperationResult { Success = false, Message = "No active document" });

                string type = (request.Type?.ToUpper()) switch
                {
                    "FACE" => "FACE",
                    "EDGE" => "EDGE",
                    "PLANE" => "PLANE",
                    "AXIS" => "AXIS",
                    "REFAXIS" => "AXIS",
                    "FEATURE" => "BODYFEATURE",
                    "BODY" => "SOLIDBODY",
                    "SKETCH" => "SKETCH",
                    "SKETCHSEGMENT" => "SKETCHSEGMENT",
                    "EXTRUDFEATURE" => "BODYFEATURE",
                    "CUT" => "BODYFEATURE",
                    _ => request.Type ?? "BODYFEATURE"
                };

                bool success = model.Extension.SelectByID2(
                    request.Name, type,
                    0, 0, 0,
                    request.Append, request.Mark,
                    null, 0
                );

                return Task.FromResult(new OperationResult
                {
                    Success = success,
                    Message = success ? $"Selected '{request.Name}'" : $"Failed to select '{request.Name}'",
                    EntityName = request.Name
                });
            }
            catch (Exception ex)
            {
                return Task.FromResult(new OperationResult { Success = false, Message = ex.Message });
            }
        }

        // ========== Shell Operations ==========

        public Task<FeatureResult> CreateShell(ShellRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double thickness = request.Thickness;
                if (thickness <= 0) return Fail($"Thickness must be > 0, got {thickness}");

                // Auto-select faces if face_points provided
                if (request.FacePoints != null && request.FacePoints.Count > 0)
                {
                    model.ClearSelection2(true);
                    foreach (var pt in request.FacePoints)
                    {
                        bool selected = SelectFaceAtPoint(model, pt.X, pt.Y, pt.Z, 0, true);
                        if (!selected)
                            return Fail($"Failed to select face at ({pt.X}, {pt.Y}, {pt.Z})");
                    }
                }

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) == 0)
                    return Fail("No faces selected - provide face_points or pre-select faces to remove");

                // InsertFeatureShell is on ModelDoc2, returns void
                // Parameters: thickness (double), shellOutward (bool)
                model.InsertFeatureShell(thickness, request.Reverse);

                // Rebuild to apply the shell
                model.EditRebuild3();

                return Success($"Shell created: thickness={thickness}m", "Shell");
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Rib Operations ==========

        public Task<FeatureResult> CreateRib(RibRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double thickness = request.Thickness;
                if (thickness <= 0) return Fail($"Thickness must be > 0, got {thickness}");

                // Check for active sketch with open profile
                if (model.SketchManager.ActiveSketch == null)
                    return Fail("No active sketch - create an open sketch profile first");

                double draftAngleRad = request.DraftAngle * Math.PI / 180.0;

                // InsertRib parameters:
                // Is2Sided, ReverseThicknessDir, Thickness, ReferenceEdgeIndex,
                // ReverseMaterialDir, IsDrafted, DraftOutward, DraftAngle,
                // IsNormToSketch, IsDraftedFromWall
                model.FeatureManager.InsertRib(
                    request.Is2Sided,
                    request.ReverseThickness,
                    thickness,
                    request.ReferenceEdgeIndex,
                    request.ReverseMaterial,
                    request.IsDrafted,
                    request.DraftOutward,
                    draftAngleRad,
                    request.NormalToSketch,
                    false  // IsDraftedFromWall - default false
                );

                // InsertRib doesn't return the feature, get it from feature manager
                var featureCount = model.FeatureManager.GetFeatureCount(false);
                return Success($"Rib created: thickness={thickness}m, 2-sided={request.Is2Sided}", "Rib");
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Draft Operations ==========

        public Task<FeatureResult> CreateDraft(DraftRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                double angle = request.Angle;
                if (angle <= 0 || angle >= 90) return Fail($"Draft angle must be 0-90 degrees, got {angle}");

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) < 2)
                    return Fail("Need neutral plane (Mark 1) and faces to draft (Mark 2) selected");

                double angleRad = angle * Math.PI / 180.0;

                // InsertMultiFaceDraft parameters:
                // DraftAngle (double), ReverseDirection (bool), DraftOutward (bool),
                // PropagateType (int), IsStepDraft (bool), IsBodyDraft (bool)
                var feature = model.FeatureManager.InsertMultiFaceDraft(
                    angleRad,           // Draft angle in radians
                    request.Reverse,    // Reverse direction
                    false,              // Draft outward
                    0,                  // PropagateType: 0=None
                    false,              // IsStepDraft
                    false               // IsBodyDraft
                );

                if (feature == null) return Fail("InsertMultiFaceDraft failed - check neutral plane and face selection");

                string name = (feature as Feature)?.Name ?? "Draft";
                return Success($"Draft created: angle={angle}°", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Loft Operations ==========

        public Task<FeatureResult> CreateLoftBoss(LoftBossRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) < 2)
                    return Fail("Need 2+ profile sketches selected in order");

                // Close any active sketch
                if (model.SketchManager.ActiveSketch != null)
                    model.SketchManager.InsertSketch(true);

                bool merge = request.Merge || !request.HasMerge();
                bool maintainTangency = request.MaintainTangency || !request.HasMaintainTangency();

                // Tangency types: 0=None, 1=Normal to profile, 2=Direction vector
                short startTangency = (short)request.StartTangency;
                short endTangency = (short)request.EndTangency;
                short thinType = 0; // 0=OneDirection

                // InsertProtrusionBlend2: 18 parameters
                // Closed, MaintainTangency, Smooth, TessToleranceFactor,
                // StartMatchingType, EndMatchingType, StartMatchAngle, EndMatchAngle,
                // IsThinBody, ThinForward, ThinReverse, Thickness1, Thickness2,
                // ThinType, UseFeatScope, UseAutoSelect, GuideCurveStart, GuideCurveInfluence
                var feature = model.FeatureManager.InsertProtrusionBlend2(
                    request.Closed,          // Closed
                    maintainTangency,        // MaintainTangency
                    true,                    // Smooth
                    1.0,                     // TessToleranceFactor
                    startTangency,           // StartMatchingType (short)
                    endTangency,             // EndMatchingType (short)
                    0.0,                     // StartMatchAngle
                    0.0,                     // EndMatchAngle
                    request.ThinFeature,     // IsThinBody
                    false,                   // ThinForward
                    false,                   // ThinReverse
                    request.ThinThickness1,  // Thickness1
                    request.ThinThickness2,  // Thickness2
                    thinType,                // ThinType (short)
                    merge,                   // UseFeatScope
                    true,                    // UseAutoSelect
                    false,                   // GuideCurveStart
                    0                        // GuideCurveInfluence
                );

                if (feature == null) return Fail("InsertProtrusionBlend2 failed - check profile selection order");

                string name = (feature as Feature)?.Name ?? "Loft";
                return Success($"Loft boss created: closed={request.Closed}", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        public Task<FeatureResult> CreateLoftCut(LoftCutRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                var selMgr = model.SelectionManager as ISelectionMgr;
                if (selMgr == null || selMgr.GetSelectedObjectCount2(-1) < 2)
                    return Fail("Need 2+ profile sketches selected in order");

                // Close any active sketch
                if (model.SketchManager.ActiveSketch != null)
                    model.SketchManager.InsertSketch(true);

                bool maintainTangency = request.MaintainTangency || !request.HasMaintainTangency();
                short startTangency = (short)request.StartTangency;
                short endTangency = (short)request.EndTangency;

                // InsertCutBlend: 12 parameters
                // Closed, MaintainTangency, Smooth, TessToleranceFactor,
                // StartMatchingType, EndMatchingType, IsThinBody, Thickness1, Thickness2,
                // ThinType, UseFeatScope, UseAutoSelect
                short thinType = 0;
                var feature = model.FeatureManager.InsertCutBlend(
                    request.Closed,          // Closed
                    maintainTangency,        // MaintainTangency
                    true,                    // Smooth
                    1.0,                     // TessToleranceFactor
                    startTangency,           // StartMatchingType
                    endTangency,             // EndMatchingType
                    request.ThinFeature,     // IsThinBody
                    request.ThinThickness1,  // Thickness1
                    request.ThinThickness2,  // Thickness2
                    thinType,                // ThinType
                    true,                    // UseFeatScope
                    true                     // UseAutoSelect
                );

                if (feature == null) return Fail("InsertCutBlend failed - check profile selection and existing body");

                string name = (feature as Feature)?.Name ?? "Cut-Loft";
                return Success($"Loft cut created: closed={request.Closed}", name);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Reference Geometry Operations ==========

        public Task<FeatureResult> CreateReferencePlane(CreateReferencePlaneRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                string basePlane = request.BasePlane;
                if (string.IsNullOrEmpty(basePlane)) return Fail("Base plane name is required");

                int constraintType = request.ConstraintType;
                if (constraintType == 0) constraintType = 8; // Default to Distance

                double value = request.Value;

                // For angle constraint, convert degrees to radians
                if (constraintType == 16) // swRefPlaneReferenceConstraint_Angle
                {
                    value = value * Math.PI / 180.0;
                }

                // If flip is true and using distance/angle, negate the value
                if (request.Flip && (constraintType == 8 || constraintType == 16))
                {
                    value = -value;
                }

                // Clear any existing selection
                model.ClearSelection2(true);

                // Select the base plane
                bool selected = model.Extension.SelectByID2(
                    basePlane, "PLANE", 0, 0, 0, false, 0, null, 0);

                if (!selected)
                {
                    // Try selecting as a face (for reference from existing geometry)
                    selected = model.Extension.SelectByID2(
                        basePlane, "FACE", 0, 0, 0, false, 0, null, 0);
                }

                if (!selected) return Fail($"Failed to select base plane: {basePlane}");

                // Create the reference plane
                // InsertRefPlane(FirstConstraint, FirstValue, SecondConstraint, SecondValue, ThirdConstraint, ThirdValue)
                var refPlane = model.FeatureManager.InsertRefPlane(
                    constraintType,  // First constraint type
                    value,           // First constraint value
                    0,               // Second constraint (unused)
                    0,               // Second value
                    0,               // Third constraint (unused)
                    0                // Third value
                );

                if (refPlane == null) return Fail("InsertRefPlane failed - check base plane selection and constraint type");

                string planeName = (refPlane as Feature)?.Name ?? "Plane";
                string constraintName = constraintType switch
                {
                    1 => "Parallel",
                    2 => "Perpendicular",
                    4 => "Coincident",
                    8 => "Distance",
                    16 => "Angle",
                    _ => "Unknown"
                };

                model.ClearSelection2(true);
                return Success($"Reference plane created: {constraintName}, value={request.Value}", planeName);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        public Task<FeatureResult> CreateReferenceAxis(CreateReferenceAxisRequest request)
        {
            try
            {
                var model = _swApp.ActiveDoc as ModelDoc2;
                if (model == null) return Fail("No active document");

                string entity1 = request.Entity1;
                string entity1Type = request.Entity1Type?.ToUpper() ?? "PLANE";

                if (string.IsNullOrEmpty(entity1)) return Fail("Entity1 name is required");

                // Clear any existing selection
                model.ClearSelection2(true);

                // Select first entity
                bool selected1 = model.Extension.SelectByID2(
                    entity1, entity1Type, 0, 0, 0, false, 0, null, 0);

                if (!selected1) return Fail($"Failed to select entity1: {entity1} as {entity1Type}");

                // Select second entity if provided (append to selection)
                if (!string.IsNullOrEmpty(request.Entity2))
                {
                    string entity2Type = request.Entity2Type?.ToUpper() ?? "PLANE";
                    bool selected2 = model.Extension.SelectByID2(
                        request.Entity2, entity2Type, 0, 0, 0, true, 0, null, 0); // true = append

                    if (!selected2) return Fail($"Failed to select entity2: {request.Entity2} as {entity2Type}");
                }

                // Create the reference axis
                // InsertAxis2(AutoSize) - true for automatic sizing
                bool success = model.InsertAxis2(true);

                if (!success) return Fail("InsertAxis2 failed - ensure valid geometry is selected (2 planes, edge, or cylindrical face)");

                // Get the actual created axis name by finding the last RefAxis feature
                string axisName = "Axis";
                var feature = model.FirstFeature() as Feature;
                while (feature != null)
                {
                    if (feature.GetTypeName2() == "RefAxis")
                    {
                        axisName = feature.Name; // Keep updating to get the last one
                    }
                    feature = feature.GetNextFeature() as Feature;
                }

                model.ClearSelection2(true);
                return Success($"Reference axis created: {axisName}", axisName);
            }
            catch (Exception ex) { return Fail(ex.Message); }
        }

        // ========== Helper Methods ==========

        private static Task<FeatureResult> Success(string message, string featureName = "")
            => Task.FromResult(new FeatureResult { Success = true, Message = message, FeatureName = featureName });

        private static Task<FeatureResult> Fail(string message)
            => Task.FromResult(new FeatureResult { Success = false, Message = message });
    }

    // Extension methods to check if optional fields were set
    public static class RequestExtensions
    {
        public static bool HasMerge(this ExtrudeBossRequest r) => r.Merge != default;
        public static bool HasMerge(this RevolveBossRequest r) => r.Merge != default;
        public static bool HasMerge(this MirrorRequest r) => r.Merge != default;
        public static bool HasMerge(this LoftBossRequest r) => r.Merge != default;
        public static bool HasEqualSpacing(this CircularPatternRequest r) => r.EqualSpacing != default;
        public static bool HasMaintainTangency(this LoftBossRequest r) => r.MaintainTangency != default;
        public static bool HasMaintainTangency(this LoftCutRequest r) => r.MaintainTangency != default;
    }
}
