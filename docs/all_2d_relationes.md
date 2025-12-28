Here are the **2D sketch relations** you can use with `IModelDoc2.SketchAddConstraints` (i.e. the string IDs you pass in), grouped a bit so it’s easier to see:

### 1. Horizontal / Vertical (2D)

These act on 2D sketch entities:

* `sgHORIZONTAL2D` – make selected **segments** horizontal in a 2D sketch ([SOLIDWORKS Web Help][1])
* `sgVERTICAL2D` – make selected **segments** vertical in a 2D sketch ([SOLIDWORKS Web Help][1])
* `sgHORIZPOINTS` – align selected **points** horizontally ([SOLIDWORKS Web Help][2])
* `sgVERTPOINTS` – align selected **points** vertically ([SOLIDWORKS Web Help][2])

> Use these after selecting one or more lines/points in an active 2D sketch.

---

### 2. Basic geometric relations

* `sgCOLINEAR` – make selected lines **collinear** ([SOLIDWORKS Web Help][3])
* `sgCORADIAL` – make selected arcs/circles **coradial** (same center & radius direction) ([SOLIDWORKS Web Help][3])
* `sgPERPENDICULAR` – make entities **perpendicular** ([SOLIDWORKS Web Help][3])
* `sgPARALLEL` – make entities **parallel** ([SOLIDWORKS Web Help][3])
* `sgTANGENT` – make entities **tangent** (line–arc, arc–arc, etc.) ([SOLIDWORKS Web Help][3])
* `sgCONCENTRIC` – make arcs/circles **concentric** (same center) ([SOLIDWORKS Web Help][3])
* `sgCOINCIDENT` – make points/vertices **coincident** with each other or with curves/origin, etc. ([SOLIDWORKS Web Help][3])
* `sgSYMMETRIC` – make entities **symmetric** about a line ([SOLIDWORKS Web Help][3])

---

### 3. Point / special position relations

* `sgATMIDDLE` – **midpoint** relation (point at the middle of a line, etc.) ([SOLIDWORKS Web Help][3])
* `sgATINTERSECT` – point **at intersection** of two entities ([SOLIDWORKS Web Help][3])
* `sgATPIERCE` – **pierce** relation (point where a 3D curve passes through a sketch plane) ([SOLIDWORKS Web Help][3])

---

### 4. Size / angle / fix

* `sgFIXED` – **fix/lock** the selected entity ([SOLIDWORKS Web Help][3])
* `sgANGLE` – angular relation (sets/locks an **angle** between entities) ([SOLIDWORKS Web Help][3])
* `sgSAMELENGTH` – make segments **equal length** (equal relation) ([StudFiles][4])

---

### 5. Arc angle relations (2D)

* `sgARCANG90` – arc angle = **90°** ([SOLIDWORKS Web Help][5])
* `sgARCANG180` – arc angle = **180°** ([SOLIDWORKS Web Help][5])
* `sgARCANG270` – arc angle = **270°** ([SOLIDWORKS Web Help][5])

---

### How you use them

Example (VBA):

```vb
' After selecting entities in an active 2D sketch:
swModel.SketchAddConstraints "sgCOINCIDENT"
swModel.SketchAddConstraints "sgHORIZONTAL2D"
swModel.SketchAddConstraints "sgSAMELENGTH"
```
