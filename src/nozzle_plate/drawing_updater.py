from .config import NozzlePlateConfig
from dataclasses import dataclass
from typing import Optional
from comtypes.gen.SldWorks import IDrawingDoc, ITableAnnotation
from comtypes import automation


@dataclass
class DrawingMetadata:
    project_name: Optional[str] = None
    drawing_number: Optional[str] = None
    order_number: Optional[str] = None
    revision_number: Optional[str] = None
    revised_by: Optional[str] = None
    revision_description: Optional[str] = None
    drawn_by: Optional[str] = None
    revision_date: Optional[str] = None
    drawing_date: Optional[str] = None


class DrawingUpdater:
    def __init__(self, sw_app, drawing_doc):
        self.sw_app = sw_app
        # Keep IModelDoc2 for general operations (Extension, SelectionManager, etc.)
        self.drawing_doc = drawing_doc
        # Also keep IDrawingDoc interface for drawing-specific methods
        self._drawing_doc_interface: IDrawingDoc = drawing_doc.QueryInterface(IDrawingDoc)

    def _select_note_and_set_text(self, note_name: str, text: str) -> None:
        self.drawing_doc.Extension.SelectByID2(note_name, "NOTE", 0, 0, 0, False, 0, None, 0)
        sel_mgr = self.drawing_doc.SelectionManager
        note = sel_mgr.GetSelectedObject2(1)
        if note:
            note.SetText(text)

    def update_nozzle_notes(self, config: NozzlePlateConfig) -> None:
        nop1 = config.nozzle_count_passage1
        nop2 = config.nozzle_count_passage2
        nop3 = config.nozzle_count_passage3

        nob1 = nop1 - 1
        nob2 = nop2 - 1
        nob3 = nop3 - 1

        nobt = nob1 + nob2 + nob3
        nopt = nop1 + nop2 + nop3

        self._select_note_and_set_text(
            "DetailItem446@Sheet1",
            f"No. of Nozzle Blades in Chamber 1 = {nob1}"
        )
        self._select_note_and_set_text(
            "DetailItem447@Sheet1",
            f"No. of Nozzle Passages in Chamber 1 = {nop1}"
        )
        self._select_note_and_set_text(
            "DetailItem448@Sheet1",
            f"No. of Nozzle Blades in Chamber 2 = {nob2}"
        )
        self._select_note_and_set_text(
            "DetailItem449@Sheet1",
            f"No. of Nozzle Passages in Chamber 2 = {nop2}"
        )
        self._select_note_and_set_text(
            "DetailItem450@Sheet1",
            f"No. of Nozzle Blades in Chamber 3 = {nob3}"
        )
        self._select_note_and_set_text(
            "DetailItem451@Sheet1",
            f"No. of Nozzle Passages in Chamber 3 = {nop3}"
        )
        self._select_note_and_set_text(
            "DetailItem452@Sheet1",
            f"Total No. of Nozzle Blades = {nobt}"
        )
        self._select_note_and_set_text(
            "DetailItem453@Sheet1",
            f"Total No. of Nozzle Passages = {nopt}"
        )

    def update_sheet_format(self, metadata: DrawingMetadata) -> None:
        self.drawing_doc.Extension.SelectByID2("Sheet1", "SHEET", 0, 0, 0, False, 0, None, 0)
        # Use IDrawingDoc interface for drawing-specific methods
        self._drawing_doc_interface.EditTemplate()
        self.drawing_doc.EditSketch()

        if metadata.project_name:
            self._select_note_and_set_text("DetailItem58@Sheet Format1", metadata.project_name)
        if metadata.drawing_number:
            self._select_note_and_set_text("DetailItem68@Sheet Format1", metadata.drawing_number)
        if metadata.order_number:
            self._select_note_and_set_text("DetailItem66@Sheet Format1", metadata.order_number)
        if metadata.drawn_by:
            self._select_note_and_set_text("DetailItem78@Sheet Format1", metadata.drawn_by)
        if metadata.drawing_date:
            self._select_note_and_set_text("DetailItem75@Sheet Format1", metadata.drawing_date)

        # Use IDrawingDoc interface for drawing-specific methods
        self._drawing_doc_interface.EditSheet()
        self.drawing_doc.EditSketch()
        self.drawing_doc.ClearSelection2(True)

    def update_revision_table(self, metadata: DrawingMetadata) -> None:
        """Update revision table - currently skipped due to COM property limitations"""
        # TODO: Fix parameterized COM property access for table.Text[row, col]
        # The bracket notation doesn't work with comtypes for parameterized properties
        # Need to find alternative API method or use different approach
        print("[WARNING] Revision table update skipped (COM property limitation)")
        pass

    def update_drawing(self, config: NozzlePlateConfig, metadata: DrawingMetadata) -> None:
        self.update_nozzle_notes(config)
        self.update_sheet_format(metadata)
        self.update_revision_table(metadata)
        self.drawing_doc.ViewZoomtofit2()
