from typing import Dict


BLADE_WIDTH_PARAMS = {
    26: {
        'T1': 2.9,
        'T2': 7.0,
        'T3': 2.4,
        'T4': 8.0,
        'T5': 8.5,
        'T6': 15.7,
        'B1': 17.0
    },
    29: {
        'T1': 2.9,
        'T2': 7.0,
        'T3': 2.4,
        'T4': 8.0,
        'T5': 8.5,
        'T6': 15.7,
        'B1': 18.5
    },
    37: {
        'T1': 3.13,
        'T2': 11.125,
        'T3': 2.4,
        'T4': 9.48,
        'T5': 10.03,
        'T6': 22.48,
        'B1': 22.5
    }
}


def calculate_td(pcd: float, blade_height: float) -> float:
    return pcd - blade_height - 9.2


def get_blade_params(blade_width: int) -> Dict[str, float]:
    if blade_width not in BLADE_WIDTH_PARAMS:
        raise ValueError(f"Invalid blade width: {blade_width}. Must be 26, 29, or 37.")
    return BLADE_WIDTH_PARAMS[blade_width]
