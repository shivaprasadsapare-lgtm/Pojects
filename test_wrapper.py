"""
Test script to verify .NET wrapper can be loaded from Python
"""
import sys
import os

# Fix Unicode encoding on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def test_dotnet_wrapper():
    """Test loading and using the .NET SolidWorks wrapper from Python"""

    print("=" * 50)
    print("Testing .NET SolidWorks Wrapper from Python")
    print("=" * 50)

    try:
        import comtypes.client

        # The DLL path
        dll_path = r"C:\Users\ThinkPad-II\Desktop\Pojects\build_agin_to_test_it\SolidWorksWrapper\bin\Release\net8.0-windows\SolidWorksWrapper.dll"

        print("\n[1] Checking if DLL exists...")
        if not os.path.exists(dll_path):
            print(f"   DLL not found at: {dll_path}")
            return False
        print(f"   DLL found at: {dll_path}")

        # .NET 8.0 assemblies require pythonnet, not comtypes
        print("\n[2] Checking for pythonnet...")
        try:
            import clr
            print("   pythonnet is installed")
        except ImportError:
            print("   pythonnet NOT installed")
            print("   ISSUE: .NET 8.0 assemblies require pythonnet")
            print("   Install with: pip install pythonnet")
            return False

        print("\n[3] Loading .NET assembly...")
        try:
            # Add the DLL path to the search path
            sys.path.insert(0, os.path.dirname(dll_path))

            # Load the assembly
            clr.AddReference(dll_path)
            from SolidWorksWrapper import SolidWorksAPI
            print("   Successfully loaded SolidWorksAPI")

            # Try to create instance
            print("\n[4] Creating wrapper instance...")
            wrapper = SolidWorksAPI()
            print("   Instance created")

            # Check connection
            print("\n[5] Checking connection...")
            if wrapper.IsConnected:
                print("   Wrapper connected to SolidWorks")
                return True
            else:
                print("   Wrapper NOT connected (may be expected if SolidWorks not running)")
                return True

        except Exception as e:
            print(f"   Error: {e}")
            import traceback
            traceback.print_exc()
            return False

    except Exception as e:
        print(f"\nTest failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_current_python_approach():
    """Test the current Python COM approach (existing code)"""

    print("\n" + "=" * 50)
    print("Testing Current Python COM Approach")
    print("=" * 50)

    try:
        from src.services.solidworks_connection import SolidWorksConnection

        print("\n[1] Attempting to connect with current approach...")
        with SolidWorksConnection(visible=True) as sw:
            print(f"✓ Connected to SolidWorks {sw.RevisionNumber()}")

            print("\n[2] Getting active document...")
            doc = sw.IActiveDoc2
            if doc:
                print(f"✓ Got document: {doc.GetTitle()}")
            else:
                print("⚠ No active document (expected if none is open)")

        print("\n✓ Current approach working correctly")
        return True

    except Exception as e:
        print(f"✗ Current approach failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\nPart A: Testing Current Python Approach")
    current_works = test_current_python_approach()

    print("\n\nPart B: Testing .NET Wrapper via COM")
    dotnet_works = test_dotnet_wrapper()

    print("\n\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"Current Python approach: {'✓ WORKING' if current_works else '✗ NOT WORKING'}")
    print(f".NET wrapper via COM:    {'✓ WORKING' if dotnet_works else '✗ NOT WORKING'}")
    print("=" * 50)
