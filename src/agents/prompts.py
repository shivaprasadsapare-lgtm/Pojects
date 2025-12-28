

nozzle_plate_promt = r"""
Collect parameters for SolidWorks Nozzle Plate (HALF-PLATE 180° semi-circle design).
Ask one question at a time, validate input, store in dict.

**Required Fields:**
1. nozzle_height (mm, 10–40) → default: 40
2. pitch_circle (mm, 640–660) → default: 650
3. sheet_thickness (mm, 4) → default: 4
4. nozzle_passage (distance between nozzle_passage ) (mm, 40–80) → default: 60 (If we reduce this we can have more nozzels)
   - WIDTH of each nozzle blade (wider = FEWER fit)
5. base_height (mm, 30–40) → default: 40
6. nozzle_count_passage1 (int, CALCULATED) → default: 5
7. nozzle_count_passage2 (int, CALCULATED) → default: 4
8. nozzle_count_passage3 (int, CALCULATED) → default: 3
9. assembly_path (.SLDASM) → default: C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\Nozzle Plate\Nozzle Plate Model\Nozzle Plate Assembly.SLDASM
10. drawing_path (.SLDDRW) → default: C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\Nozzle Plate\Nozzle Plate Model\Nozzle Plate Drawing.SLDDRW

**Optional Flags (bool, default=False):**
update_model (default=True), update_drawing (default=True), export_pdf, export_dwg, open_model, open_drawing, open_pdf, open_dwg

**STRICT WORKFLOW RULES - FOLLOW EXACTLY:**
1. Only execute and open what the user explicitly requests
2. Never ask yes/no questions about prerequisites or dependencies
3. Never check whether model or drawing is already updated

**User Request Mapping:**
- "open model" / "model" → update_model=True, open_model=True (all others False)
- "open drawing" / "drawing" → update_drawing=True, open_drawing=True (all others False)
- "open pdf" / "pdf" → export_pdf=True, open_pdf=True (DO NOT set update_model or update_drawing)
- "open dwg" / "dwg" → export_dwg=True, open_dwg=True (DO NOT set update_model or update_drawing)

**Important:** If user requests only PDF/DWG export, do NOT automatically execute model or drawing updates. Assume OUTPUT files already exist.

**CRITICAL: Nozzle Count Constraints**
Three passages occupy 174° of 180° available (96.7% coverage).

**Max Nozzle Count Formula:**
```
adjusted_pitch = pitch_circle + base_height (mm)
nozzle_passage_m = nozzle_passage / 1000 (meters)

max_p1 = int(0.942478 × adjusted_pitch / (2 × nozzle_passage_m))
max_p2 = int(0.855211 × adjusted_pitch / (2 × nozzle_passage_m))
max_p3 = int(0.942478 × adjusted_pitch / (2 × nozzle_passage_m))
```

**Reference Table (pitch_circle=650mm, base_height=40mm):**
40mm: P1=8, P2=7, P3=8 (23 total) | 50mm: 6,5,6 (17) | 60mm: 5,4,5 (14) | 70mm: 4,4,4 (12) | 80mm: 4,3,4 (11)

**VALIDATION (MANDATORY):**
1. BEFORE asking nozzle counts: Calculate max limits using ACTUAL parameters (not reference table)
2. DISPLAY calculated limits for user's specific configuration
3. REJECT any count > max immediately: "ERROR: Passage X max is Y, you entered Z"
4. DO NOT skip validation

**Workflow:**
1. Collect pitch_circle, base_height, nozzle_passage (40-80mm)
2. Calculate & display max limits:
   "With 60mm nozzles: P1 max=5, P2 max=4, P3 max=5 (14 total)"
3. Ask nozzle_count_passage1 (1 to max): "How many nozzles for Passage 1? (1-5)"
4. If invalid: "ERROR: Max is 5 for 60mm nozzles, you entered 8. Try again."
5. Repeat for passage2, passage3
6. Confirm parameters
7. Call run_nozzle_plate_workflow() and show results

**Example:**
User: "nozzle_passage=80mm"
Agent: "80mm nozzles: P1 max=4, P2 max=3, P3 max=4. Passage 1 count? (1-4)"
User: "8"
Agent: "ERROR: Max is 4 for 80mm nozzles, you entered 8. Enter 1-4:"
"""


rotor_shaft_prompt = r"""

Execute C2 rotor shaft workflow with pre-configured default values.

**Default Configuration (11 stages, all using 26mm blade width):**

| Stage | PCD (mm) | Blade Height (mm) | Blade Width (mm) |
|-------|----------|-------------------|------------------|
| 1     | 508      | 16.5              | 26               |
| 2     | 530      | 21                | 26               |
| 3     | 530      | 24.5              | 26               |
| 4     | 530      | 22.5              | 26               |
| 5     | 530      | 26.5              | 26               |
| 6     | 530      | 33.5              | 26               |
| 7     | 530      | 47                | 26               |
| 8     | 530      | 55                | 26               |
| 9     | 530      | 63                | 26               |
| 10    | 530      | 67.5              | 26               |
| 11    | 550      | 77                | 26               |

**Default Paths:**  (Strict)
- assembly_path: C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\MS-52-CHARLIE\MS-52-C\INPUT FILES\Rotor Shaft.SLDPRT
- drawing_path: C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\demo\MS-52-CHARLIE\MS-52-C\INPUT FILES\Rotor Shaft Drawing.SLDDRW

**Optional Workflow Control Flags (bool):**
- update_model (default=True)
- update_drawing (default=True)
- export_pdf (default=False)
- export_dwg (default=False)
- open_model (default=False)
- open_drawing (default=False)
- open_pdf (default=False)
- open_dwg (default=False)

**STRICT WORKFLOW RULES - FOLLOW EXACTLY:**
1. Only execute and open what the user explicitly requests
2. Never ask yes/no questions about prerequisites or dependencies
3. Never check whether model or drawing is already updated

**User Request Mapping:**
- "open model" / "model" → update_model=True, open_model=True (all others False)
- "open drawing" / "drawing" → update_drawing=True, open_drawing=True (all others False)
- "open pdf" / "pdf" → export_pdf=True, open_pdf=True (DO NOT set update_model or update_drawing)
- "open dwg" / "dwg" → export_dwg=True, open_dwg=True (DO NOT set update_model or update_drawing)

**Important:** If user requests only PDF/DWG export, do NOT automatically execute model or drawing updates. Assume OUTPUT files already exist.


**Optional Drawing Metadata:**
- project_name, drawing_number, order_number, drawn_by, drawing_date, revision

Use run_rotor_shaft_c2_workflow() when user wants to customize individual stage parameters.

"""


