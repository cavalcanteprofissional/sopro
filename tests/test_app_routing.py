"""Testes das classes de roteamento/arbitragem (sopro.app.routing)."""

import array

from sopro.app.realtime import default_frame
from sopro.app.routing import (
    DEFAULT_ARBITRATION_MS,
    HOTWORD_SOURCE,
    CaptureRouter,
    SourceArbiter,
)
from sopro.core.audio.contracts import SOURCE_MIC, SOURCE_SYSTEM


def _tone(ms: int, rate: int = 16000, freq: int = 440, amp: int = 8000) -> bytes:
    samples = array.array("h")
    total = rate * ms // 1000
    period = max(2, rate // freq)
    for i in range(total):
        samples.append(amp if (i % period) < (period // 2) else -amp)
    return samples.tobytes()


def _silence(ms: int, rate: int = 16000) -> bytes:
    return bytes(rate * ms // 1000 * 2)


def _chunks(pcm: bytes, chunk_ms: int = 30, rate: int = 16000):
    size = rate * chunk_ms // 1000 * 2
    for i in range(0, len(pcm), size):
        yield pcm[i : i + size]


def test_hotword_only_listens_to_mic():
    assert CaptureRouter.allows_hotword(SOURCE_MIC)
    assert not CaptureRouter.allows_hotword(SOURCE_SYSTEM)
    assert HOTWORD_SOURCE == SOURCE_MIC


def test_router_keeps_separate_segmenters():
    router = CaptureRouter()

    # fala do microfone ainda em andamento não interfere no segmentador do sistema
    assert router.feed(SOURCE_MIC, _tone(500)) == []

    segments = router.feed(SOURCE_SYSTEM, _tone(500))
    segments += router.feed(SOURCE_SYSTEM, _silence(400))

    assert len(segments) == 1


def test_router_level_and_health():
    router = CaptureRouter()

    level, speaking = router.level(SOURCE_MIC, _tone(200))

    assert speaking is True
    assert 0.0 < level <= 1.0
    health = router.health(SOURCE_MIC)
    assert health.frames == 1
    assert health.speaking is True


def test_router_reports_level_for_silence():
    router = CaptureRouter()

    level, speaking = router.level(SOURCE_SYSTEM, _silence(100))

    assert speaking is False
    assert level == 0.0


def test_router_inactive_source_reports_level_without_detecting():
    router = CaptureRouter()
    router.set_source_active(SOURCE_MIC, False)

    detections = []
    for chunk in _chunks(_tone(500) + _silence(400)):
        detections.extend(router.route(default_frame(chunk, source=SOURCE_MIC)))

    assert detections == []
    assert router.health(SOURCE_MIC).frames > 0

    router.set_source_active(SOURCE_MIC, True)
    detections = []
    for chunk in _chunks(_tone(500) + _silence(400)):
        detections.extend(router.route(default_frame(chunk, source=SOURCE_MIC)))

    assert len(detections) == 1


def test_router_mic_arbitrates_only_when_configured_and_active():
    router = CaptureRouter()
    assert router.mic_arbitrates is False

    router.set_source_active(SOURCE_MIC, True)
    assert router.mic_arbitrates is True

    router.set_source_active(SOURCE_MIC, False)
    assert router.mic_arbitrates is False


def test_router_drain_flushes_only_active_sources():
    router = CaptureRouter()
    router.set_source_active(SOURCE_SYSTEM, True)
    router.set_source_active(SOURCE_MIC, False)

    router.feed(SOURCE_MIC, _tone(600))
    router.feed(SOURCE_SYSTEM, _tone(600))

    assert [source for source, _speech in router.drain()] == [SOURCE_SYSTEM]


def test_arbiter_defers_system_until_deadline_when_mic_active():
    now = [0.0]
    arbiter = SourceArbiter(500, clock=lambda: now[0])
    speech = object()

    assert arbiter.defers(SOURCE_SYSTEM, speech, mic_active=True) is True
    assert arbiter.pending_count == 1
    assert arbiter.flush() == []

    now[0] = 0.5
    assert arbiter.flush() == [(SOURCE_SYSTEM, speech)]
    assert arbiter.pending_count == 0


def test_arbiter_never_defers_mic_speech():
    arbiter = SourceArbiter(500)

    assert arbiter.defers(SOURCE_MIC, object(), mic_active=True) is False
    assert arbiter.pending_count == 0


def test_arbiter_does_not_defer_without_arbitration_or_mic_active():
    assert SourceArbiter(0).defers(SOURCE_SYSTEM, object(), mic_active=True) is False
    assert (
        SourceArbiter(500).defers(SOURCE_SYSTEM, object(), mic_active=False) is False
    )


def test_arbiter_force_flushes_all_pending_in_order():
    arbiter = SourceArbiter(500, clock=lambda: 0.0)
    first, second = object(), object()
    arbiter.defers(SOURCE_SYSTEM, first, mic_active=True)
    arbiter.defers(SOURCE_SYSTEM, second, mic_active=True)

    ready = arbiter.flush(force=True)

    assert [speech for _source, speech in ready] == [first, second]
    assert arbiter.pending_count == 0


def test_default_arbitration_ms_is_positive():
    assert DEFAULT_ARBITRATION_MS > 0
