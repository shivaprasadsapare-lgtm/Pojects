"""
Export Service
Handles exporting documents to various formats (STEP, STL, PDF, etc.)
"""
import os
from typing import Optional
from src.constants import ExportFormat, SaveOptions


class ExportService:
    """Service for exporting SolidWorks documents"""

    def __init__(self, sw_app):
        """
        Initialize Export Service

        Args:
            sw_app: SolidWorks application object
        """
        self.sw_app = sw_app

    def export_file(self, doc, output_path: str, export_format: Optional[str] = None) -> bool:
        """
        Export document to specified format

        Args:
            doc: Document object to export
            output_path: Full output file path
            export_format: Export format (auto-detected from extension if None)

        Returns:
            True if export successful
        """
        try:
            if doc is None:
                raise Exception("Document is None")

            # Auto-detect format from file extension
            if export_format is None:
                export_format = os.path.splitext(output_path)[1].replace('.', '')

            # Get SaveAs type for this format
            save_as_type = ExportFormat.get_save_as_type(export_format)
            if save_as_type == 0:
                raise Exception(f"Unsupported export format: {export_format}")

            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)

            # Export the file
            errors = 0
            warnings = 0
            success = doc.SaveAs4(
                output_path,
                save_as_type,
                SaveOptions.SAVE_SILENT,
                errors,
                warnings
            )

            if success:
                print(f"[OK] Exported to {export_format.upper()}: {output_path}")
                return True
            else:
                raise Exception(f"Export failed (Error: {errors})")

        except Exception as e:
            print(f"[ERROR] Failed to export: {e}")
            return False

    def export_step(self, doc, output_path: str) -> bool:
        """
        Export document to STEP format

        Args:
            doc: Document object
            output_path: Output file path (.stp or .step)

        Returns:
            True if successful
        """
        if not output_path.lower().endswith(('.stp', '.step')):
            output_path += '.stp'

        return self.export_file(doc, output_path, ExportFormat.STEP)

    def export_stl(self, doc, output_path: str) -> bool:
        """
        Export document to STL format

        Args:
            doc: Document object
            output_path: Output file path (.stl)

        Returns:
            True if successful
        """
        if not output_path.lower().endswith('.stl'):
            output_path += '.stl'

        return self.export_file(doc, output_path, ExportFormat.STL)

    def export_pdf(self, doc, output_path: str) -> bool:
        """
        Export document to PDF format

        Args:
            doc: Document object
            output_path: Output file path (.pdf)

        Returns:
            True if successful
        """
        if not output_path.lower().endswith('.pdf'):
            output_path += '.pdf'

        return self.export_file(doc, output_path, ExportFormat.PDF)

    def export_iges(self, doc, output_path: str) -> bool:
        """
        Export document to IGES format

        Args:
            doc: Document object
            output_path: Output file path (.igs)

        Returns:
            True if successful
        """
        if not output_path.lower().endswith('.igs'):
            output_path += '.igs'

        return self.export_file(doc, output_path, ExportFormat.IGES)

    def export_parasolid(self, doc, output_path: str) -> bool:
        """
        Export document to Parasolid format

        Args:
            doc: Document object
            output_path: Output file path (.x_t)

        Returns:
            True if successful
        """
        if not output_path.lower().endswith('.x_t'):
            output_path += '.x_t'

        return self.export_file(doc, output_path, ExportFormat.PARASOLID)

    def export_dwg(self, doc, output_path: str) -> bool:
        """
        Export drawing to DWG format

        Args:
            doc: Drawing document object
            output_path: Output file path (.dwg)

        Returns:
            True if successful
        """
        if not output_path.lower().endswith('.dwg'):
            output_path += '.dwg'

        return self.export_file(doc, output_path, ExportFormat.DWG)

    def export_dxf(self, doc, output_path: str) -> bool:
        """
        Export drawing to DXF format

        Args:
            doc: Drawing document object
            output_path: Output file path (.dxf)

        Returns:
            True if successful
        """
        if not output_path.lower().endswith('.dxf'):
            output_path += '.dxf'

        return self.export_file(doc, output_path, ExportFormat.DXF)

    def export_image(self, doc, output_path: str, format: str = 'jpg') -> bool:
        """
        Export document view to image

        Args:
            doc: Document object
            output_path: Output file path
            format: Image format (jpg, png, tif)

        Returns:
            True if successful
        """
        valid_formats = ['jpg', 'png', 'tif']
        format = format.lower()

        if format not in valid_formats:
            print(f"[ERROR] Invalid image format. Use: {', '.join(valid_formats)}")
            return False

        if not output_path.lower().endswith(f'.{format}'):
            output_path += f'.{format}'

        return self.export_file(doc, output_path, format)
