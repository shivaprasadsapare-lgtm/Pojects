# SolidWorks Selection Manager API Reference (2025)

Complete official reference for ISelectionMgr interface from SOLIDWORKS 2025 API.

**Source:** [SOLIDWORKS 2025 API - ISelectionMgr Interface Members](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr_members.html)

---

## Table of Contents
- [Public Properties](#public-properties)
- [Public Methods](#public-methods)
  - [Selection List Management](#selection-list-management)
  - [Selection Data & Points](#selection-data--points)
  - [Getting Details About Selection](#getting-details-about-selection)
  - [Object Type & Specifications](#object-type--specifications)
  - [Preselection](#preselection)
  - [Deselect Methods](#deselect-methods)
  - [Selection Annotation (Callouts)](#selection-annotation-callouts)
  - [Selection Marking and Points](#selection-marking-and-points)
- [Usage Examples](#usage-examples)
- [Best Practices](#best-practices)

---

## Public Properties

### EnableContourSelection
```csharp
bool EnableContourSelection { get; set; }
```
Enable or disable contour selection mode.

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
selMgr.EnableContourSelection = true;
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~EnableContourSelection.html)

---

### EnableSelection
```csharp
bool EnableSelection { get; set; }
```
Enable or disable selection capability.

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
selMgr.EnableSelection = false; // Disable selection
// ... perform operations ...
selMgr.EnableSelection = true;  // Re-enable
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~EnableSelection.html)

---

### SelectionColor
```csharp
int SelectionColor { get; set; }
```
Get or set the selection highlight color.

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
int currentColor = selMgr.SelectionColor;
selMgr.SelectionColor = 0xFF0000; // Set to red
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~SelectionColor.html)

---

---

## Public Methods

### Selection List Management

#### AddSelectionListObject
```csharp
void AddSelectionListObject(object Object, ISelectData Data)
```
Adds a specific object to the selection list.

**Parameters:**
- `Object` (object): Object to add (IFeature, IFace2, IEdge, etc.)
- `Data` (ISelectData): Selection data (optional, can be null)

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var selectData = selMgr.CreateSelectData();
selectData.Mark = 1;
selMgr.AddSelectionListObject(feature, selectData);
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~AddSelectionListObject.html)

---

#### AddSelectionListObjects
```csharp
int AddSelectionListObjects(object Objects, ISelectData Data)
```
Adds multiple objects to the selection list at once.

**Parameters:**
- `Objects` (object): Array of objects to add
- `Data` (ISelectData): Selection data (optional)

**Returns:** Number of objects successfully added

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
object[] objects = new object[] { face1, face2, face3 };
int added = selMgr.AddSelectionListObjects(objects, null);
Console.WriteLine($"Added {added} objects");
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~AddSelectionListObjects.html)

---
#### ResumeSelectionList2
```csharp
void ResumeSelectionList2()
```
Reinstates the previously suspended selection list.

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
selMgr.SuspendSelectionList();
// ... bulk operations ...
selMgr.ResumeSelectionList2();
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~ResumeSelectionList2.html)

---

---

### Selection Data & Points

#### CreateSelectData
```csharp
ISelectData CreateSelectData()
```
Creates an ISelectData object for use with advanced selection methods.

**Returns:** ISelectData object

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var selectData = selMgr.CreateSelectData();
selectData.Mark = 1;
selectData.X = 0.0;
selectData.Y = 0.0;
selectData.Z = 0.0;
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~CreateSelectData.html)

---

#### GetSelectionPoint2
```csharp
double[] GetSelectionPoint2(int Index)
```
Gets the selected point in model space from the current selection.

**Parameters:**
- `Index` (int): 1-based index of selected object

**Returns:** Array of 3 doubles [x, y, z] in meters

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
double[] point = selMgr.GetSelectionPoint2(1);
Console.WriteLine($"Selection point: ({point[0]}, {point[1]}, {point[2]})");
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectionPoint2.html)

---

#### GetSelectionPointInSketchSpace2
```csharp
double[] GetSelectionPointInSketchSpace2(int Index)
```
Gets the selected point projected onto the active sketch space.

**Parameters:**
- `Index` (int): 1-based index of selected object

**Returns:** Array of 3 doubles [x, y, z] in sketch coordinates

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
double[] sketchPoint = selMgr.GetSelectionPointInSketchSpace2(1);
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectionPointInSketchSpace2.html)

---

---

### Getting Details About Selection

#### GetSelectedObject6
```csharp
object GetSelectedObject6(int Index, int Mark)
```
Gets the selected object (latest non-obsolete method).

**Parameters:**
- `Index` (int): 1-based index of selected object
- `Mark` (int): Selection mark (use -1 for any mark)

**Returns:** Selected object (cast to appropriate interface)

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var face = (IFace2)selMgr.GetSelectedObject6(1, -1);
var edge = (IEdge)selMgr.GetSelectedObject6(2, -1);
var feature = (IFeature)selMgr.GetSelectedObject6(3, -1);
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectedObject6.html)

---

#### GetSelectedObjectCount2
```csharp
int GetSelectedObjectCount2(int Mark)
```
Gets the number of selected objects (supports marks).

**Parameters:**
- `Mark` (int): Filter by mark (use -1 for all marks)

**Returns:** Count of selected objects

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
int totalCount = selMgr.GetSelectedObjectCount2(-1);
int mark1Count = selMgr.GetSelectedObjectCount2(1);
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectedObjectCount2.html)

---

#### GetSelectedObjectLoop2
```csharp
ILoop2 GetSelectedObjectLoop2(int Index)
```
Gets the loop if an edge loop is selected.

**Parameters:**
- `Index` (int): 1-based index of selected object

**Returns:** ILoop2 object or null

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var loop = selMgr.GetSelectedObjectLoop2(1);
if (loop != null)
{
    // Process loop
}
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectedObjectLoop2.html)

