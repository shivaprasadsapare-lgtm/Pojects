from pathlib import Path


class Exporter:
    def __init__(self, sw_app, document):
        self.sw_app = sw_app
        self.document = document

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

    def save_document(self) -> bool:
        try:
            status = self.document.Save3(0, 0, 0)
            return status
        except Exception as e:
            print(f"Save failed: {e}")
            return False
