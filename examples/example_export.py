"""
Export Service Examples
Demonstrates how to use ExportService for exporting to various formats
"""
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.services.solidworks_connection import SolidWorksConnection
from src.services import DocumentService, ExportService


def example_export_multiple_formats():
    """Example: Export a document to multiple formats"""
    print("\n" + "="*60)
    print("Example 1: Export to Multiple Formats")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        export_service = ExportService(sw)

        # Create a new part
        part = doc_service.create_new_part()

        # Create export directory
        export_dir = os.path.join(os.getcwd(), "exports")
        os.makedirs(export_dir, exist_ok=True)

        # Export to different formats
        print("\nExporting to various formats...")

        # STEP
        step_path = os.path.join(export_dir, "test_part.stp")
        export_service.export_step(part, step_path)

        # STL
        stl_path = os.path.join(export_dir, "test_part.stl")
        export_service.export_stl(part, stl_path)

        # IGES
        iges_path = os.path.join(export_dir, "test_part.igs")
        export_service.export_iges(part, iges_path)

        # Parasolid
        x_t_path = os.path.join(export_dir, "test_part.x_t")
        export_service.export_parasolid(part, x_t_path)

        # Close document
        doc_service.close_document(part, save=False)

        # List exported files
        print("\nExported files:")
        for file in os.listdir(export_dir):
            file_path = os.path.join(export_dir, file)
            size = os.path.getsize(file_path)
            print(f"  - {file} ({size:,} bytes)")

        # Clean up
        print("\nCleaning up exported files...")
        for file in os.listdir(export_dir):
            os.remove(os.path.join(export_dir, file))
        os.rmdir(export_dir)
        print("[OK] Cleanup complete")

    print("\n[SUCCESS] Export multiple formats example completed!")


def example_export_with_existing_file():
    """Example: Open and export an existing file"""
    print("\n" + "="*60)
    print("Example 2: Export Existing File")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        export_service = ExportService(sw)

        # Note: This example requires an existing file
        # Uncomment and modify path to test:

        # file_path = r"C:\path\to\your\file.sldprt"
        # if os.path.exists(file_path):
        #     # Open the file
        #     doc = doc_service.open_document(file_path)
        #
        #     # Export to STEP
        #     export_path = file_path.replace('.sldprt', '.stp')
        #     export_service.export_step(doc, export_path)
        #
        #     # Close
        #     doc_service.close_document(doc, save=False)
        #
        #     # Clean up
        #     if os.path.exists(export_path):
        #         os.remove(export_path)
        # else:
        #     print(f"[INFO] File not found: {file_path}")

        print("[INFO] To test exporting existing files:")
        print("      1. Create or have a SolidWorks file ready")
        print("      2. Uncomment and update the file path in this example")
        print("      3. Run again")

    print("\n[SUCCESS] Export existing file example completed!")


def example_export_pdf():
    """Example: Export to PDF"""
    print("\n" + "="*60)
    print("Example 3: Export to PDF")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        export_service = ExportService(sw)

        # Create a new drawing
        drawing = doc_service.create_new_drawing()

        # Export to PDF
        pdf_path = os.path.join(os.getcwd(), "test_drawing.pdf")
        export_service.export_pdf(drawing, pdf_path)

        # Close
        doc_service.close_document(drawing, save=False)

        # Check if file was created
        if os.path.exists(pdf_path):
            size = os.path.getsize(pdf_path)
            print(f"\n[OK] PDF created: {pdf_path} ({size:,} bytes)")

            # Clean up
            os.remove(pdf_path)
            print("[OK] Cleanup complete")

    print("\n[SUCCESS] Export PDF example completed!")


def example_generic_export():
    """Example: Use generic export_file method"""
    print("\n" + "="*60)
    print("Example 4: Generic Export Method")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        export_service = ExportService(sw)

        # Create a new part
        part = doc_service.create_new_part()

        # Export using generic method (auto-detects format from extension)
        export_path = os.path.join(os.getcwd(), "test_generic.stp")
        export_service.export_file(part, export_path)

        # Close
        doc_service.close_document(part, save=False)

        # Clean up
        if os.path.exists(export_path):
            os.remove(export_path)
            print("[OK] Cleanup complete")

    print("\n[SUCCESS] Generic export example completed!")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Export Service Examples")
    print("="*60)

    try:
        # Run examples
        example_export_multiple_formats()
        example_export_with_existing_file()
        example_export_pdf()
        example_generic_export()

        print("\n" + "="*60)
        print("[SUCCESS] All export examples completed!")
        print("="*60)

    except Exception as e:
        print(f"\n[ERROR] Example failed: {e}")
        import traceback
        traceback.print_exc()
