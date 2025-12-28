"""
Generate type library wrappers for SolidWorks 2025
Run this once to create the Python wrappers for early binding
"""
import comtypes.client
import os

print("Generating SolidWorks type library wrappers...")
print("This may take a minute on first run...\n")

# Common paths for SolidWorks type libraries
SW_PATHS = [
    r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\sldworks.tlb",
    r"C:\Program Files\SolidWorks Corp\SolidWorks\sldworks.tlb",
]

CONST_PATHS = [
    r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\swconst.tlb",
    r"C:\Program Files\SolidWorks Corp\SolidWorks\swconst.tlb",
]

try:
    # Try to connect to running instance or use ProgID
    print("Method 1: Trying to connect via ProgID...")
    try:
        sw_app = comtypes.client.CreateObject("SldWorks.Application")
        print("   [OK] Connected to SolidWorks")

        # This will generate the type library
        print("1. Generating SldWorks type library...")
        comtypes.client.GetModule(sw_app._oleobj_)
        print("   [OK] SldWorks type library generated")

        sw_app = None  # Release

    except Exception as e:
        print(f"   [FAILED] {e}")
        print("\nMethod 2: Trying direct type library paths...")

        # Try direct paths
        found = False
        for path in SW_PATHS:
            if os.path.exists(path):
                print(f"   Found: {path}")
                comtypes.client.GetModule(path)
                print("   [OK] SldWorks type library generated")
                found = True
                break

        if not found:
            raise Exception("Could not find SolidWorks type library files")

    # Generate constants type library
    print("2. Generating SwConst type library...")
    const_found = False
    for path in CONST_PATHS:
        if os.path.exists(path):
            print(f"   Found: {path}")
            comtypes.client.GetModule(path)
            print("   [OK] SwConst type library generated")
            const_found = True
            break

    if not const_found:
        print("   [WARNING] SwConst type library not found (optional)")

    print("\n[SUCCESS] Type library generation completed!")
    print("\nGenerated wrappers are cached in:")
    print(f"  {comtypes.client._code_cache._find_gen_dir()}")

except Exception as e:
    print(f"\n[ERROR] Error generating type libraries: {e}")
    print("\nTroubleshooting:")
    print("  1. Make sure SolidWorks 2025 is installed")
    print("  2. Try launching SolidWorks first, then run this script")
    print("  3. Verify the installation path")
    print("  4. Try running as administrator if needed")
