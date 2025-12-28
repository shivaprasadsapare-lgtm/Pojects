"""
Properties Service Examples
Demonstrates how to use PropertiesService for reading and writing properties
"""
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.services.solidworks_connection import SolidWorksConnection
from src.services import DocumentService, PropertiesService


def example_get_document_info():
    """Example: Get document information"""
    print("\n" + "="*60)
    print("Example 1: Get Document Information")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        props_service = PropertiesService(sw)

        # Create a new part
        part = doc_service.create_new_part()

        # Get document info
        info = props_service.get_document_info(part)

        print("\nDocument Information:")
        for key, value in info.items():
            print(f"  {key}: {value}")

        # Close
        doc_service.close_document(part, save=False)

    print("\n[SUCCESS] Get document info example completed!")


def example_mass_properties():
    """Example: Get mass properties"""
    print("\n" + "="*60)
    print("Example 2: Get Mass Properties")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        props_service = PropertiesService(sw)

        # Note: Mass properties require actual geometry
        # This example requires an existing part with geometry

        # Create a new part (will have no geometry, so limited data)
        part = doc_service.create_new_part()

        # Get mass properties
        mass_props = props_service.get_mass_properties(part)

        if mass_props:
            print("\nMass Properties (Formatted with Auto Units):")
            print(f"  Mass: {mass_props.get('mass', {}).get('formatted', 'N/A')}")
            print(f"  Volume: {mass_props.get('volume', {}).get('formatted', 'N/A')}")
            print(f"  Surface Area: {mass_props.get('surface_area', {}).get('formatted', 'N/A')}")
            print(f"  Density: {mass_props.get('density', {}).get('formatted', 'N/A')}")

            com = mass_props.get('center_of_mass', {})
            print(f"  Center of Mass:")
            print(f"    X: {com.get('x', {}).get('formatted', 'N/A')}")
            print(f"    Y: {com.get('y', {}).get('formatted', 'N/A')}")
            print(f"    Z: {com.get('z', {}).get('formatted', 'N/A')}")

            print("\n  Raw Values (for calculations):")
            print(f"    Mass (kg): {mass_props.get('mass', {}).get('raw_kg', 'N/A')}")
            print(f"    Volume (m³): {mass_props.get('volume', {}).get('raw_m3', 'N/A')}")
            print(f"    Surface Area (m²): {mass_props.get('surface_area', {}).get('raw_m2', 'N/A')}")

        print("\n[INFO] For meaningful mass properties:")
        print("      1. Open a part with actual geometry")
        print("      2. Or use an existing part file")

        # Close
        doc_service.close_document(part, save=False)

    print("\n[SUCCESS] Mass properties example completed!")


def example_custom_properties():
    """Example: Set and get custom properties"""
    print("\n" + "="*60)
    print("Example 3: Custom Properties")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        props_service = PropertiesService(sw)

        # Create a new part
        part = doc_service.create_new_part()

        # Set custom properties
        print("\nSetting custom properties...")
        props_service.set_custom_property(part, "Author", "AI Agent")
        props_service.set_custom_property(part, "Description", "Test part created by automation")
        props_service.set_custom_property(part, "Material", "Steel")
        props_service.set_custom_property(part, "PartNumber", "12345")

        # Get all custom properties
        print("\nReading custom properties...")
        custom_props = props_service.get_custom_properties(part)

        print("\nCustom Properties:")
        for name, value in custom_props.items():
            print(f"  {name}: {value}")

        # Close
        doc_service.close_document(part, save=False)

    print("\n[SUCCESS] Custom properties example completed!")


def example_configurations():
    """Example: Get configuration information"""
    print("\n" + "="*60)
    print("Example 4: Configuration Information")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        props_service = PropertiesService(sw)

        # Create a new part
        part = doc_service.create_new_part()

        # Get configurations
        configs = props_service.get_configuration_names(part)
        print(f"\nConfigurations found: {len(configs)}")
        for config in configs:
            print(f"  - {config}")

        # Get active configuration
        active_config = props_service.get_active_configuration(part)
        if active_config:
            print(f"\nActive configuration: {active_config}")

        # Close
        doc_service.close_document(part, save=False)

    print("\n[SUCCESS] Configuration info example completed!")


def example_with_existing_file():
    """Example: Read properties from existing file"""
    print("\n" + "="*60)
    print("Example 5: Read Properties from Existing File")
    print("="*60)

    with SolidWorksConnection(visible=True) as sw:
        doc_service = DocumentService(sw)
        props_service = PropertiesService(sw)

        # Note: This example requires an existing file
        # Uncomment and modify path to test:

        # file_path = r"C:\path\to\your\file.sldprt"
        # if os.path.exists(file_path):
        #     # Open the file
        #     doc = doc_service.open_document(file_path)
        #
        #     # Get all information
        #     info = props_service.get_document_info(doc)
        #     mass_props = props_service.get_mass_properties(doc)
        #     custom_props = props_service.get_custom_properties(doc)
        #
        #     print("\nComplete Property Report:")
        #     print("-" * 60)
        #     print("Document Info:", info)
        #     print("\nMass Properties:", mass_props)
        #     print("\nCustom Properties:", custom_props)
        #
        #     # Close
        #     doc_service.close_document(doc, save=False)
        # else:
        #     print(f"[INFO] File not found: {file_path}")

        print("[INFO] To test with existing files:")
        print("      1. Create or have a SolidWorks file ready")
        print("      2. Uncomment and update the file path in this example")
        print("      3. Run again")

    print("\n[SUCCESS] Existing file properties example completed!")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Properties Service Examples")
    print("="*60)

    try:
        # Run examples
        example_get_document_info()
        example_mass_properties()
        example_custom_properties()
        example_configurations()
        example_with_existing_file()

        print("\n" + "="*60)
        print("[SUCCESS] All properties examples completed!")
        print("="*60)

    except Exception as e:
        print(f"\n[ERROR] Example failed: {e}")
        import traceback
        traceback.print_exc()
