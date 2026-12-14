"""Configurações do aplicativo com validação (docs/02 §9, docs/05 A6).

Persistidas na tabela ``setting`` como um único documento JSON (chave ``config``).
Segredos (chaves de API) **não** entram aqui: ficam em `core.config.secrets`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, fields
from typing import Any, Mapping

from sopro.core.audio import SOURCE_LABELS
from sopro.core.hotkeys import HotkeyError, parse_hotkey
from sopro.core.hotword.constants import WAKE_WORD
from sopro.core.location import ACCENT_OFF, ACCENT_PROFILES, ACCENT_SOURCES

SETTINGS_KEY = "config"

STT_PROVIDERS = ("local", "groq")
LLM_PROVIDERS = ("off", "local", "groq")
THEMES = ("light", "dark", "system")
TRACK_MODES = ("all", "base", "custom")
POPUP_POSITIONS = ("bottom-right", "bottom-left", "top-right", "top-left")
DEFAULT_SHORTCUT = "Ctrl+Shift+Space"


class ConfigError(Exception):
    """Configuração ausente, malformada ou inválida."""


@dataclass(frozen=True)
class Settings:
    """Preferências do usuário (valores validados na construção)."""

    audio_sources: tuple[str, ...] = ("system",)
    mic_device_id: str | None = None
    system_device_id: str | None = None
    active_domains: tuple[str, ...] = ("tech-en-pt",)
    output_lang: str = "pt-BR"
    stt_provider: str = "local"
    stt_model: str = "whisper-small-en"
    groq_stt_model: str = "whisper-large-v3-turbo"
    llm_provider: str = "off"
    llm_model: str = ""
    llm_base_url: str = "http://localhost:11434/v1"
    popup_duration_s: float = 7.0
    popup_max: int = 3
    popup_position: str = "bottom-right"
    popup_sound: bool = True
    """Toca um bipe curto quando um pop-up aparece."""
    popup_volume: float = 0.25
    """Volume do bipe dos pop-ups (0-1)."""
    show_source: bool = True
    """Mostra no cartão de onde veio a fala (microfone ou áudio do sistema)."""
    cooldown_s: float = 30.0
    budget_per_minute: int = 6
    theme: str = "system"
    save_context: bool = False
    save_transcript: bool = False
    shortcut: str = DEFAULT_SHORTCUT
    shortcut_history: str = ""
    """Atalho global para abrir o histórico (vazio = sem atalho)."""
    resolution_threshold: float = 0.30
    resolution_window_s: float = 20.0
    llm_candidates: bool = False
    llm_candidates_per_minute: int = 2
    remote_consent: bool = False
    first_run_done: bool = False
    """Marca que o assistente de primeira execução (consentimento) já foi exibido."""
    indicator_enabled: bool = True
    """Mostra o indicador flutuante de estado ("bolinha com glow")."""
    indicator_x: int = -1
    indicator_y: int = -1
    """Posição salva do indicador flutuante (-1 = posição padrão)."""
    matcher_fuzzy: bool = False
    """Permite correspondência aproximada para erros de transcrição (STT)."""
    hotword_enabled: bool = True
    """Escuta por palavra-chave para ligar/desligar o Sopro."""
    hotword_phrase: str = WAKE_WORD
    """Palavra-chave fixa de ativação (não configurável)."""
    hotword_backend: str = "stt_short"
    """Backend do hotword (stt_short reaproveita os quadros do microfone)."""
    hotword_sensitivity: float = 0.5
    """Sensibilidade do detector de hotword (0-1)."""
    hotword_listen_device: str | None = None
    """Dispositivo de áudio prioritário para hotword (None = padrão)."""
    hotword_volume: float = 0.4
    """Volume dos sons de ativação/desativação do hotword (0-1)."""
    hotword_sound: bool = True
    """Toca sons distintos ao ativar/desativar o microfone."""
    mic_wake_timeout_s: float = 30.0
    """Silêncio no microfone antes de voltar ao standby (10-300 s)."""
    source_dedup_window_s: float = 2.0
    """Janela para descartar a mesma fala capturada por sistema e microfone."""
    active_tracks: tuple[str, ...] = ()
    """Trilhas ativas quando ``tracks_mode == "custom"``."""
    tracks_mode: str = "all"
    """Seleção de trilhas: ``all`` (todas), ``base`` (só base) ou ``custom``."""
    accent_profile: str = ACCENT_OFF
    """Perfil de sotaque pt-BR→EN (``off``/``pt-br-general``/``pt-br-northeast``)."""
    accent_source: str = "manual"
    """Origem do perfil: ``auto`` (localização) ou ``manual`` (override na UI)."""
    location_opt_in: bool = False
    """Consentimento para usar a geolocalização do SO (LGPD)."""
    location_region: str = ""
    """Macro-região detectada (ex.: ``BR-NE``); nunca guarda coordenadas."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "hotword_phrase", WAKE_WORD)
        if not self.location_opt_in:
            object.__setattr__(self, "location_region", "")
        if self.tracks_mode == "base":
            object.__setattr__(self, "active_tracks", ())
        if self.active_tracks and self.tracks_mode == "all":
            object.__setattr__(self, "tracks_mode", "custom")
        if not self.active_tracks and self.tracks_mode == "custom":
            object.__setattr__(self, "tracks_mode", "base")
        self.validate()

    def validate(self) -> None:
        if not self.audio_sources:
            raise ConfigError("é preciso ao menos uma fonte de áudio")
        unknown = [s for s in self.audio_sources if s not in SOURCE_LABELS]
        if unknown:
            raise ConfigError(f"fontes de áudio desconhecidas: {unknown!r}")
        if not self.active_domains:
            raise ConfigError("é preciso ao menos um domínio ativo")
        if not self.output_lang:
            raise ConfigError("idioma de saída é obrigatório")
        if self.stt_provider not in STT_PROVIDERS:
            raise ConfigError(f"stt_provider inválido: {self.stt_provider!r}")
        if self.llm_provider not in LLM_PROVIDERS:
            raise ConfigError(f"llm_provider inválido: {self.llm_provider!r}")
        if self.llm_provider != "off" and not self.llm_base_url.startswith(
            ("http://", "https://")
        ):
            raise ConfigError(f"llm_base_url inválida: {self.llm_base_url!r}")
        if self.popup_position not in POPUP_POSITIONS:
            raise ConfigError(f"popup_position inválida: {self.popup_position!r}")
        if self.theme not in THEMES:
            raise ConfigError(f"tema inválido: {self.theme!r}")
        if self.tracks_mode not in TRACK_MODES:
            raise ConfigError(f"tracks_mode inválido: {self.tracks_mode!r}")
        if self.accent_profile not in ACCENT_PROFILES:
            raise ConfigError(f"accent_profile inválido: {self.accent_profile!r}")
        if self.accent_source not in ACCENT_SOURCES:
            raise ConfigError(f"accent_source inválido: {self.accent_source!r}")
        if self.hotword_backend != "stt_short":
            raise ConfigError(f"hotword_backend inválido: {self.hotword_backend!r}")
        if not 0 <= self.hotword_sensitivity <= 1:
            raise ConfigError("hotword_sensitivity deve estar em [0, 1]")
        if not 0 <= self.popup_volume <= 1:
            raise ConfigError("popup_volume deve estar em [0, 1]")
        if not 0 <= self.hotword_volume <= 1:
            raise ConfigError("hotword_volume deve estar em [0, 1]")
        if not 10 <= self.mic_wake_timeout_s <= 300:
            raise ConfigError("mic_wake_timeout_s deve estar em [10, 300]")
        if not 0 <= self.source_dedup_window_s <= 10:
            raise ConfigError("source_dedup_window_s deve estar em [0, 10]")
        if not 0 < self.popup_duration_s <= 60:
            raise ConfigError("popup_duration_s deve estar em (0, 60]")
        if not 1 <= self.popup_max <= 10:
            raise ConfigError("popup_max deve estar em [1, 10]")
        if not 0 <= self.cooldown_s <= 3600:
            raise ConfigError("cooldown_s deve estar em [0, 3600]")
        if not 0 <= self.budget_per_minute <= 120:
            raise ConfigError("budget_per_minute deve estar em [0, 120]")
        if not 0 <= self.resolution_threshold <= 1:
            raise ConfigError("resolution_threshold deve estar em [0, 1]")
        if not 0 < self.resolution_window_s <= 300:
            raise ConfigError("resolution_window_s deve estar em (0, 300]")
        if not 0 <= self.llm_candidates_per_minute <= 60:
            raise ConfigError("llm_candidates_per_minute deve estar em [0, 60]")
        if self.shortcut:
            try:
                parse_hotkey(self.shortcut)
            except HotkeyError as exc:
                raise ConfigError(f"atalho inválido: {exc}") from exc
        if self.shortcut_history:
            try:
                parse_hotkey(self.shortcut_history)
            except HotkeyError as exc:
                raise ConfigError(f"atalho de histórico inválido: {exc}") from exc

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Settings":
        known = {f.name for f in fields(cls)}
        kwargs: dict[str, Any] = {
            key: value for key, value in data.items() if key in known
        }
        for name in ("audio_sources", "active_domains", "active_tracks"):
            if name in kwargs:
                kwargs[name] = tuple(kwargs[name] or ())
        if "tracks_mode" not in kwargs:
            kwargs["tracks_mode"] = "custom" if kwargs.get("active_tracks") else "all"
        # O backend OpenWakeWord foi removido; configurações antigas migram para o
        # STT curto, que é o único suportado.
        if kwargs.get("hotword_backend") == "openwakeword":
            kwargs["hotword_backend"] = "stt_short"
        try:
            return cls(**kwargs)
        except TypeError as exc:
            raise ConfigError(f"configuração inválida: {exc}") from exc


def cloud_providers(settings: Settings) -> tuple[str, ...]:
    """Provedores em nuvem em uso (groq): enviam áudio/texto para fora (docs/05 A8)."""
    names: list[str] = []
    if settings.stt_provider == "groq":
        names.append("groq (voz)")
    if settings.llm_provider == "groq":
        names.append("groq (LLM)")
    return tuple(names)


def load_settings(repo, key: str = SETTINGS_KEY) -> Settings:
    """Lê as configurações; devolve os padrões quando não há nada salvo."""
    raw = repo.get_setting(key)
    if raw is None:
        return Settings()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ConfigError(f"configuração salva não é JSON válido: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError("configuração salva deve ser um objeto JSON")
    return Settings.from_dict(data)


def save_settings(repo, settings: Settings, key: str = SETTINGS_KEY) -> None:
    """Valida e grava as configurações."""
    settings.validate()
    repo.set_setting(key, json.dumps(settings.to_dict(), ensure_ascii=False, sort_keys=True))
