import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

sys.path.append(str(Path(__file__).parent.parent))

from src.services.solidworks_connection import SolidWorksConnection
from .config import RotorShaftConfig
from .model_updater import RotorShaftModelUpdater
from .drawing_updater import RotorShaftDrawingUpdater, DrawingMetadata
from src.services import DocumentService


class Exporter:
    def __init__(self, sw_app, document):
        self.sw_app = sw_app
        self.document = document

    def save_document(self) -> bool:
        try:
            status = self.document.Save3(0, 0, 0)
            return status
        except Exception as e:
            print(f"Save failed: {e}")
            return False

    def export_pdf(self, output_path: str) -> bool:
        try:
            status = self.document.SaveAs3(output_path, 0, 0)
            return status == 0
        except Exception as e:
            print(f"PDF export failed: {e}")
            return False

    def export_dwg(self, output_path: str) -> bool:
        try:
            status = self.document.SaveAs3(output_path, 0, 0)
            return status == 0
        except Exception as e:
            print(f"DWG export failed: {e}")
            return False


class RotorShaftAPI:
    def __init__(self, config: RotorShaftConfig, sw_connection: Optional[SolidWorksConnection] = None):
        self.config = config
        self._sw_connection = sw_connection
        self._owns_connection = sw_connection is None

    @classmethod
    def from_json(cls, json_path: str, sw_connection: Optional[SolidWorksConnection] = None):
        config = RotorShaftConfig.from_json(json_path)
        return cls(config, sw_connection)

    @classmethod
    def from_dict(cls, data: dict, sw_connection: Optional[SolidWorksConnection] = None):
        config = RotorShaftConfig.from_dict(data)
        return cls(config, sw_connection)

    def _get_sw_app(self):
        if self._sw_connection:
            return self._sw_connection.__enter__()
        return SolidWorksConnection(visible=True).__enter__()

    def _open_file(self, file_path: str) -> bool:
        try:
            if sys.platform.startswith("win"):
                os.startfile(file_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", file_path], check=True)
            else:
                subprocess.run(["xdg-open", file_path], check=True)
            return True
        except Exception as exc:
            print(f"[WARNING] Failed to open file {file_path}: {exc}")
            return False

    def update_model(self, assembly_path: Optional[str] = None, open_after: bool = False) -> bool:
        path = assembly_path or self.config.assembly_path
        if not path:
            raise ValueError("Assembly path must be provided")

        valid, error = self.config.validate()
        if not valid:
            raise ValueError(f"Configuration validation failed: {error}")

        sw_app = self._get_sw_app()

        doc_service = DocumentService(sw_app)
        model_doc = doc_service.open_document(path, doc_type=1)

        if not model_doc:
            raise RuntimeError(f"Failed to open part: {path}")

        try:
            model_doc.Extension.SelectByID2("FINAL", "CONFIGURATIONS", 0, 0, 0, False, 0, None, 0)
            model_doc.ShowConfiguration2("FINAL")

            updater = RotorShaftModelUpdater(sw_app, model_doc)
            updater.update_model(self.config)

            output_path = path.replace("INPUT FILES", "OUTPUT FILES")
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            errors, warnings = 0, 0
            model_doc.SaveAs3(output_path, 0, 2)

            if open_after:
                sw_app.CloseAllDocuments(True)
                model_doc = doc_service.open_document(output_path, doc_type=1)
                doc_service.activate_document(model_doc)

            return True
        finally:
            if not open_after and self._owns_connection:
                try:
                    sw_app.CloseDoc(Path(path).name)
                except Exception as exc:
                    print(f"[WARNING] Failed to close model document: {exc}")

    def update_drawing(
        self,
        drawing_path: Optional[str] = None,
        metadata: Optional[DrawingMetadata] = None,
        open_after: bool = False
    ) -> bool:
        path = drawing_path or self.config.drawing_path
        if not path:
            raise ValueError("Drawing path must be provided")

        sw_app = self._get_sw_app()

        doc_service = DocumentService(sw_app)
        drawing_doc = doc_service.open_document(path, doc_type=3)
        if not drawing_doc:
            raise RuntimeError(f"Failed to open drawing: {path}")

        try:
            updater = RotorShaftDrawingUpdater(sw_app, drawing_doc)
            updater.update_drawing(self.config, metadata)

            output_path = path.replace("INPUT FILES", "OUTPUT FILES")
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            errors, warnings = 0, 0
            drawing_doc.SaveAs3(output_path, 0, 2)

            if open_after:
                sw_app.CloseAllDocuments(True)
                drawing_doc = doc_service.open_document(output_path, doc_type=3)
                doc_service.activate_document(drawing_doc)
            return True
        finally:
            if not open_after and self._owns_connection:
                try:
                    sw_app.CloseDoc(Path(path).name)
                except Exception as exc:
                    print(f"[WARNING] Failed to close drawing document: {exc}")

    def export(
        self,
        drawing_path: Optional[str] = None,
        pdf: bool = False,
        dwg: bool = False,
        pdf_path: Optional[str] = None,
        dwg_path: Optional[str] = None,
        open_pdf: bool = False,
        open_dwg: bool = False,
        keep_document_open: bool = False
    ) -> dict:
        path = drawing_path or self.config.drawing_path
        if not path:
            raise ValueError("Drawing path must be provided")

        # Check if OUTPUT drawing file exists before attempting export
        from pathlib import Path as PathLib
        if not PathLib(path).exists():
            raise FileNotFoundError(
                f"Drawing file not found: {path}\n"
                f"Please run 'update_drawing' first to generate the OUTPUT drawing file."
            )

        sw_app = self._get_sw_app()

        doc_service = DocumentService(sw_app)
        drawing_doc = doc_service.open_document(path, doc_type=3)
        if not drawing_doc:
            raise RuntimeError(f"Failed to open drawing: {path}")

        results = {}
        try:
            exporter = Exporter(sw_app, drawing_doc)

            if pdf:
                pdf_output = pdf_path or str(Path(path).with_suffix('.PDF'))
                results['pdf'] = exporter.export_pdf(pdf_output)
                if results['pdf']:
                    results['pdf_path'] = pdf_output
                    if open_pdf:
                        results['pdf_opened'] = self._open_file(pdf_output)

            if dwg:
                dwg_output = dwg_path or str(Path(path).with_suffix('.dwg'))
                results['dwg'] = exporter.export_dwg(dwg_output)
                if results['dwg']:
                    results['dwg_path'] = dwg_output
                    if open_dwg:
                        results['dwg_opened'] = self._open_file(dwg_output)

            return results
        finally:
            if not keep_document_open and self._owns_connection:
                try:
                    sw_app.CloseDoc(Path(path).name)
                except Exception as exc:
                    print(f"[WARNING] Failed to close drawing document after export: {exc}")

    def run_full_workflow(
        self,
        assembly_path: Optional[str] = None,
        drawing_path: Optional[str] = None,
        metadata: Optional[DrawingMetadata] = None,
        update_model: bool = True,
        update_drawing: bool = True,
        export_pdf: bool = False,
        export_dwg: bool = False,
        open_model: bool = False,
        open_drawing: bool = False,
        open_pdf: bool = False,
        open_dwg: bool = False
    ) -> dict:
        asm_path = assembly_path or self.config.assembly_path
        drw_path = drawing_path or self.config.drawing_path

        results = {
            'model_updated': False,
            'drawing_updated': False,
            'exports': {},
            'opened': {
                'model': False,
                'drawing': False,
                'pdf': False,
                'dwg': False
            }
        }

        if update_model:
            results['model_updated'] = self.update_model(asm_path, open_after=open_model)
            if open_model and results['model_updated']:
                results['opened']['model'] = True

        if update_drawing:
            results['drawing_updated'] = self.update_drawing(drw_path, metadata, open_after=open_drawing)
            if open_drawing and results['drawing_updated']:
                results['opened']['drawing'] = True

        pdf_requested = export_pdf or open_pdf
        dwg_requested = export_dwg or open_dwg

        if pdf_requested or dwg_requested:
            drw_output_path = drw_path.replace("INPUT FILES", "OUTPUT FILES")
            exports = self.export(
                drw_output_path,
                pdf_requested,
                dwg_requested,
                open_pdf=open_pdf,
                open_dwg=open_dwg,
                keep_document_open=open_drawing
            )
            results['exports'] = exports
            if open_pdf and exports.get('pdf') and exports.get('pdf_opened'):
                results['opened']['pdf'] = True
            if open_dwg and exports.get('dwg') and exports.get('dwg_opened'):
                results['opened']['dwg'] = True

        return results
