"""
SolidWorks API Constants
Common constants used across services
"""

# Document Types
class DocumentType:
    """SolidWorks document type constants"""
    PART = 1          # swDocPART
    ASSEMBLY = 2      # swDocASSEMBLY
    DRAWING = 3       # swDocDRAWING

    @staticmethod
    def from_extension(ext: str) -> int:
        """Get document type from file extension"""
        ext = ext.lower().replace('.', '')
        mapping = {
            'sldprt': DocumentType.PART,
            'sldasm': DocumentType.ASSEMBLY,
            'slddrw': DocumentType.DRAWING,
        }
        return mapping.get(ext, DocumentType.PART)

    @staticmethod
    def to_string(doc_type: int) -> str:
        """Convert document type to string"""
        mapping = {
            1: "Part",
            2: "Assembly",
            3: "Drawing",
        }
        return mapping.get(doc_type, "Unknown")


# Save Options
class SaveOptions:
    """Save operation options"""
    SAVE_SILENT = 1                    # swSaveAsOptions_Silent
    SAVE_COPY = 2                      # swSaveAsOptions_Copy
    SAVE_UPDATE_INACTIVE_VIEWS = 4     # swSaveAsOptions_UpdateInactiveViews
    SAVE_SILENT_NO_EXPORT = 512        # swSaveAsOptions_SilentDoNotExportFileTypes


# Export Formats
class ExportFormat:
    """Export file format constants"""
    # 3D Formats
    STEP = "stp"
    STEP_214 = "step"
    STL = "stl"
    IGES = "igs"
    PARASOLID = "x_t"
    ACIS = "sat"

    # 2D Formats
    PDF = "pdf"
    DWG = "dwg"
    DXF = "dxf"

    # Image Formats
    JPG = "jpg"
    PNG = "png"
    TIF = "tif"

    @staticmethod
    def get_save_as_type(extension: str) -> int:
        """Get SaveAs type constant for export format"""
        ext = extension.lower().replace('.', '')
        mapping = {
            'stp': 2,      # STEP AP203
            'step': 2,
            'stl': 3,      # STL
            'igs': 4,      # IGES
            'x_t': 5,      # Parasolid
            'x_b': 6,      # Parasolid Binary
            'sat': 8,      # ACIS
            'pdf': 11,     # PDF
            'dwg': 12,     # DWG
            'dxf': 13,     # DXF
            'jpg': 14,     # JPEG
            'tif': 15,     # TIFF
            'png': 16,     # PNG
        }
        return mapping.get(ext, 0)


# File Open Options
class OpenOptions:
    """Document open options"""
    SILENT = 1              # Open silently
    READ_ONLY = 2           # Open read-only
    RAPID_DRAFT = 8         # Open in rapid draft mode
    LOAD_MODEL = 32         # Load model data
    INVISIBLE = 64          # Open invisible


# Units
class Units:
    """Unit system constants"""
    IPS = 0        # Inches, Pounds, Seconds
    CGS = 1        # Centimeters, Grams, Seconds
    MMGS = 2       # Millimeters, Grams, Seconds
    MKS = 3        # Meters, Kilograms, Seconds

    @staticmethod
    def to_string(unit: int) -> str:
        """Convert unit constant to string"""
        mapping = {
            0: "IPS (Inches)",
            1: "CGS (Centimeters)",
            2: "MMGS (Millimeters)",
            3: "MKS (Meters)",
        }
        return mapping.get(unit, "Unknown")


# Custom Property Configuration Names
class CustomPropertyConfig:
    """Custom property configuration names"""
    DEFAULT = "Default"      # Default configuration
    CUSTOM = "Custom"        # Custom configuration


# Error Constants
class SWError:
    """SolidWorks error codes"""
    NO_ERROR = 0
    GENERIC_ERROR = 1
    FILE_NOT_FOUND = 2
    INVALID_FILE_TYPE = 3
    ALREADY_OPEN = 4
    ACCESS_DENIED = 5