---

#### GetSelectedObjectMark
```csharp
int GetSelectedObjectMark(int Index)
```
Gets the mark value assigned to a selected item.

**Parameters:**
- `Index` (int): 1-based index of selected object

**Returns:** Mark value

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
int mark = selMgr.GetSelectedObjectMark(1);
Console.WriteLine($"Selection mark: {mark}");
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectedObjectMark.html)

---

#### GetSelectedObjectsComponent4
```csharp
IComponent2 GetSelectedObjectsComponent4(int Index, out int MarkOrSelIndex)
```
Gets the component of the selected object (latest version).

**Parameters:**
- `Index` (int): 1-based index of selected object
- `MarkOrSelIndex` (out int): Returns mark or selection index

**Returns:** IComponent2 object

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
int markOrIndex;
var component = selMgr.GetSelectedObjectsComponent4(1, out markOrIndex);
if (component != null)
{
    Console.WriteLine($"Component: {component.Name2}");
}
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectedObjectsComponent4.html)

---

#### GetSelectedObjectsDrawingView2
```csharp
IView GetSelectedObjectsDrawingView2(int Index, out int MarkOrSelIndex)
```
Gets the drawing view for the selected object (for drawings).

**Parameters:**
- `Index` (int): 1-based index of selected object
- `MarkOrSelIndex` (out int): Returns mark or selection index

**Returns:** IView object

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
int markOrIndex;
var view = selMgr.GetSelectedObjectsDrawingView2(1, out markOrIndex);
if (view != null)
{
    Console.WriteLine($"View: {view.Name}");
}
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectedObjectsDrawingView2.html)

---

#### GetSelectedObjectsFace
```csharp
IFace2 GetSelectedObjectsFace(int Index)
```
Gets the face of a selected silhouette edge.

**Parameters:**
- `Index` (int): 1-based index of selected object

**Returns:** IFace2 object

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var face = selMgr.GetSelectedObjectsFace(1);
if (face != null)
{
    double area = face.GetArea();
}
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectedObjectsFace.html)

---

---

### Object Type & Specifications

#### GetSelectedObjectType3
```csharp
swSelectType_e GetSelectedObjectType3(int Index, int Mark)
```
Gets the type of selected object.

