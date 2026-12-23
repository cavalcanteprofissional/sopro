"""Testes da trava de instância única e do canal de ativação."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from sopro.app.single_instance import (  # noqa: E402
    SHOW_MESSAGE,
    ActivationServer,
    InstanceLock,
    _QtFileLock,
    instance_key,
    lock_path,
)


def test_instance_key_is_stable_and_mode_specific(tmp_path):
    first = instance_key(tmp_path)
    second = instance_key(tmp_path)

    assert first == second
    assert first != instance_key(tmp_path, demo=True)
    assert instance_key(tmp_path) != instance_key(tmp_path / "outro")
    assert lock_path(tmp_path).name == "sopro.lock"
    assert lock_path(tmp_path, demo=True).name == "sopro-demo.lock"


def test_only_one_instance_can_hold_the_lock(tmp_path):
    first = InstanceLock(tmp_path)
    second = InstanceLock(tmp_path)

    assert first.acquire() is True
    assert second.acquire() is False
    first.release()

    third = InstanceLock(tmp_path)
    assert third.acquire() is True
    third.release()


def test_notify_active_returns_false_without_server(tmp_path):
    assert InstanceLock(tmp_path).notify_active() is False


def test_activation_server_receives_message(tmp_path):
    from PySide6.QtNetwork import QLocalSocket
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication

    QApplication.instance() or QApplication([])
    name = instance_key(tmp_path)
    server = ActivationServer(name)
    assert server.start() is True
    received: list[bool] = []
    server.activated.connect(lambda: received.append(True))

    client = QLocalSocket()
    client.connectToServer(name)
    assert client.state() == QLocalSocket.LocalSocketState.ConnectedState
    client.write(SHOW_MESSAGE)
    client.flush()
    QTest.qWait(200)
    QApplication.processEvents()

    assert received == [True]
    server.stop()


def test_release_is_idempotent(tmp_path):
    lock = InstanceLock(tmp_path)
    assert lock.acquire() is True
    lock.release()
    lock.release()

    second = InstanceLock(tmp_path)
    assert second.acquire() is True
    second.release()


def test_qt_file_lock_recovers_dead_pid(monkeypatch, tmp_path):
    lock = _QtFileLock(lock_path(tmp_path))
    monkeypatch.setattr("sopro.app.single_instance.socket.gethostname", lambda: "my-host")
    monkeypatch.setattr("sopro.app.single_instance._pid_alive", lambda _pid: False)
    monkeypatch.setattr(lock._lock, "tryLock", lambda _timeout=0: False)
    monkeypatch.setattr(lock._lock, "getLockInfo", lambda: (999999, "my-host", "sopro"))
    removed = {"value": False}

    def _remove():
        removed["value"] = True
        return True

    monkeypatch.setattr(lock._lock, "removeStaleLockFile", _remove)
    calls = {"n": 0}

    def _try(_timeout=0):
        calls["n"] += 1
        return calls["n"] > 1

    monkeypatch.setattr(lock._lock, "tryLock", _try)

    assert lock.acquire() is True
    assert removed["value"] is True


def test_qt_file_lock_keeps_live_pid(monkeypatch, tmp_path):
    lock = _QtFileLock(lock_path(tmp_path))
    monkeypatch.setattr("sopro.app.single_instance.socket.gethostname", lambda: "my-host")
    monkeypatch.setattr("sopro.app.single_instance._pid_alive", lambda pid: pid == 4242)
    monkeypatch.setattr(lock._lock, "tryLock", lambda _timeout=0: False)
    monkeypatch.setattr(lock._lock, "getLockInfo", lambda: (4242, "my-host", "sopro"))
    monkeypatch.setattr(lock._lock, "removeStaleLockFile", lambda: (_ for _ in ()).throw(AssertionError("não deve remover lock vivo")))

    assert lock.acquire() is False
