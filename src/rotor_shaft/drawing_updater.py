from .config import RotorShaftConfig
from dataclasses import dataclass
from typing import Optional
from comtypes.gen.SldWorks import IDrawingDoc


@dataclass
class DrawingMetadata:
    project_name: Optional[str] = None
    drawing_number: Optional[str] = None
    order_number: Optional[str] = None
    drawn_by: Optional[str] = None
    drawing_date: Optional[str] = None
    revision: Optional[str] = None


STAGE_DIMENSIONS_C = {
    2: {
        'dimensions': ['RD6', 'RD7', 'RD143', 'RD144', 'RD166', 'RD165'],
        'views': ['Drawing View30'],
        'view_name': 'Drawing View1'
    },
    3: {
        'dimensions': ['RD7', 'RD8', 'RD145', 'RD146', 'RD168', 'RD167'],
        'views': [],
        'view_name': 'Drawing View1'
    },
    4: {
        'dimensions': ['RD8', 'RD9', 'RD149', 'RD150', 'RD170', 'RD169'],
        'views': [],
        'view_name': 'Drawing View1'
    },
    5: {
        'dimensions': ['RD9', 'RD10', 'RD147', 'RD148', 'RD172', 'RD171'],
        'views': [],
        'view_name': 'Drawing View1'
    },
    6: {
        'dimensions': ['RD10', 'RD11', 'RD151', 'RD152', 'RD174', 'RD173'],
        'views': [],
        'view_name': 'Drawing View1'
    },
    7: {
        'dimensions': ['RD11', 'RD197', 'RD153', 'RD154', 'RD176', 'RD175'],
        'views': [],
        'view_name': 'Drawing View1'
    },
    8: {
        'dimensions': ['RD197', 'RD198', 'RD191', 'RD192', 'RD196', 'RD195', 'RD194', 'RD193'],
        'views': [],
        'view_name': 'Drawing View1'
    },
    9: {
        'dimensions': ['RD198', 'RD13', 'RD155', 'RD156', 'RD178', 'RD177'],
        'views': [],
        'view_name': 'Drawing View1'
    },
    10: {
        'dimensions': ['RD13', 'RD14', 'RD157', 'RD158', 'RD180', 'RD179'],
        'views': [],
        'view_name': 'Drawing View1'
    }
}


class RotorShaftDrawingUpdater:
    def __init__(self, sw_app, drawing_doc):
        self.sw_app = sw_app
        self.drawing_doc = drawing_doc
        self._drawing_doc_interface: IDrawingDoc = drawing_doc.QueryInterface(IDrawingDoc)

    def _get_sketch_number(self, stage_index: int) -> int:
        return 101 + (stage_index * 2)

    def _select_and_show(self, name: str, entity_type: str) -> None:
        result = self.drawing_doc.Extension.SelectByID2(name, entity_type, 0, 0, 0, False, 0, None, 0)
        if result:
            self.drawing_doc.BlankRefGeom = False
        self.drawing_doc.ClearSelection2(True)

    def _select_and_hide(self, name: str, entity_type: str) -> None:
        result = self.drawing_doc.Extension.SelectByID2(name, entity_type, 0, 0, 0, False, 0, None, 0)
        if result:
            self.drawing_doc.BlankRefGeom = True
        self.drawing_doc.ClearSelection2(True)

    def _hide_dimension(self, dim_name: str, view_name: str = "Drawing View1") -> None:
        full_name = f"{dim_name}@{view_name}"
        result = self.drawing_doc.Extension.SelectByID2(full_name, "DIMENSION", 0, 0, 0, False, 0, None, 0)
        if result:
            self.drawing_doc.HideDimension()
        self.drawing_doc.ClearSelection2(True)

    def _suppress_view(self, view_name: str) -> None:
        result = self.drawing_doc.Extension.SelectByID2(view_name, "DRAWINGVIEW", 0, 0, 0, False, 0, None, 0)
        if result:
            self.drawing_doc.EditSuppress2()
        self.drawing_doc.ClearSelection2(True)

    def _select_note_and_set_text(self, note_name: str, text: str) -> None:
        self.drawing_doc.Extension.SelectByID2(note_name, "NOTE", 0, 0, 0, False, 0, None, 0)
        sel_mgr = self.drawing_doc.SelectionManager
        note = sel_mgr.GetSelectedObject2(1)
        if note:
            note.SetText(text)
        self.drawing_doc.ClearSelection2(True)

    def update_stage_visibility(self, config: RotorShaftConfig) -> None:
        for idx, stage in enumerate(config.stages):
            stage_num = idx + 1

            if stage_num not in STAGE_DIMENSIONS_C:
                continue

            stage_elements = STAGE_DIMENSIONS_C[stage_num]
            view_name = stage_elements['view_name']

            if not stage.enabled:
                for dim in stage_elements['dimensions']:
                    self._hide_dimension(dim, view_name)

                for view in stage_elements['views']:
                    self._suppress_view(view)

    def update_sheet_format(self, metadata: DrawingMetadata) -> None:
        self.drawing_doc.Extension.SelectByID2("Sheet1", "SHEET", 0, 0, 0, False, 0, None, 0)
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
        if metadata.revision:
            self._select_note_and_set_text("DetailItem80@Sheet Format1", metadata.revision)

        self._drawing_doc_interface.EditSheet()
        self.drawing_doc.EditSketch()
        self.drawing_doc.ClearSelection2(True)

    def update_drawing(self, config: RotorShaftConfig, metadata: Optional[DrawingMetadata] = None) -> None:
        self.update_stage_visibility(config)
        if metadata:
            self.update_sheet_format(metadata)
        self.drawing_doc.ViewZoomtofit2()