**Parameters:**
- `Index` (int): 1-based index of selected object
- `Mark` (int): Selection mark (use -1 for any mark)

**Returns:** swSelectType_e enum value

**Common Return Values:**
- `swSelEDGES` (1) - Edge
- `swSelFACES` (2) - Face
- `swSelVERTICES` (3) - Vertex
- `swSelDATUMPLANES` (4) - Datum plane
- `swSelSKETCHES` (22) - Sketch
- `swSelSKETCHSEGS` (23) - Sketch segment
- `swSelCOMPONENTS` (20) - Component

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var type = selMgr.GetSelectedObjectType3(1, -1);
switch (type)
{
    case swSelectType_e.swSelFACES:
        Console.WriteLine("Face selected");
        break;
    case swSelectType_e.swSelEDGES:
        Console.WriteLine("Edge selected");
        break;
}
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectedObjectType3.html)

---

#### GetSelectByIdSpecification
```csharp
string GetSelectByIdSpecification(object Object)
```
Gets the selection specification string for an object (for use with SelectByID2).

**Parameters:**
- `Object` (object): Object to get specification for

**Returns:** Selection specification string

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var face = (IFace2)selMgr.GetSelectedObject6(1, -1);
string spec = selMgr.GetSelectByIdSpecification(face);
// Use spec with SelectByID2
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectByIdSpecification.html)

---

#### GetSelectionSpecification
```csharp
ISelectionSpecification GetSelectionSpecification(int Index)
```
Gets the selection specification (details about how the entity was selected).

**Parameters:**
- `Index` (int): 1-based index of selected object

**Returns:** ISelectionSpecification object

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var spec = selMgr.GetSelectionSpecification(1);
// Access specification properties
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetSelectionSpecification.html)

---

---

### Preselection

#### GetPreSelectedObject
```csharp
object GetPreSelectedObject()
```
Gets the object that is currently pre-selected (highlighted before actual selection).

**Returns:** Pre-selected object or null

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var preSelected = selMgr.GetPreSelectedObject();
if (preSelected != null)
{
    Console.WriteLine("Object is pre-selected");
}
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~GetPreSelectedObject.html)

---

---

### Deselect Methods

#### DeSelect2
```csharp
void DeSelect2(int Index, int Mark)
```
Deselects a specified entity.

**Parameters:**
- `Index` (int): 1-based index of object to deselect
- `Mark` (int): Selection mark (use -1 for any mark)

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
selMgr.DeSelect2(1, -1); // Deselect first item
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~DeSelect2.html)

---

#### IDeSelect2
```csharp
void IDeSelect2(int Index, int Mark)
```
Alternative deselect variant using index/mark.

**Parameters:**
- `Index` (int): 1-based index of object to deselect
- `Mark` (int): Selection mark (use -1 for any mark)

**Note:** Prefer using `DeSelect2` in most cases.

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~IDeSelect2.html)

---

---

### Selection Annotation (Callouts)

#### CreateCallout2
```csharp
ICallout CreateCallout2(int Index, ICalloutHandler CalloutHandler)
```
Creates a callout for the current selection.

**Parameters:**
- `Index` (int): 1-based index of selected object
- `CalloutHandler` (ICalloutHandler): Callout event handler

**Returns:** ICallout object

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var callout = selMgr.CreateCallout2(1, null);
if (callout != null)
{
    callout.Label2[0] = "Custom Label";
    callout.Value[0] = "Value";
    callout.Display(true);
}
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~CreateCallout2.html)

---

#### SetCallout
```csharp
void SetCallout(int Index, ICallout Callout)
```
Adds a callout to the currently selected object.

**Parameters:**
- `Index` (int): 1-based index of selected object
- `Callout` (ICallout): Callout object to attach

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var callout = selMgr.CreateCallout2(1, null);
selMgr.SetCallout(1, callout);
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~SetCallout.html)

---

---

### Selection Marking and Points

#### SetSelectedObjectMark
```csharp
void SetSelectedObjectMark(int Index, int NewMark, int CurrentMark)
```
Sets the mark value for the specified selection index.

