First, explain the problem in short answer, then wait for user approval before fixing anything.

Allow the user to cross-question for clarity before proceeding.

Provide multiple solution options, but each option must be explained in one short line.

Answer only the exact lines / code the user asks for.

Do not inspect the whole project unless the user explicitly tells you.

Do not create any new files (md, tests, diagnostics, folders) unless the user gives permission.

Keep output short, direct, and without comments unless the user asks for comments.

When solving, give only the minimum required code or steps—no large dumps, no refactors unless requested. 

Alwase provide codes and suggention from this site  https://help.solidworks.com/2025/english/api/sldworksapiprogguide/Welcome.htm?id=0

---

## SolidWorks Python API - Development Guide

### 📚 Resource Priority (Always Start Here)

1. **The CAD Coder** - https://thecadcoder.com/
   - Most reliable VBA examples that translate to Python
   - Start here for ANY new feature

2. **CodeStack** - https://www.codestack.net/solidworks-api/
   - Extensive examples and patterns

3. **Official Docs** - https://help.solidworks.com/2025/english/api/
   - Reference only (often inaccessible)

---

## 🔍 Step 1: Research New Feature

**Before writing ANY code:**

```
1. Search The CAD Coder for the feature
2. Find the VBA method name (e.g., InsertMirrorFeature2, FeatureExtrusion3)
3. Note ALL parameters and their types
4. Check if it requires selections with Mark values
5. Look for selection type enums (swSelBODYFEATURES, etc.)
```

**Key Questions:**
- Direct method or CreateDefinition approach?
- How many selections required?
- What Mark values needed?
- What are the actual parameter types?

---

## ⚙️ Step 2: Choose Implementation Approach

### **Decision Tree:**

```
Does VBA example use CreateDefinition?
├─ NO → Use Direct Method ✅ (Easier, more reliable)
│   └─ Examples: Mirror, Fillet, Chamfer, Extrude, Revolve
│
└─ YES → Use CreateDefinition ⚠️ (Complex, needs Mark values)
    └─ Examples: Patterns, Advanced features
```

---

## 🛠️ Implementation Patterns

### **Pattern A: Direct Method (Recommended)**

**Use when:** Feature has direct method like `FeatureSomething()` or `InsertSomething()`

```python
@log_tool
def create_feature(self, param1: float, param2: bool = False) -> bool:
    """
    Create [feature name]

    IMPORTANT: Select before calling:
    - [What to select and from where]

    Args:
        param1: Description
        param2: Description

    Returns:
        True if successful
    """
    try:
        doc = self.sw_app.IActiveDoc2
        if doc is None:
            raise Exception("No active document")

        model = doc

        # If NO selections needed (like basic extrude/revolve):
        feature = model.FeatureManager.SomeMethod(param1, param2, ...)

        # If feature is None, it failed
        if feature is None:
            raise Exception("Method returned None - check parameters")

        print(f"[OK] Created feature: param1={param1}")
        return True

    except Exception as e:
        print(f"[ERROR] Failed: {e}")
        return False
```

### **Pattern B: Direct Method with Mark Values (Common)**

**Use when:** Feature needs specific selections (Mirror, Hole Wizard, etc.)

```python
@log_tool
def create_feature_with_selections(self, param1: float) -> bool:
    """Feature requiring ordered selections"""
    try:
        doc = self.sw_app.IActiveDoc2
        model = doc
        sel_mgr = model.SelectionManager

        # 1. VALIDATE SELECTIONS
        sel_count = sel_mgr.GetSelectedObjectCount2(-1)
        if sel_count < 2:  # Adjust number as needed
            raise Exception(f"Need 2 selections, got {sel_count}")

        # 2. DEBUG SELECTION TYPES (CRITICAL STEP!)
        print(f"[DEBUG] Found {sel_count} selections:")
        for i in range(1, sel_count + 1):
            sel_type = sel_mgr.GetSelectedObjectType3(i, -1)
            print(f"[DEBUG] Selection {i}: type={sel_type}")

        # 3. DEFINE SELECTION TYPE ENUMS
        # NOTE: These are actual values - debug to find them!
        swSelTYPE1 = 22  # Replace with actual debugged value
        swSelTYPE2 = 4   # Replace with actual debugged value

        # 4. DETECT AND STORE SELECTIONS
        obj1_name = None
        obj1_type_str = None
        obj2_name = None
        obj2_type_str = None

        for i in range(1, sel_count + 1):
            sel_type = sel_mgr.GetSelectedObjectType3(i, -1)
            sel_obj = sel_mgr.GetSelectedObject6(i, -1)

            if sel_type == swSelTYPE1:
                obj1_name = sel_obj.Name
                obj1_type_str = "TYPENAME1"  # e.g., "BODYFEATURE", "SOLIDBODY"
                print(f"[DEBUG] Found TYPE1: '{obj1_name}'")
            elif sel_type == swSelTYPE2:
                obj2_name = sel_obj.Name
                obj2_type_str = "TYPENAME2"  # e.g., "PLANE", "EDGE"
                print(f"[DEBUG] Found TYPE2: '{obj2_name}'")

        # 5. VALIDATE REQUIRED OBJECTS
        if obj1_name is None:
            raise Exception("Missing required selection TYPE1")
        if obj2_name is None:
            raise Exception("Missing required selection TYPE2")

        # 6. CLEAR AND RESELECT WITH MARK VALUES
        model.ClearSelection2(True)

        # Mark values - check documentation for specific feature!
        # Common patterns: Feature=1, Plane=2, Bodies=256, Axis=4
        mark1 = 1  # Adjust based on feature requirements
        mark2 = 2  # Adjust based on feature requirements

        success1 = model.Extension.SelectByID2(
            obj1_name, obj1_type_str,
            0, 0, 0,      # x, y, z (usually not used)
            False,        # Append (False for first selection)
            mark1,        # Mark value (CRITICAL!)
            None, 0
        )

        success2 = model.Extension.SelectByID2(
            obj2_name, obj2_type_str,
            0, 0, 0,
            True,         # Append (True to keep previous)
            mark2,
            None, 0
        )

        if not success1 or not success2:
            raise Exception(f"Reselect failed: obj1={success1}, obj2={success2}")

        # 7. CALL FEATURE METHOD
        feature = model.FeatureManager.SomeMethod(param1, ...)

        if feature is None:
            raise Exception("Feature creation returned None")

        print(f"[OK] Created feature")
        return True

    except Exception as e:
        print(f"[ERROR] Failed: {e}")
        return False
```

