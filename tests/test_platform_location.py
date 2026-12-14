"""Testes da localização grosseira (sopro.platform.location)."""

import sopro.platform.location.provider as provider_module
from sopro.platform.location import LocationProvider, LocationResult


class FakeSource:
    def __init__(self, coordinates):
        self.coordinates = coordinates
        self.calls = 0

    def get_coordinates(self):
        self.calls += 1
        return self.coordinates


def test_geolocation_maps_to_region():
    source = FakeSource((-8.05, -34.90))  # Recife
    result = LocationProvider(source).detect()

    assert result == LocationResult(region="BR-NE", source="geolocation")
    assert source.calls == 1


def test_outside_brazil_falls_back_to_locale(monkeypatch):
    monkeypatch.setattr(provider_module, "region_from_locale", lambda: "BR")
    result = LocationProvider(FakeSource((38.72, -9.14))).detect()  # Lisboa

    assert result == LocationResult(region="BR", source="locale")


def test_denied_geolocation_falls_back_to_locale(monkeypatch):
    monkeypatch.setattr(provider_module, "region_from_locale", lambda: "BR")
    result = LocationProvider(FakeSource(None)).detect()

    assert result == LocationResult(region="BR", source="locale")


def test_geolocation_can_be_skipped(monkeypatch):
    monkeypatch.setattr(provider_module, "region_from_locale", lambda: "BR")
    source = FakeSource((-8.05, -34.90))
    result = LocationProvider(source).detect(allow_geolocation=False)

    assert result == LocationResult(region="BR", source="locale")
    assert source.calls == 0


def test_unknown_everywhere_is_empty(monkeypatch):
    monkeypatch.setattr(provider_module, "region_from_locale", lambda: "")
    result = LocationProvider(FakeSource(None)).detect()

    assert result == LocationResult(region="", source="")
