"""Região grosseira → perfil de sotaque (docs/02 §5.2).

Sem dependência de SO/UI. Quando a geolocalização é autorizada, o app reduz as
coordenadas a uma **macro-região brasileira** e descarta a latitude/longitude; o
mapeamento é offline. Sem localização, o locale do SO serve de fallback para o
perfil geral (`BR`). A localização nunca mede fonética real — apenas pré-seleciona
o perfil.
"""

from __future__ import annotations

import locale
import os

ACCENT_OFF = "off"
ACCENT_GENERAL = "pt-br-general"
ACCENT_NORTHEAST = "pt-br-northeast"
ACCENT_PROFILES = (ACCENT_OFF, ACCENT_GENERAL, ACCENT_NORTHEAST)
ACCENT_SOURCES = ("auto", "manual")

PROFILE_LABELS = {
    ACCENT_OFF: "Desligado",
    ACCENT_GENERAL: "Inglês geral (pt-BR)",
    ACCENT_NORTHEAST: "Inglês com sotaque nordestino",
}

REGION_LABELS = {
    "BR-NE": "Nordeste",
    "BR-N": "Norte",
    "BR-CO": "Centro-Oeste",
    "BR-SE": "Sudeste",
    "BR-S": "Sul",
    "BR": "Brasil",
}

# Limites aproximados do Brasil (sul, norte, oeste, leste), em graus.
_BRAZIL_BOUNDS = (-33.8, 5.3, -73.9, -34.7)
# (região, lat_min, lat_max, lon_min, lon_max). As caixas macro se sobrepõem;
# a primeira que contém o ponto vence, portanto a ordem prioriza o Nordeste.
_REGION_BOXES = (
    ("BR-NE", -18.5, -1.0, -48.8, -34.7),
    ("BR-S", -33.8, -22.5, -57.7, -48.0),
    ("BR-SE", -25.5, -14.2, -53.1, -39.7),
    ("BR-CO", -24.0, -7.3, -61.6, -45.9),
    ("BR-N", -13.5, 5.3, -73.9, -46.0),
)


def region_from_coords(latitude: float | None, longitude: float | None) -> str:
    """Macro-região brasileira para as coordenadas (``""`` se fora/nula)."""
    if latitude is None or longitude is None:
        return ""
    try:
        lat = float(latitude)
        lon = float(longitude)
    except (TypeError, ValueError):
        return ""
    if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
        return ""
    lat_min, lat_max, lon_min, lon_max = _BRAZIL_BOUNDS
    if not (lat_min <= lat <= lat_max and lon_min <= lon <= lon_max):
        return ""
    for region, box_lat_min, box_lat_max, box_lon_min, box_lon_max in _REGION_BOXES:
        if box_lat_min <= lat <= box_lat_max and box_lon_min <= lon <= box_lon_max:
            return region
    return "BR"


def profile_for_region(region: str | None) -> str:
    """Perfil de sotaque para a região (nordeste vs. geral; resto desligado)."""
    value = (region or "").strip().upper()
    if not value:
        return ACCENT_OFF
    if value.startswith("BR-NE"):
        return ACCENT_NORTHEAST
    if value.startswith("BR"):
        return ACCENT_GENERAL
    return ACCENT_OFF


def country_from_locale(tag: str | None = None) -> str:
    """Extrai o país (2 letras) de um locale como ``pt_BR``/``en-US``."""
    text = tag if tag is not None else _system_locale()
    if not text:
        return ""
    lowered = text.lower()
    normalized = text.replace("-", "_")
    parts = [part for part in normalized.split("_") if part]
    if "brazil" in lowered or "br" in [part.lower() for part in parts]:
        return "BR"
    if len(parts) >= 2 and len(parts[1]) >= 2:
        return parts[1][:2].upper()
    return ""


def region_from_locale(tag: str | None = None) -> str:
    """Região grosseira a partir do locale do SO (fallback sem geolocalização)."""
    return "BR" if country_from_locale(tag) == "BR" else ""


def _system_locale() -> str:
    for getter in (lambda: locale.getlocale()[0], lambda: os.environ.get("LANG")):
        try:
            value = getter()
        except Exception:  # noqa: BLE001 - SO sem locale definido
            value = None
        if value:
            return value
    return ""
