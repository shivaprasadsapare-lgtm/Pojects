"""
Test SolidWorks Connection
Simple script to verify the connection to SolidWorks works correctly
"""
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.services.solidworks_connection import SolidWorksConnection, connect_to_solidworks


def test_with_context_manager():
    """Test connection using context manager (recommended)."""
    print("\n" + "="*60)
    print("Test 1: Using Context Manager (with statement)")
    print("="*60)

    try:
        with SolidWorksConnection(visible=True) as sw:
            # Get SolidWorks version info
            version = sw.RevisionNumber()
            print(f"\nSolidWorks Version: {version}")

            # Check if any documents are open
            doc_count = sw.GetDocumentCount()
            print(f"Open documents: {doc_count}")

            print("\n[SUCCESS] Context manager test passed!")

    except Exception as e:
        print(f"\n[FAILED] Context manager test failed: {e}")
        return False

    return True


def test_simple_function():
    """Test connection using simple function API."""
    print("\n" + "="*60)
    print("Test 2: Using Simple Function API")
    print("="*60)

    try:
        sw = connect_to_solidworks(visible=True)

        # Get some basic info
        version = sw.RevisionNumber()
        print(f"\nSolidWorks Version: {version}")

        print("\n[SUCCESS] Simple function test passed!")

    except Exception as e:
        print(f"\n[FAILED] Simple function test failed: {e}")
        return False

    return True


def test_manual_connection():
    """Test manual connection and disconnection."""
    print("\n" + "="*60)
    print("Test 3: Manual Connection/Disconnection")
    print("="*60)

    conn = SolidWorksConnection(visible=True)

    try:
        # Connect
        sw = conn.connect()
        print(f"Connection status: {conn.is_connected}")

        # Use the connection
        version = sw.RevisionNumber()
        print(f"SolidWorks Version: {version}")

        # Disconnect
        conn.disconnect()
        print(f"Connection status after disconnect: {conn.is_connected}")

        print("\n[SUCCESS] Manual connection test passed!")

    except Exception as e:
        print(f"\n[FAILED] Manual connection test failed: {e}")
        conn.disconnect()
        return False

    return True


if __name__ == "__main__":
    print("\n" + "="*60)
    print("SolidWorks Connection Test Suite")
    print("="*60)

    results = []

    # Run tests
    results.append(("Context Manager", test_with_context_manager()))
    results.append(("Simple Function", test_simple_function()))
    results.append(("Manual Connection", test_manual_connection()))

    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)

    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} {test_name}")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    print(f"\nResults: {passed}/{total} tests passed")

    if passed == total:
        print("\n[SUCCESS] All tests passed!")
        sys.exit(0)
    else:
        print("\n[WARNING] Some tests failed")
        sys.exit(1)