### **Pattern C: CreateDefinition (Advanced)**

**Use when:** No direct method exists (patterns, complex features)

```python
@log_tool
def create_complex_feature(self, param1: float) -> bool:
    """Feature using CreateDefinition approach"""
    try:
        model = self.sw_app.IActiveDoc2

        # 1. Handle selections with Mark values (same as Pattern B)
        # ... (selection code from Pattern B)

        # 2. Create definition
        swFeatureType = 6  # Debug actual enum value
        feature_def = model.FeatureManager.CreateDefinition(swFeatureType)

        if feature_def is None:
            raise Exception("CreateDefinition returned None")

        # 3. Set properties on definition
        feature_def.Property1 = value1
        feature_def.Property2 = value2
        # ... set all required properties

        # 4. Create feature from definition
        feature = model.FeatureManager.CreateFeature(feature_def)

        if feature is None:
            raise Exception("CreateFeature returned None")

        print(f"[OK] Created feature")
        return True

    except Exception as e:
        print(f"[ERROR] Failed: {e}")
        return False
```

---

## 🐛 Debugging Methodology

### **Step 1: Find Actual Enum Values**

**ALWAYS debug selection types - don't trust documentation!**

```python
# Add this to any selection-based feature:
sel_count = sel_mgr.GetSelectedObjectCount2(-1)
print(f"[DEBUG] Found {sel_count} selections:")
for i in range(1, sel_count + 1):
    sel_type = sel_mgr.GetSelectedObjectType3(i, -1)
    sel_obj = sel_mgr.GetSelectedObject6(i, -1)
    print(f"[DEBUG] Selection {i}: type={sel_type}, name='{sel_obj.Name}'")
```

**Then use actual values:**
```python
swSelWHATEVER = 76  # Use the number you see in debug output!
```

### **Step 2: Debug Mark Values**

**If feature returns None despite correct selections:**

1. Check VBA example for Mark values
2. Common Mark patterns:
   - Features: 1
   - Faces: 128
   - Bodies: 256
   - Planes: 2
   - Axis: 4, 16
   - Direction 1: 1
   - Direction 2: 2

### **Step 3: Debug Method Calls**

```python
print(f"[DEBUG] Calling method with params: {param1}, {param2}")
feature = model.FeatureManager.SomeMethod(param1, param2)
print(f"[DEBUG] Method returned: {feature}")

if feature is None:
    # Check: selections, Mark values, parameter types, parameter order
```

---

## ⚠️ Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Method returns None | Wrong Mark values | Debug selections, check VBA example for marks |
| '_Dispatch' not callable | Using obj.Select4() | Use SelectByID2 instead |
| "No X selected" | Wrong selection type enum | Debug GetSelectedObjectType3 output |
| Feature creates incorrectly | Wrong parameter order | Check VBA example parameter order |
| Enum not found | Python COM limitation | Use actual integer values |
| 403 errors from help.solidworks.com | Site access issues | Use The CAD Coder instead |

---

## 📋 Development Checklist

**For every new feature:**

- [ ] Research on The CAD Coder
- [ ] Identify direct method or CreateDefinition
- [ ] List all parameters with types
- [ ] Identify selection requirements
- [ ] Debug actual selection type values
- [ ] Find Mark values from VBA example
- [ ] Implement following appropriate pattern
- [ ] Add debug output during development
- [ ] Test with manual user selections
- [ ] Remove debug output when working
- [ ] Document in docstring what to select

---

## 🎯 Key Principles

1. **Debug First, Code Second** - Always debug actual values
2. **Trust VBA Examples** - The CAD Coder examples work, translate carefully
3. **Mark Values Are Not Optional** - Many features fail without them
4. **SelectByID2 Is Your Friend** - Only reliable selection method in Python
5. **Test Incrementally** - Get selections working before feature creation
6. **Keep It Simple** - Use direct methods when possible
7. **Document Selection Requirements** - Future you will thank you

---

## 🚫 Never Do This

- ❌ Assume enum values from documentation
- ❌ Skip debugging selection types
- ❌ Use obj.Select4() in Python
- ❌ Forget Mark values on multi-selection features
- ❌ Mix up feature selection (type 22) vs body selection (type 76)
- ❌ Implement complex features before testing simple ones

---

## ✅ Always Do This

- ✅ Start with The CAD Coder examples
- ✅ Debug actual selection type values
- ✅ Use SelectByID2 for Mark values
- ✅ Add comprehensive error messages
- ✅ Test with real user selections
- ✅ Follow proven patterns above
- ✅ Keep debug code until feature works