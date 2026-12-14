"""Roteamento e arbitragem entre fontes de áudio (docs/02 §5).

``CaptureRouter`` mantém o segmentador, o estado ativo e a saúde (nível/fala) de
cada fonte; ``SourceArbiter`` aplica a prioridade do microfone, adiando trechos
do sistema por uma janela curta para que a mesma fala seja atribuída ao mic.
As classes são independentes de UI e de SO: o ``RealtimePipeline`` as compõe e
injeta o serviço de detecção.

Regras:
- o microfone é processado imediatamente e libera os trechos do sistema adiados;
- com o microfone ativo, trechos do sistema aguardam ``arbitration_ms`` e só são
  processados se nenhuma fala do microfone os substituir;
- uma fonte inativa continua reportando nível, mas não detecta;
- a hotword só escuta o microfone (``CaptureRouter.allows_hotword``).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable

from sopro.core.audio.contracts import SOURCE_LABELS, SOURCE_MIC, AudioFrame
from sopro.core.audio.pcm import rms
from sopro.core.vad import SpeechSegment, StreamingSegmenter, VadConfig

DEFAULT_ARBITRATION_MS = 500.0
HOTWORD_SOURCE = SOURCE_MIC


@dataclass
class SourceHealth:
    """Saúde observada de uma fonte de áudio (sem conteúdo de fala)."""

    frames: int = 0
    level: float = 0.0
    speaking: bool = False
    last_seen: float = 0.0


class CaptureRouter:
    """Segmentadores, fontes ativas, nível/saúde e hotword por fonte."""

    def __init__(
        self,
        vad_config: VadConfig | None = None,
        *,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._vad_config = vad_config or VadConfig()
        self._clock = clock or time.monotonic
        self._segmenters: dict[str, StreamingSegmenter] = {}
        self._active_sources: set[str] | None = None
        self._health = {source: SourceHealth() for source in SOURCE_LABELS}

    @property
    def vad_config(self) -> VadConfig:
        return self._vad_config

    @staticmethod
    def allows_hotword(source: str) -> bool:
        """A hotword escuta apenas o microfone; o sistema nunca a dispara."""
        return source == HOTWORD_SOURCE

    def segmenter(self, source: str) -> StreamingSegmenter:
        segmenter = self._segmenters.get(source)
        if segmenter is None:
            segmenter = StreamingSegmenter(self._vad_config)
            self._segmenters[source] = segmenter
        return segmenter

    def reset_source(self, source: str) -> None:
        segmenter = self._segmenters.get(source)
        if segmenter is not None:
            segmenter.reset()

    def set_source_active(self, source: str, active: bool) -> None:
        """Liga/desliga a detecção de uma fonte sem parar a captura dela."""
        if self._active_sources is None:
            self._active_sources = set(SOURCE_LABELS)
        if active:
            self._active_sources.add(source)
        else:
            self._active_sources.discard(source)
        self.reset_source(source)

    def is_source_active(self, source: str) -> bool:
        return self._active_sources is None or source in self._active_sources

    @property
    def mic_arbitrates(self) -> bool:
        """True quando a arbitragem do microfone está explicitamente habilitada."""
        return self._active_sources is not None and SOURCE_MIC in self._active_sources

    def level(self, source: str, pcm: bytes) -> tuple[float, bool]:
        """Atualiza a saúde da fonte e devolve ``(nível 0..1, falando?)``."""
        value = rms(pcm)
        threshold = float(self._vad_config.energy_threshold)
        level = min(1.0, value / (threshold * 4.0)) if threshold > 0 else 0.0
        speaking = value >= threshold
        health = self._health.setdefault(source, SourceHealth())
        health.frames += 1
        health.level = level
        health.speaking = speaking
        health.last_seen = self._clock()
        return level, speaking

    def health(self, source: str) -> SourceHealth:
        return self._health.setdefault(source, SourceHealth())

    def feed(self, source: str, pcm: bytes) -> list[SpeechSegment]:
        """Alimenta o segmentador da fonte e devolve os trechos concluídos."""
        return list(self.segmenter(source).feed(pcm))

    def drain(self) -> list[tuple[str, SpeechSegment]]:
        """Encerra a coleta emitindo os trechos em andamento de cada fonte ativa."""
        pending: list[tuple[str, SpeechSegment]] = []
        for source, segmenter in self._segmenters.items():
            if not self.is_source_active(source):
                continue
            pending.extend((source, speech) for speech in segmenter.flush())
        return pending

    def route(self, frame: AudioFrame) -> list[SpeechSegment]:
        """Atalho: reporta nível e devolve os trechos do quadro (mesmo inativa)."""
        self.level(frame.source, frame.pcm)
        if not self.is_source_active(frame.source):
            return []
        return self.feed(frame.source, frame.pcm)


class SourceArbiter:
    """Prioriza o microfone, adiando trechos do sistema por ``arbitration_ms``."""

    def __init__(
        self,
        arbitration_ms: float = DEFAULT_ARBITRATION_MS,
        *,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._arbitration_s = max(0.0, float(arbitration_ms) / 1000.0)
        self._clock = clock or time.monotonic
        self._pending: list[tuple[float, str, SpeechSegment]] = []

    @property
    def arbitration_s(self) -> float:
        return self._arbitration_s

    @property
    def pending_count(self) -> int:
        return len(self._pending)

    def defers(self, source: str, speech: SpeechSegment, *, mic_active: bool) -> bool:
        """Adia o trecho do sistema? Devolve True se ficou pendente."""
        if source == HOTWORD_SOURCE:
            return False
        if self._arbitration_s <= 0 or not mic_active:
            return False
        self._pending.append(
            (self._clock() + self._arbitration_s, source, speech)
        )
        return True

    def flush(
        self, now: float | None = None, *, force: bool = False
    ) -> list[tuple[str, SpeechSegment]]:
        """Devolve os trechos adiados cuja janela de arbitragem expirou."""
        if not self._pending:
            return []
        current = self._clock() if now is None else now
        ready: list[tuple[str, SpeechSegment]] = []
        waiting: list[tuple[float, str, SpeechSegment]] = []
        for deadline, source, speech in self._pending:
            if force or deadline <= current:
                ready.append((source, speech))
            else:
                waiting.append((deadline, source, speech))
        self._pending = waiting
        return ready