**Parameters:**
- `Index` (int): 1-based index of selected object
- `NewMark` (int): New mark value to assign
- `CurrentMark` (int): Current mark value (use -1 for any mark)

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
selMgr.SetSelectedObjectMark(1, 5, -1); // Change mark to 5
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~SetSelectedObjectMark.html)

---

#### SetSelectionPoint2
```csharp
void SetSelectionPoint2(int Index, ISelectData Data)
```
Sets the selection point in model space.

**Parameters:**
- `Index` (int): 1-based index of selected object
- `Data` (ISelectData): Selection data containing point coordinates

**Usage:**
```csharp
var selMgr = (ISelectionMgr)model.SelectionManager;
var selectData = selMgr.CreateSelectData();
selectData.X = 0.05;
selectData.Y = 0.05;
selectData.Z = 0.0;
selMgr.SetSelectionPoint2(1, selectData);
```

**Reference:** [SOLIDWORKS API Help](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr~SetSelectionPoint2.html)

---

---

## Usage Examples

### Example 1: Iterate Through All Selections

```csharp
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

public void IterateSelections(ModelDoc2 model)
{
    var selMgr = (ISelectionMgr)model.SelectionManager;
    int count = selMgr.GetSelectedObjectCount2(-1);

    Console.WriteLine($"Total selections: {count}");

    for (int i = 1; i <= count; i++)
    {
        var type = selMgr.GetSelectedObjectType3(i, -1);
        var obj = selMgr.GetSelectedObject6(i, -1);
        int mark = selMgr.GetSelectedObjectMark(i);

        Console.WriteLine($"[{i}] Type: {type}, Mark: {mark}");

        switch (type)
        {
            case swSelectType_e.swSelFACES:
                var face = (IFace2)obj;
                Console.WriteLine($"    Face Area: {face.GetArea()}");
                break;

            case swSelectType_e.swSelEDGES:
                var edge = (IEdge)obj;
                Console.WriteLine($"    Edge Length: {edge.GetLength()}");
                break;

            case swSelectType_e.swSelVERTICES:
                var vertex = (IVertex)obj;
                double[] point = vertex.GetPoint();
                Console.WriteLine($"    Vertex: ({point[0]}, {point[1]}, {point[2]})");
                break;
        }
    }
}
```

---

### Example 2: Select Multiple Objects with Marks

```csharp
public void SelectWithMarks(ModelDoc2 model)
{
    var selMgr = (ISelectionMgr)model.SelectionManager;
    var modelDocExt = (ModelDocExtension)model.Extension;

    // Clear existing selections
    model.ClearSelection2(true);

    // Suspend for performance
    selMgr.SuspendSelectionList();

    // Select Front Plane with mark 1
    modelDocExt.SelectByID2("Front Plane", "PLANE", 0, 0, 0, false, 1, null, 0);

    // Select Top Plane with mark 2
    modelDocExt.SelectByID2("Top Plane", "PLANE", 0, 0, 0, true, 2, null, 0);

    // Resume selection list
    selMgr.ResumeSelectionList2();

    // Get objects by mark
    for (int i = 1; i <= 2; i++)
    {
        int mark = selMgr.GetSelectedObjectMark(i);
        var obj = selMgr.GetSelectedObject6(i, mark);
        Console.WriteLine($"Selection {i}: Mark {mark}");
    }
}
```

---

### Example 3: Add Multiple Objects to Selection

```csharp
public void AddObjectsToSelection(ModelDoc2 model, IFeature[] features)
{
    var selMgr = (ISelectionMgr)model.SelectionManager;

    // Create selection data
    var selectData = selMgr.CreateSelectData();
    selectData.Mark = 1;

    // Suspend for performance
    selMgr.SuspendSelectionList();

    // Add features to selection
    object[] objArray = features.Cast<object>().ToArray();
    int added = selMgr.AddSelectionListObjects(objArray, selectData);

    selMgr.ResumeSelectionList2();

    Console.WriteLine($"Added {added} features to selection");
}
```

---

### Example 4: Get Selection Point

