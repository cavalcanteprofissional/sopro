"""Testes da página "Fonética" (sopro.platform.popup.phonetics_page)."""

import os
from types import SimpleNamespace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from sopro.core.config import Settings  # noqa: E402
from sopro.platform.popup.phonetics_page import PhoneticsPage  # noqa: E402


@pytest.fixture(scope="module")
def qt_app():
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    yield app


def _region(region: str) -> SimpleNamespace:
    return SimpleNamespace(region=region)


def test_defaults_resolve_to_off_manual(qt_app):
    page = PhoneticsPage(Settings())

    result = page.resolve_settings()

    assert result is not None
    assert result.accent_profile == "off"
    assert result.accent_source == "manual"
    assert result.location_opt_in is False


def test_manual_selection_switches_source_to_manual(qt_app):
    page = PhoneticsPage(Settings())
    index = page._profile.findData("pt-br-northeast")

    page._profile.setCurrentIndex(index)
    result = page.resolve_settings()

    assert result.accent_profile == "pt-br-northeast"
    assert result.accent_source == "manual"


def test_detection_sets_auto_profile(qt_app):
    page = PhoneticsPage(Settings(), detect_location=lambda: _region("BR-NE"))
    page._opt_in.setChecked(True)

    page._detect()
    result = page.resolve_settings()

    assert result.accent_profile == "pt-br-northeast"
    assert result.accent_source == "auto"
    assert result.location_region == "BR-NE"
    assert result.location_opt_in is True


def test_detection_requires_consent(qt_app):
    alerts: list[str] = []
    page = PhoneticsPage(
        Settings(), detect_location=lambda: _region("BR-NE"), alert=alerts.append
    )

    page._detect()

    assert alerts and "autorização" in alerts[0]
    assert page.resolve_settings().location_region == ""


def test_detection_failure_warns(qt_app):
    alerts: list[str] = []
    page = PhoneticsPage(
        Settings(), detect_location=lambda: _region(""), alert=alerts.append
    )
    page._opt_in.setChecked(True)

    page._detect()

    assert alerts and "não identificada" in alerts[0]


def test_disabling_opt_in_clears_region(qt_app):
    settings = Settings(
        accent_profile="pt-br-northeast",
        accent_source="auto",
        location_opt_in=True,
        location_region="BR-NE",
    )
    page = PhoneticsPage(settings)

    page._opt_in.setChecked(False)
    result = page.resolve_settings()

    assert result.location_opt_in is False
    assert result.location_region == ""


def test_update_settings_reflects_state(qt_app):
    page = PhoneticsPage(Settings())
    settings = Settings(
        accent_profile="pt-br-northeast",
        accent_source="auto",
        location_opt_in=True,
        location_region="BR-NE",
    )

    page.update_settings(settings)

    assert page._profile.currentData() == "pt-br-northeast"
    assert page._source.currentData() == "auto"
    assert page._opt_in.isChecked() is True
