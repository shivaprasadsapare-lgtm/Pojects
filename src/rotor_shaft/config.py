from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import json
from pathlib import Path


@dataclass
class StageConfig:
    pcd: float
    blade_height: float
    blade_width: int
    enabled: bool = True

    def __post_init__(self):
        if self.blade_width not in [26, 29, 37]:
            raise ValueError(f"blade_width must be 26, 29, or 37, got {self.blade_width}")

    def validate(self) -> tuple[bool, Optional[str]]:
        if self.pcd - self.blade_height < 360:
            return False, f"PCD - BH must be >= 360mm, got {self.pcd - self.blade_height:.2f}mm"
        return True, None

    def to_dict(self) -> Dict[str, Any]:
        return {
            'pcd': self.pcd,
            'blade_height': self.blade_height,
            'blade_width': self.blade_width,
            'enabled': self.enabled
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StageConfig':
        return cls(**data)


@dataclass
class RotorShaftConfig:
    stages: List[StageConfig]
    assembly_path: str
    drawing_path: str
    configuration_type: str = "C2"

    def __post_init__(self):
        if len(self.stages) != 11:
            raise ValueError(f"C2 configuration requires exactly 11 stages, got {len(self.stages)}")
        if self.configuration_type != "C2":
            raise ValueError(f"Only C2 configuration is supported, got {self.configuration_type}")

    def validate(self) -> tuple[bool, Optional[str]]:
        for idx, stage in enumerate(self.stages, 1):
            if stage.enabled:
                valid, error = stage.validate()
                if not valid:
                    return False, f"Stage {idx}: {error}"
        return True, None

    def to_dict(self) -> Dict[str, Any]:
        return {
            'stages': [stage.to_dict() for stage in self.stages],
            'assembly_path': self.assembly_path,
            'drawing_path': self.drawing_path,
            'configuration_type': self.configuration_type
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RotorShaftConfig':
        stages = [StageConfig.from_dict(s) for s in data['stages']]
        return cls(
            stages=stages,
            assembly_path=data['assembly_path'],
            drawing_path=data['drawing_path'],
            configuration_type=data.get('configuration_type', 'C2')
        )

    def to_json(self, file_path: str):
        with open(file_path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def from_json(cls, file_path: str) -> 'RotorShaftConfig':
        with open(file_path, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)
