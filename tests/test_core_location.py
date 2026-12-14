"""Testes do mapeamento região → perfil de sotaque (sopro.core.location)."""

from sopro.core.location import (
    ACCENT_GENERAL,
    ACCENT_NORTHEAST,
    ACCENT_OFF,
    country_from_locale,
    profile_for_region,
    region_from_coords,
    region_from_locale,
)


def test_region_from_coords_identifies_northeast():
    assert region_from_coords(-8.05, -34.90) == "BR-NE"  # Recife


def test_region_from_coords_identifies_southeast():
    assert region_from_coords(-23.55, -46.63) == "BR-SE"  # São Paulo


def test_region_from_coords_identifies_south():
    assert region_from_coords(-30.03, -51.23) == "BR-S"  # Porto Alegre


def test_region_from_coords_identifies_north():
    assert region_from_coords(-3.12, -60.02) == "BR-N"  # Manaus


def test_region_from_coords_outside_brazil_is_empty():
    assert region_from_coords(38.72, -9.14) == ""  # Lisboa
    assert region_from_coords(None, None) == ""
    assert region_from_coords("x", "y") == ""
    assert region_from_coords(200.0, 0.0) == ""


def test_profile_for_region():
    assert profile_for_region("BR-NE") == ACCENT_NORTHEAST
    assert profile_for_region("br-ne") == ACCENT_NORTHEAST
    assert profile_for_region("BR") == ACCENT_GENERAL
    assert profile_for_region("BR-SE") == ACCENT_GENERAL
    assert profile_for_region("US") == ACCENT_OFF
    assert profile_for_region("") == ACCENT_OFF
    assert profile_for_region(None) == ACCENT_OFF


def test_country_from_locale():
    assert country_from_locale("pt_BR") == "BR"
    assert country_from_locale("Portuguese_Brazil") == "BR"
    assert country_from_locale("en-US") == "US"
    assert country_from_locale("C") == ""
    assert country_from_locale("") == ""


def test_region_from_locale_falls_back_to_brazil():
    assert region_from_locale("pt_BR") == "BR"
    assert region_from_locale("en_US") == ""
