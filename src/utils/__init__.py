"""
Utility modules for SolidWorks automation
"""

from .unit_formatter import (
    format_mass,
    format_volume,
    format_area,
    format_density,
    format_mass_properties,
    smart_precision
)

__all__ = [
    'format_mass',
    'format_volume',
    'format_area',
    'format_density',
    'format_mass_properties',
    'smart_precision'
]
