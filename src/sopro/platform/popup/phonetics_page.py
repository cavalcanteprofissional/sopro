"""Página "Fonética" do hub: perfil de sotaque e localização opt-in (docs/02 §5.2).

A página apenas monta um ``Settings`` novo; o orquestrador (``run.py``) persiste e
reinicia o pipeline quando o perfil muda. A detecção de localização é injetada
(``detect_location``) para manter a UI testável e sem depender de ``winsdk``.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from sopro.core.config import ConfigError, Settings
from sopro.core.location import (
    ACCENT_PROFILES,
    PROFILE_LABELS,
    REGION_LABELS,
    profile_for_region,
)

_PRIVACY_NOTE = (
    "A localização é opcional. Quando autorizada, o Windows informa a posição uma "
    "única vez; o Sopro guarda apenas a região (ex.: Nordeste) e descarta a "
    "latitude/longitude. Sem autorização, o perfil fica manual."
)


class PhoneticsPage(QWidget):
    """Escolhe o perfil de sotaque e, opcionalmente, detecta a região."""

    def __init__(
        self,
        settings: Settings,
        parent: QWidget | None = None,
        *,
        detect_location: Callable[[], object] | None = None,
        alert: Callable[[str], None] | None = None,
    ) -> None:
        super().__init__(parent)
        self._settings = settings
        self._detect_location = detect_location
        self._alert = alert
        self._region = settings.location_region
        self._updating = False

        self._profile = QComboBox()
        for key in ACCENT_PROFILES:
            self._profile.addItem(PROFILE_LABELS.get(key, key), key)
        self._profile.currentIndexChanged.connect(self._on_profile_changed)

        self._source = QComboBox()
        self._source.addItem("Automático (localização)", "auto")
        self._source.addItem("Manual", "manual")

        self._opt_in = QCheckBox(
            "Permitir detectar minha região para sugerir o perfil (opcional)"
        )

        self._region_label = QLabel()
        self._region_label.setWordWrap(True)

        detect_button = QPushButton("Detectar novamente")
        detect_button.clicked.connect(self._detect)

        privacy = QLabel(_PRIVACY_NOTE)
        privacy.setWordWrap(True)

        form = QFormLayout()
        form.addRow("Perfil de sotaque", self._profile)
        form.addRow("Origem", self._source)
        form.addRow("Localização", self._opt_in)
        form.addRow("Região detectada", self._region_label)
        form.addRow("", detect_button)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(privacy)
        layout.addStretch(1)

        self.update_settings(settings)

    # -- estado -------------------------------------------------------------
    def update_settings(self, settings: Settings) -> None:
        self._settings = settings
        self._region = settings.location_region
        self._updating = True
        try:
            index = self._profile.findData(settings.accent_profile)
            self._profile.setCurrentIndex(index if index >= 0 else 0)
            source_index = self._source.findData(settings.accent_source)
            self._source.setCurrentIndex(source_index if source_index >= 0 else 1)
            self._opt_in.setChecked(settings.location_opt_in)
        finally:
            self._updating = False
        self._refresh_region_label()

    def _on_profile_changed(self, _index: int) -> None:
        if self._updating:
            return
        manual = self._source.findData("manual")
        if manual >= 0:
            self._source.setCurrentIndex(manual)

    def _refresh_region_label(self) -> None:
        if not self._region:
            self._region_label.setText("Nenhuma região detectada.")
            return
        label = REGION_LABELS.get(self._region, self._region)
        self._region_label.setText(f"{label} ({self._region})")

    def _detect(self) -> None:
        if not self._opt_in.isChecked():
            self._warn("Marque a autorização de localização para detectar a região.")
            return
        if self._detect_location is None:
            self._warn("Detecção de localização indisponível nesta instalação.")
            return
        try:
            result = self._detect_location()
        except Exception as exc:  # noqa: BLE001 - detectar é best-effort
            self._warn(f"Não foi possível detectar a região: {exc}")
            return
        region = getattr(result, "region", "")
        if not region:
            self._region = ""
            self._refresh_region_label()
            self._warn("Região não identificada; escolha o perfil manualmente.")
            return
        self._region = region
        profile = profile_for_region(region)
        self._updating = True
        try:
            index = self._profile.findData(profile)
            self._profile.setCurrentIndex(index if index >= 0 else 0)
            source_index = self._source.findData("auto")
            self._source.setCurrentIndex(source_index if source_index >= 0 else 0)
        finally:
            self._updating = False
        self._refresh_region_label()

    def _warn(self, message: str) -> None:
        if self._alert is not None:
            self._alert(message)

    # -- aplicação ----------------------------------------------------------
    def resolve_settings(self) -> Settings | None:
        """Monta ``Settings`` com as escolhas da página (``None`` se inválido)."""
        opt_in = self._opt_in.isChecked()
        profile = self._profile.currentData() or "off"
        source = self._source.currentData() or "manual"
        region = self._region if opt_in else ""
        if source == "auto" and not region:
            source = "manual"
        try:
            return replace(
                self._settings,
                accent_profile=profile,
                accent_source=source,
                location_opt_in=opt_in,
                location_region=region,
            )
        except ConfigError as exc:
            self._warn(f"Configuração inválida: {exc}")
            return None
