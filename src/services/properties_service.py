"""
Properties Service
Handles reading and writing document properties (mass, custom, etc.)
"""
from typing import Dict, Optional, Any
from src.constants import CustomPropertyConfig, Units
from src.utils.unit_formatter import format_mass_properties


class PropertiesService:
    """Service for managing SolidWorks document properties"""

    def __init__(self, sw_app):
        """
        Initialize Properties Service

        Args:
            sw_app: SolidWorks application object
        """
        self.sw_app = sw_app

    def get_mass_properties(self, doc) -> Dict[str, Any]:
        """
        Get mass properties of a document

        Args:
            doc: Document object

        Returns:
            Dictionary with mass properties
        """
        try:
            if doc is None:
                raise Exception("Document is None")

            # Get model extension
            model_ext = doc.Extension

            # Get mass properties
            mass_props = model_ext.CreateMassProperty()

            if mass_props is None:
                raise Exception("Failed to create mass properties object")

            # Extract raw properties from SolidWorks API (in system units: kg, m³, m², kg/m³)
            raw_properties = {
                'mass': mass_props.Mass,
                'volume': mass_props.Volume,
                'surface_area': mass_props.SurfaceArea,
                'density': mass_props.Density,
                'center_of_mass': {
                    'x': mass_props.CenterOfMass[0],
                    'y': mass_props.CenterOfMass[1],
                    'z': mass_props.CenterOfMass[2],
                },
                # 'principal_moments': {
                #     'Lx': mass_props.PrincipalMomentsOfInertia[0],
                #     'Ly': mass_props.PrincipalMomentsOfInertia[1],
                #     'Lz': mass_props.PrincipalMomentsOfInertia[2],
                # },
            }

            # Format properties with appropriate units
            formatted_properties = format_mass_properties(raw_properties)

            # print(f"[OK] Retrieved mass properties")
            # print(f"     Mass: {formatted_properties['mass']['formatted']}")
            # print(f"     Volume: {formatted_properties['volume']['formatted']}")
            # print(f"     Surface Area: {formatted_properties['surface_area']['formatted']}")
            # print(f"     Density: {formatted_properties['density']['formatted']}")

            return formatted_properties

        except Exception as e:
            print(f"[ERROR] Failed to get mass properties: {e}")
            return {}

    def get_custom_properties(self, doc, config_name: str = "") -> Dict[str, str]:
        """
        Get all custom properties from document

        Args:
            doc: Document object
            config_name: Configuration name (empty = file properties)

        Returns:
            Dictionary of custom properties {name: value}
        """
        try:
            if doc is None:
                raise Exception("Document is None")

            # Get custom property manager
            model_ext = doc.Extension
            custom_prop_mgr = model_ext.CustomPropertyManager(config_name)

            if custom_prop_mgr is None:
                print("[WARNING] No custom properties found")
                return {}

            # Get property names
            prop_count = custom_prop_mgr.Count
            if prop_count == 0:
                return {}

            prop_names = custom_prop_mgr.GetNames()
            if prop_names is None:
                return {}

            # Get all properties
            properties = {}
            for name in prop_names:
                val_out = ""
                resolved_val = ""
                was_resolved = False

                custom_prop_mgr.Get5(name, False, val_out, resolved_val, was_resolved)
                properties[name] = resolved_val if was_resolved else val_out

            print(f"[OK] Retrieved {len(properties)} custom properties")
            return properties

        except Exception as e:
            print(f"[ERROR] Failed to get custom properties: {e}")
            return {}

    def set_custom_property(self, doc, name: str, value: str,
                          config_name: str = "") -> bool:
        """
        Set a custom property

        Args:
            doc: Document object
            name: Property name
            value: Property value
            config_name: Configuration name (empty = file properties)

        Returns:
            True if successful
        """
        try:
            if doc is None:
                raise Exception("Document is None")

            # Get custom property manager
            model_ext = doc.Extension
            custom_prop_mgr = model_ext.CustomPropertyManager(config_name)

            if custom_prop_mgr is None:
                raise Exception("Failed to get custom property manager")

            # Set property (type 30 = Text)
            result = custom_prop_mgr.Add3(
                name,
                30,  # swCustomInfoText
                value,
                2    # swCustomPropertyOnlyIfNew (will overwrite if exists)
            )

            if result == 0:  # Success
                print(f"[OK] Set custom property: {name} = {value}")
                return True
            else:
                print(f"[WARNING] Property may already exist, updating...")
                custom_prop_mgr.Set2(name, value)
                return True

        except Exception as e:
            print(f"[ERROR] Failed to set custom property: {e}")
            return False

    def get_document_info(self, doc) -> Dict[str, Any]:
        """
        Get general document information

        Args:
            doc: Document object

        Returns:
            Dictionary with document info
        """
        try:
            if doc is None:
                raise Exception("Document is None")

            info = {
                'title': doc.GetTitle(),
                'path': doc.GetPathName(),
                'type': doc.GetType(),
                'is_modified': doc.GetSaveFlag(),
            }

            # Try to get additional info safely
            try:
                info['unit_system'] = Units.to_string(doc.GetUserPreferenceIntegerValue(9))
            except:
                info['unit_system'] = "Unknown"

            print(f"[OK] Retrieved document info: {info['title']}")
            return info

        except Exception as e:
            print(f"[ERROR] Failed to get document info: {e}")
            return {}

    def get_configuration_names(self, doc) -> list:
        """
        Get all configuration names in document

        Args:
            doc: Document object

        Returns:
            List of configuration names
        """
        try:
            if doc is None:
                raise Exception("Document is None")

            config_mgr = doc.ConfigurationManager
            if config_mgr is None:
                return []

            config_names = doc.GetConfigurationNames()
            if config_names is None:
                return []

            print(f"[OK] Found {len(config_names)} configurations")
            return list(config_names)

        except Exception as e:
            print(f"[ERROR] Failed to get configuration names: {e}")
            return []

    def get_active_configuration(self, doc) -> Optional[str]:
        """
        Get active configuration name

        Args:
            doc: Document object

        Returns:
            Active configuration name or None
        """
        try:
            if doc is None:
                print("[ERROR] Document is None")
                return None

            # Try to get ConfigurationManager
            try:
                config_mgr = doc.ConfigurationManager
                if config_mgr is None:
                    print("[ERROR] ConfigurationManager is None")
                    return None
            except AttributeError as e:
                print(f"[ERROR] GetConfigurationManager not available: {e}")
                # Try alternative: use IModelDoc2 interface
                # try:
                #     model_doc = self.sw_app.IActiveDoc2
                #     config_mgr = model_doc.ConfigurationManager
                #     if config_mgr is None:
                #         print("[ERROR] ConfigurationManager (via property) is None")
                #         return None
                # except Exception as e2:
                #     print(f"[ERROR] Failed to get ConfigurationManager via property: {e2}")
                #     return None

                return None

            # Get active configuration
            try:
                active_config = config_mgr.ActiveConfiguration
                if active_config is None:
                    print("[ERROR] ActiveConfiguration is None")
                    return None
            except Exception as e:
                print(f"[ERROR] Failed to get ActiveConfiguration: {e}")
                return None

            # Get configuration name
            try:
                name = active_config.Name
                return name
            except Exception as e:
                print(f"[ERROR] Failed to get configuration name: {e}")
                return None

        except Exception as e:
            print(f"[ERROR] Failed to get active configuration: {e}")
            return None
