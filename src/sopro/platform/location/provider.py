"""Geolocalização do Windows (WinRT/``winsdk``) reduzida a região grosseira.

Privacidade (docs/02 §10): as coordenadas existem só em memória durante
:meth:`LocationProvider.detect`; o resultado guarda apenas a macro-região. Sem
``winsdk``, permissão negada ou sinal indisponível, cai no locale do SO. A
dependência é opcional (extra ``geo``) e nunca impedida de faltar.
"""

from __future__ import annotations

import asyncio
import logging
import os
from dataclasses import dataclass
from typing import Protocol

from sopro.core.location import region_from_coords, region_from_locale

log = logging.getLogger("sopro")

_ACCESS_ALLOWED = 1


@dataclass(frozen=True)
class LocationResult:
    """Região detectada (``""`` se desconhecida) e de onde ela veio."""

    region: str
    source: str


class GeolocationSource(Protocol):
    """Fonte de coordenadas brutas (injetável para testes)."""

    def get_coordinates(self) -> tuple[float, float] | None: ...


class WindowsGeolocationSource:
    """Fonte WinRT; devolve ``None`` se indisponível, negada ou sem sinal."""

    def get_coordinates(self) -> tuple[float, float] | None:
        try:
            return asyncio.run(self._coordinates())
        except Exception as exc:  # noqa: BLE001 - qualquer falha vira fallback
            log.debug("Geolocalização indisponível: %s", exc)
            return None

    async def _coordinates(self) -> tuple[float, float] | None:
        from winsdk.windows.devices.geolocation import Geolocator

        access = await Geolocator.request_access_async()
        if int(access) != _ACCESS_ALLOWED:
            return None
        position = await Geolocator().get_geoposition_async()
        point = position.coordinate.point.position
        return float(point.latitude), float(point.longitude)


class LocationProvider:
    """Detecta a região via geolocalização (opt-in) ou locale do SO."""

    def __init__(self, source: GeolocationSource | None = None) -> None:
        self._source = source

    def detect(self, allow_geolocation: bool = True) -> LocationResult:
        """Tenta a geolocalização e cai no locale; nunca persiste coordenadas."""
        if allow_geolocation:
            source = self._source if self._source is not None else _default_source()
            if source is not None:
                coordinates = source.get_coordinates()
                if coordinates is not None:
                    region = region_from_coords(*coordinates)
                    if region:
                        return LocationResult(region=region, source="geolocation")
        region = region_from_locale()
        if region:
            return LocationResult(region=region, source="locale")
        return LocationResult(region="", source="")


def _default_source() -> GeolocationSource | None:
    if os.name != "nt":
        return None
    return WindowsGeolocationSource()
