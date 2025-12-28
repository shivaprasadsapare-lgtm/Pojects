"""
Document Service Examples
Demonstrates how to use DocumentService for opening, closing, saving, and creating documents
"""
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.services.solidworks_connection import SolidWorksConnection
from src.services import DocumentService


def example_create_documents():
    """Example: Create new documents"""
    print("\n" + "="*60)
    print("Example 1: Create New Documents")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)

        # Create a new part
        part = doc_service.create_new_part()

        # Create a new assembly
        assembly = doc_service.create_new_assembly()

        # Note: Drawing creation requires proper templates
        # Uncomment when you have templates configured:
        # drawing = doc_service.create_new_drawing()

        # Check document count
        count = doc_service.get_document_count()
        print(f"\nTotal open documents: {count}")

        # Get active document
        active = doc_service.get_active_document()

        # Close all without saving
        doc_service.close_document(part, save=False)
        doc_service.close_document(assembly, save=False)

    print("\n[SUCCESS] Create documents example completed!")


def example_save_documents():
    """Example: Create and save documents"""
    print("\n" + "="*60)
    print("Example 2: Create and Save Documents")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)

        # Create a new part
        part = doc_service.create_new_part()

        # Save it
        save_path = os.path.join(os.getcwd(), "test_part.sldprt")
        doc_service.save_document(part, save_path)

        # Close with save
        doc_service.close_document(part, save=True)

        # Clean up test file
        if os.path.exists(save_path):
            os.remove(save_path)
            print(f"[OK] Cleaned up: {save_path}")

    print("\n[SUCCESS] Save documents example completed!")


def example_open_documents():
    """Example: Open existing documents"""
    print("\n" + "="*60)
    print("Example 3: Open Documents")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)

        # Note: This example requires an existing file
        # Uncomment and modify path to test:

        # file_path = r"C:\path\to\your\file.sldprt"
        # if os.path.exists(file_path):
        #     doc = doc_service.open_document(file_path)
        #     doc_service.close_document(doc, save=False)
        # else:
        #     print(f"[INFO] File not found: {file_path}")
        #     print("[INFO] Create a test file first or modify the path")

        print("[INFO] To test opening documents:")
        print("      1. Create a SolidWorks file")
        print("      2. Uncomment and update the file path in this example")
        print("      3. Run again")

    print("\n[SUCCESS] Open documents example completed!")


def example_get_active_document():
    """Example: Get active document information"""
    print("\n" + "="*60)
    print("Example 4: Get Active Document")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)

        # Create a part
        part = doc_service.create_new_part()

        # Get the active document
        active_doc = doc_service.get_active_document()

        if active_doc:
            print(f"Active document type: {active_doc.GetType()}")

        # Close
        doc_service.close_document(part, save=False)

    print("\n[SUCCESS] Get active document example completed!")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Document Service Examples")
    print("="*60)

    try:
        # Run examples
        example_create_documents()
        # example_save_documents()
        # example_open_documents()
        # example_get_active_document()

        print("\n" + "="*60)
        print("[SUCCESS] All document examples completed!")
        print("="*60)

    except Exception as e:
        print(f"\n[ERROR] Example failed: {e}")
        import traceback
        traceback.print_exc()