```csharp
public void GetSelectionDetails(ModelDoc2 model)
{
    var selMgr = (ISelectionMgr)model.SelectionManager;

    if (selMgr.GetSelectedObjectCount2(-1) > 0)
    {
        // Get selection point
        double[] point = selMgr.GetSelectionPoint2(1);
        Console.WriteLine($"Selection point: ({point[0]}, {point[1]}, {point[2]})");

        // Get selection type
        var type = selMgr.GetSelectedObjectType3(1, -1);
        Console.WriteLine($"Selection type: {type}");

        // Get the object
        var obj = selMgr.GetSelectedObject6(1, -1);

        if (type == swSelectType_e.swSelFACES)
        {
            var face = (IFace2)obj;
            Console.WriteLine($"Face area: {face.GetArea()} m²");
        }
    }
}
```

---

### Example 5: Create Callout for Selection

```csharp
public void AddCalloutToSelection(ModelDoc2 model)
{
    var selMgr = (ISelectionMgr)model.SelectionManager;

    if (selMgr.GetSelectedObjectCount2(-1) > 0)
    {
        // Create callout
        var callout = selMgr.CreateCallout2(1, null);

        if (callout != null)
        {
            callout.Label2[0] = "Selected Item";
            callout.Value[0] = "Details here";
            callout.Display(true);

            // Attach to selection
            selMgr.SetCallout(1, callout);
        }
    }
}
```

---

---

## Best Practices

### ✅ DO:

1. **Always use the latest method versions** (e.g., `GetSelectedObject6`, `GetSelectedObjectCount2`, `DeSelect2`)
   - Older methods without numbers are obsolete

2. **Use -1 for mark parameter** when you want to work with any mark:
   ```csharp
   var obj = selMgr.GetSelectedObject6(1, -1); // Any mark
   ```

3. **Suspend/Resume selection list** for bulk operations:
   ```csharp
   selMgr.SuspendSelectionList();
   // ... multiple selections ...
   selMgr.ResumeSelectionList2();
   ```

4. **Check selection count** before accessing:
   ```csharp
   int count = selMgr.GetSelectedObjectCount2(-1);
   if (count > 0)
   {
       var obj = selMgr.GetSelectedObject6(1, -1);
   }
   ```

5. **Use marks to group related selections**:
   ```csharp
   // Mark 1 for first set
   // Mark 2 for second set
   ```

6. **Remember: Selection indices start at 1, not 0**

---

### ❌ DON'T:

1. **Don't use obsolete methods**:
   - ❌ `GetSelectedObject` → ✅ Use `GetSelectedObject6`
   - ❌ `GetSelectionPoint` → ✅ Use `GetSelectionPoint2`
   - ❌ `DeSelect` → ✅ Use `DeSelect2`

2. **Don't forget ISelectionMgr objects are transient**:
   - They become invalid after new selections are made

3. **Don't use zero-based indices**:
   - ❌ `selMgr.GetSelectedObject6(0, -1)` → ✅ Use `1` as first index

4. **Don't skip type checking**:
   ```csharp
   // Always verify type before casting
   var type = selMgr.GetSelectedObjectType3(1, -1);
   if (type == swSelectType_e.swSelFACES)
   {
       var face = (IFace2)selMgr.GetSelectedObject6(1, -1);
   }
   ```

---

---

## Additional Resources

**Official Documentation:**
- [ISelectionMgr Interface Members - SOLIDWORKS 2025 API](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISelectionMgr_members.html)
- [SelectionManager Overview - SOLIDWORKS 2025](https://help.solidworks.com/2025/English/SWConnected/swdotworks/c_selectionmanager_features.htm)
- [Using the SelectionManager - SOLIDWORKS 2025](https://help.solidworks.com/2025/english/SWConnected/swdotworks/t_using_selectionmanager.htm)

**Community Resources:**
- [How to work with selections in SOLIDWORKS API](https://cadbooster.com/how-to-work-with-selections-in-the-solidworks-api/)
- [Performing entity selection using SOLIDWORKS API](https://www.codestack.net/solidworks-api/document/selection/)

---

**Document Version:** 1.0
**API Version:** SOLIDWORKS 2025
**Last Updated:** December 23, 2025
