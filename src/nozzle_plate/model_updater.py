from .config import NozzlePlateConfig
from .calculator import CalculatedValues, calculate_dimensions


class ModelUpdater:
    def __init__(self, sw_app, model_doc):
        self.sw_app = sw_app
        self.model_doc = model_doc

    def _select_and_unsuppress(self, name: str, entity_type: str) -> None:
        self.model_doc.Extension.SelectByID2(name, entity_type, 0, 0, 0, False, 0, None, 0)
        self.model_doc.EditUnsuppress2()
        self.model_doc.ClearSelection2(True)

    def _select_and_suppress(self, name: str, entity_type: str) -> None:
        self.model_doc.Extension.SelectByID2(name, entity_type, 0, 0, 0, False, 0, None, 0)
        self.model_doc.EditSuppress2()
        self.model_doc.ClearSelection2(True)

    def _set_parameter(self, param_name: str, value: float) -> None:
        param = self.model_doc.Parameter(param_name)
        if param:
            param.SystemValue = value
            self.model_doc.ClearSelection2(True)

    def unsuppress_nozzles(self) -> None:
        self._select_and_unsuppress("Nozzle-1@Nozzle Plate Assembly", "COMPONENT")
        self._select_and_unsuppress("Nozzle-2@Nozzle Plate Assembly", "COMPONENT")
        self._select_and_unsuppress("Nozzle-3@Nozzle Plate Assembly", "COMPONENT")

    def update_part_dimensions(self, calc: CalculatedValues, nh: float, st: float, np: float) -> None:
        self._set_parameter("D2@Sketch1@Inner Ring.Part", calc.pitch_inner)
        self._set_parameter("D3@Sketch1@Outer Ring.Part", calc.pitch_outer)

        self._set_parameter("D3@Sketch1@Inner Shroud.Part", calc.pitch_inner)
        self._set_parameter("D1@Sketch1@Inner Shroud.Part", st)

        self._set_parameter("D3@Sketch1@Outer Shroud.Part", calc.pitch_outer)
        self._set_parameter("D1@Sketch1@Outer Shroud.Part", st)

        self._set_parameter("D1@Plane1@Nozzle.Part", calc.pitch_adjusted / 2)
        self._set_parameter("D2@Sketch3@Nozzle.Part", (calc.pitch_inner / 2) + st)
        self._set_parameter("D3@Sketch3@Nozzle.Part", (calc.pitch_outer / 2) - st)

        self._set_parameter("D1@Sketch1@Spacer.Part", calc.pitch_adjusted)
        self._set_parameter("D2@Sketch1@Spacer.Part", nh + (2 * st))

        self._set_parameter("D1@Revolve1@Spacer2.Part", calc.spacer_angle_3)
        self._set_parameter("D1@Sketch1@Spacer2.Part", calc.pitch_adjusted)
        self._set_parameter("D2@Sketch1@Spacer2.Part", nh + (2 * st))

        self._set_parameter("D1@Sketch1@Spacer3.Part", calc.pitch_adjusted)
        self._set_parameter("D1@Revolve1@Spacer3.Part", calc.spacer_angle_2)
        self._set_parameter("D2@Sketch1@Spacer3.Part", nh + (2 * st))

        self._set_parameter("D1@Sketch1@Spacer4.Part", calc.pitch_adjusted)
        self._set_parameter("D1@Revolve1@Spacer4.Part", calc.spacer_angle_1)
        self._set_parameter("D2@Sketch1@Spacer4.Part", nh + (2 * st))

        self._set_parameter("D1@Distance8", np)
        self._set_parameter("D1@Distance6", np)
        self._set_parameter("D1@Distance7", np)

    def update_pattern(self, pattern_num: int, count: int, np: float, p: float) -> None:
        pattern_name = f"LocalCirPattern{pattern_num}"
        nozzle_name = f"Nozzle-{pattern_num}@Nozzle Plate Assembly"

        if count == 1:
            self._select_and_suppress(nozzle_name, "COMPONENT")
            self._select_and_suppress(pattern_name, "COMPPATTERN")
        else:
            self._select_and_unsuppress(nozzle_name, "COMPONENT")
            self._select_and_unsuppress(pattern_name, "COMPPATTERN")
            self._set_parameter(f"D2@{pattern_name}", np * 2 / p)
            self._set_parameter(f"D1@{pattern_name}", count - 1)

    def rebuild_and_display(self) -> None:
        self.model_doc.EditRebuild3()
        self.model_doc.ShowNamedView2("*Isometric", 7)
        self.model_doc.ClearSelection2(True)

        active_view = self.model_doc.ActiveView
        if active_view:
            active_view.DisplayMode = 5
        self.model_doc.ViewZoomtofit2()

    def update_model(self, config: NozzlePlateConfig) -> None:
        calc = calculate_dimensions(config)

        nh = config.nozzle_height / 1000
        st = config.sheet_thickness / 1000
        np = config.nozzle_passage / 1000

        self.unsuppress_nozzles()
        self.update_part_dimensions(calc, nh, st, np)

        self.update_pattern(1, config.nozzle_count_passage1, np, calc.pitch_adjusted)
        self.update_pattern(2, config.nozzle_count_passage2, np, calc.pitch_adjusted)
        self.update_pattern(3, config.nozzle_count_passage3, np, calc.pitch_adjusted)

        self.rebuild_and_display()
