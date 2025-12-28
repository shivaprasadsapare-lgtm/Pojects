from dataclasses import dataclass, asdict
from typing import Optional
import json
from pathlib import Path


@dataclass
class NozzlePlateConfig:
    nozzle_height: float
    pitch_circle: float
    sheet_thickness: float
    nozzle_passage: float
    base_height: float
    nozzle_count_passage1: int
    nozzle_count_passage2: int
    nozzle_count_passage3: int
    arc_angle: Optional[float] = None
    arc_nozzle_count: Optional[int] = None
    td_dimension: Optional[float] = None

    assembly_path: Optional[str] = None
    drawing_path: Optional[str] = None

    # New parameters for dynamic arc distribution
    use_legacy_mode: bool = True  # True = use old hardcoded arcs, False = dynamic distribution
    plate_type: str = "half"  # "half" = 180° half-plate (default), "full" = 360° full-plate
    min_spacer_angle: float = 0.1  # Minimum gap between nozzles within chamber (radians)
    gap_between_passages: float = 0.2  # Gap between chambers (radians)
    distribution_mode: str = "even"  # "even" = equal extra space, "proportional" = scale by size

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, path: str) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2))

    @classmethod
    def from_dict(cls, data: dict) -> 'NozzlePlateConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    @classmethod
    def from_json(cls, path: str) -> 'NozzlePlateConfig':
        data = json.loads(Path(path).read_text())
        return cls.from_dict(data)

    def validate(self) -> tuple[bool, Optional[str]]:
        import math

        if self.nozzle_count_passage1 <= 0:
            return False, "Nozzle Passage 1 count must be greater than 0"
        if self.nozzle_count_passage2 <= 0:
            return False, "Nozzle Passage 2 count must be greater than 0"
        if self.nozzle_count_passage3 <= 0:
            return False, "Nozzle Passage 3 count must be greater than 0"

        p_adjusted = (self.pitch_circle + self.base_height)
        np_val = self.nozzle_passage / 1000  # Convert to meters

        if self.use_legacy_mode:
            # Original validation with hardcoded arcs
            max_n1 = int(0.942478 * p_adjusted / (2 * np_val))
            max_n2 = int(0.855211 * p_adjusted / (2 * np_val))
            max_n3 = int(0.942478 * p_adjusted / (2 * np_val))

            if self.nozzle_count_passage1 > max_n1:
                return False, f"Nozzle Passage 1 count cannot exceed {max_n1} (based on geometry)"
            if self.nozzle_count_passage2 > max_n2:
                return False, f"Nozzle Passage 2 count cannot exceed {max_n2} (based on geometry)"
            if self.nozzle_count_passage3 > max_n3:
                return False, f"Nozzle Passage 3 count cannot exceed {max_n3} (based on geometry)"
        else:
            # Dynamic mode validation - check if nozzles can fit around full circle
            nozzle_arc_1 = (2 * np_val * self.nozzle_count_passage1) / p_adjusted
            nozzle_arc_2 = (2 * np_val * self.nozzle_count_passage2) / p_adjusted
            nozzle_arc_3 = (2 * np_val * self.nozzle_count_passage3) / p_adjusted

            # Total required space
            total_nozzle_arc = nozzle_arc_1 + nozzle_arc_2 + nozzle_arc_3
            total_spacer_arc = 3 * self.min_spacer_angle
            total_gap_arc = 3 * self.gap_between_passages
            total_required = total_nozzle_arc + total_spacer_arc + total_gap_arc

            full_circle = 2 * math.pi

            if total_required > full_circle:
                available_arc = full_circle - total_gap_arc - total_spacer_arc
                max_total_nozzles = int(available_arc * p_adjusted / (2 * np_val))
                return False, f"Too many nozzles! Total required arc ({math.degrees(total_required):.1f}°) exceeds 360°. Maximum total nozzles: ~{max_total_nozzles}"

            # Check individual chamber spacers won't be negative
            if nozzle_arc_1 > (full_circle / 3 - self.gap_between_passages):
                max_n1 = int((full_circle / 3 - self.gap_between_passages) * p_adjusted / (2 * np_val))
                return False, f"Passage 1 nozzle count too high. Maximum: {max_n1}"
            if nozzle_arc_2 > (full_circle / 3 - self.gap_between_passages):
                max_n2 = int((full_circle / 3 - self.gap_between_passages) * p_adjusted / (2 * np_val))
                return False, f"Passage 2 nozzle count too high. Maximum: {max_n2}"
            if nozzle_arc_3 > (full_circle / 3 - self.gap_between_passages):
                max_n3 = int((full_circle / 3 - self.gap_between_passages) * p_adjusted / (2 * np_val))
                return False, f"Passage 3 nozzle count too high. Maximum: {max_n3}"

        return True, None
