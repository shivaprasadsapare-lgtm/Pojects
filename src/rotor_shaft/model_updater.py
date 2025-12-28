from .config import RotorShaftConfig, StageConfig
from .calculator import calculate_td, get_blade_params


class RotorShaftModelUpdater:
    def __init__(self, sw_app, model_doc):
        self.sw_app = sw_app
        self.model_doc = model_doc

    def _set_parameter(self, param_name: str, value: float) -> None:
        param = self.model_doc.Parameter(param_name)
        if param:
            param.SystemValue = value / 1000.0
            self.model_doc.ClearSelection2(True)

    def _select_and_suppress(self, name: str, entity_type: str) -> None:
        result = self.model_doc.Extension.SelectByID2(name, entity_type, 0, 0, 0, False, 0, None, 0)
        if result:
            self.model_doc.EditSuppress2()
        self.model_doc.ClearSelection2(True)

    def _select_and_unsuppress(self, name: str, entity_type: str) -> None:
        result = self.model_doc.Extension.SelectByID2(name, entity_type, 0, 0, 0, False, 0, None, 0)
        if result:
            self.model_doc.EditUnsuppress2()
        self.model_doc.ClearSelection2(True)

    def _get_sketch_number(self, stage_index: int) -> int:
        return 101 + (stage_index * 2)

    def update_stage_dimensions(self, stage_index: int, stage: StageConfig) -> None:
        sketch_num = self._get_sketch_number(stage_index)
        sketch_even = f"Sketch{sketch_num}"
        sketch_odd = f"Sketch{sketch_num + 1}"

        td = calculate_td(stage.pcd, stage.blade_height)
        blade_params = get_blade_params(stage.blade_width)

        self._set_parameter(f"D101@{sketch_even}", stage.pcd)
        self._set_parameter(f"D102@{sketch_even}", blade_params['B1'])
        self._set_parameter(f"D103@{sketch_even}", blade_params['B1'] + 3.0)

        self._set_parameter(f"D101@{sketch_odd}", td)
        self._set_parameter(f"D102@{sketch_odd}", stage.blade_width / 2)
        self._set_parameter(f"D103@{sketch_odd}", blade_params['T1'])
        self._set_parameter(f"D104@{sketch_odd}", blade_params['T2'])
        self._set_parameter(f"D105@{sketch_odd}", blade_params['T3'])
        self._set_parameter(f"D106@{sketch_odd}", blade_params['T4'])
        self._set_parameter(f"D107@{sketch_odd}", blade_params['T5'])
        self._set_parameter(f"D108@{sketch_odd}", blade_params['T6'])

    def suppress_stage(self, stage_index: int) -> None:
        sketch_num = self._get_sketch_number(stage_index)
        sketch_even = f"Sketch{sketch_num}"
        sketch_odd = f"Sketch{sketch_num + 1}"
        self._select_and_suppress(sketch_even, "SKETCH")
        self._select_and_suppress(sketch_odd, "SKETCH")

    def unsuppress_stage(self, stage_index: int) -> None:
        sketch_num = self._get_sketch_number(stage_index)
        sketch_even = f"Sketch{sketch_num}"
        sketch_odd = f"Sketch{sketch_num + 1}"
        self._select_and_unsuppress(sketch_even, "SKETCH")
        self._select_and_unsuppress(sketch_odd, "SKETCH")

    def rebuild_and_display(self) -> None:
        self.model_doc.EditRebuild3()
        self.model_doc.ShowNamedView2("*Isometric", 7)
        self.model_doc.ClearSelection2(True)

        active_view = self.model_doc.ActiveView
        if active_view:
            active_view.DisplayMode = 5
        self.model_doc.ViewZoomtofit2()

    def update_model(self, config: RotorShaftConfig) -> None:
        for idx, stage in enumerate(config.stages):
            if stage.enabled:
                self.unsuppress_stage(idx)
                self.update_stage_dimensions(idx, stage)
            else:
                self.suppress_stage(idx)

        self.rebuild_and_display()
