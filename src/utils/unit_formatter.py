"""
Unit formatting utilities for SolidWorks mass properties.

Converts and formats mass property values with appropriate units and precision.
"""

from typing import Dict, Any


def smart_precision(value: float, min_decimals: int = 2, max_decimals: int = 4) -> str:
    """
    Format a number with smart precision based on its magnitude.

    Args:
        value: The numeric value to format
        min_decimals: Minimum decimal places
        max_decimals: Maximum decimal places

    Returns:
        Formatted string with appropriate precision
    """
    if value == 0:
        return f"{value:.{min_decimals}f}"

    abs_value = abs(value)

    if abs_value >= 100:
        decimals = min_decimals
    elif abs_value >= 10:
        decimals = min_decimals
    elif abs_value >= 1:
        decimals = min_decimals + 1
    else:
        decimals = max_decimals

    formatted = f"{value:.{decimals}f}"

    if '.' in formatted:
        integer_part, decimal_part = formatted.split('.')
        decimal_part = decimal_part.rstrip('0').ljust(min_decimals, '0')
        return f"{integer_part}.{decimal_part}"

    return formatted


def format_mass(mass_kg: float) -> Dict[str, Any]:
    """
    Format mass with appropriate units (kg or g).

    Args:
        mass_kg: Mass value in kilograms

    Returns:
        Dictionary with 'value', 'unit', and 'formatted' keys
    """
    if mass_kg < 1.0:
        mass_g = mass_kg * 1000
        return {
            'unit': 'g',
            'formatted': f"{smart_precision(mass_g)} g",
        }
    else:
        return {
            'unit': 'kg',
            'formatted': f"{smart_precision(mass_kg)} kg",
        }


def format_volume(volume_m3: float) -> Dict[str, Any]:
    """
    Format volume with appropriate units (m³, cm³, or mm³).

    Args:
        volume_m3: Volume value in cubic meters

    Returns:
        Dictionary with 'value', 'unit', and 'formatted' keys
    """
    if volume_m3 < 1e-6:
        volume_mm3 = volume_m3 * 1e9
        return {
            'unit': 'mm³',
            'formatted': f"{smart_precision(volume_mm3)} mm³",
        }
    elif volume_m3 < 1.0:
        volume_cm3 = volume_m3 * 1e6
        return {
            'unit': 'cm³',
            'formatted': f"{smart_precision(volume_cm3)} cm³",
        }
    else:
        return {
            'unit': 'm³',
            'formatted': f"{smart_precision(volume_m3)} m³",
        }


def format_area(area_m2: float) -> Dict[str, Any]:
    """
    Format surface area with appropriate units (m², cm², or mm²).

    Args:
        area_m2: Surface area value in square meters

    Returns:
        Dictionary with 'value', 'unit', and 'formatted' keys
    """
    if area_m2 < 1e-4:
        area_mm2 = area_m2 * 1e6
        return {
            'formatted': f"{smart_precision(area_mm2)} mm²",
        }
    elif area_m2 < 1.0:
        area_cm2 = area_m2 * 1e4
        return {
            'formatted': f"{smart_precision(area_cm2)} cm²",
        }
    else:
        return {
            'formatted': f"{smart_precision(area_m2)} m²",
        }


def format_density(density_kg_m3: float, mass_unit: str = 'kg', volume_unit: str = 'm³') -> Dict[str, Any]:
    """
    Format density with appropriate units based on mass and volume units.

    Args:
        density_kg_m3: Density value in kg/m³
        mass_unit: Unit used for mass ('kg' or 'g')
        volume_unit: Unit used for volume ('m³', 'cm³', or 'mm³')

    Returns:
        Dictionary with 'value', 'unit', and 'formatted' keys
    """
    conversions = {
        ('kg', 'm³'): (1.0, 'kg/m³'),
        ('g', 'cm³'): (1e-3, 'g/cm³'),
        ('g', 'mm³'): (1e-6, 'g/mm³'),
        ('kg', 'cm³'): (1e3, 'kg/cm³'),
        ('kg', 'mm³'): (1e6, 'kg/mm³'),
    }

    conversion_factor, unit = conversions.get((mass_unit, volume_unit), (1.0, 'kg/m³'))
    converted_density = density_kg_m3 * conversion_factor

    return {
        'unit': unit,
        'formatted': f"{smart_precision(converted_density)} {unit}",
    }


def format_mass_properties(raw_properties: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format all mass properties with appropriate units.

    Args:
        raw_properties: Dictionary with raw mass property values from SolidWorks API

    Returns:
        Dictionary with formatted mass properties
    """
    mass_formatted = format_mass(raw_properties['mass'])
    volume_formatted = format_volume(raw_properties['volume'])
    area_formatted = format_area(raw_properties['surface_area'])

    density_formatted = format_density(
        raw_properties['density'],
        mass_unit=mass_formatted['unit'],
        volume_unit=volume_formatted['unit']
    )

    return {
        'mass': mass_formatted,
        'volume': volume_formatted,
        'surface_area': area_formatted,
        'density': density_formatted,
        'center_of_mass': {
            'x': {
                'formatted': f"{smart_precision(raw_properties['center_of_mass']['x'])} m"
            },
            'y': {
                'formatted': f"{smart_precision(raw_properties['center_of_mass']['y'])} m"
            },
            'z': {
                'formatted': f"{smart_precision(raw_properties['center_of_mass']['z'])} m"
            },
        }
    }
