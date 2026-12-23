"""Trava de instância única e ativação da janela já aberta.

No Windows a trava é um mutex nomeado de sessão (``Local\\...``): atômico e
liberado pelo SO em caso de crash/kill, sem lock órfão e sem expiração por tempo.
Em outros sistemas usa ``QLockFile`` com tempo de obsolescência desativado e
recuperação conservadora apenas para lock órfão (mesmo host, PID morto).

A segunda execução não abre banco, não carrega modelo e não cria bandeja —
apenas avisa a instância existente para trazer o hub para frente (via
``QLocalServer``) e encerra.

O modo ``--demo`` usa uma trava separada (decisão D4.2): a demonstração pode
rodar ao lado do app principal, mas não duplicada.
"""

from __future__ import annotations

import ctypes
import hashlib
import os
import socket
from pathlib import Path

from PySide6.QtCore import QLockFile, QObject, Signal
from PySide6.QtNetwork import QLocalServer, QLocalSocket

SHOW_MESSAGE = b"show"
ACK_MESSAGE = b"ok"
LOCK_FILENAME = "sopro.lock"
DEMO_LOCK_FILENAME = "sopro-demo.lock"
_ERROR_ALREADY_EXISTS = 183


def instance_key(home: str | Path, demo: bool = False) -> str:
    """Nome estável (e específico do usuário/pasta) do canal de ativação."""
    mode = "demo" if demo else "app"
    resolved = str(Path(home).resolve())
    digest = hashlib.sha256(resolved.encode("utf-8")).hexdigest()[:16]
    return f"sopro-{mode}-{digest}"


def lock_path(home: str | Path, demo: bool = False) -> Path:
    return Path(home) / (DEMO_LOCK_FILENAME if demo else LOCK_FILENAME)


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return True
    return True


class _WindowsMutexLock:
    def __init__(self, name: str) -> None:
        self._name = f"Local\\{name}"
        self._handle: int | None = None
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateMutexW.argtypes = [
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_wchar_p,
        ]
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        kernel32.ReleaseMutex.argtypes = [ctypes.c_void_p]
        kernel32.ReleaseMutex.restype = ctypes.c_int
        kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
        kernel32.CloseHandle.restype = ctypes.c_int
        self._kernel32 = kernel32

    def acquire(self) -> bool:
        if self._handle:
            return True
        handle = self._kernel32.CreateMutexW(None, False, self._name)
        if not handle:
            return False
        last = ctypes.get_last_error()
        if last == _ERROR_ALREADY_EXISTS:
            self._kernel32.CloseHandle(handle)
            return False
        self._handle = int(handle)
        return True

    def release(self) -> None:
        handle = self._handle
        self._handle = None
        if not handle:
            return
        try:
            self._kernel32.ReleaseMutex(handle)
        finally:
            self._kernel32.CloseHandle(handle)


class _QtFileLock:
    """Fallback com QLockFile: sem expiração por tempo, só recupera órfão morto."""

    def __init__(self, path: Path) -> None:
        self._lock = QLockFile(str(path))
        self._lock.setStaleLockTime(2_147_483_647)

    def acquire(self) -> bool:
        if self._lock.tryLock(0):
            return True
        return self._recover_orphan_and_retry()

    def _recover_orphan_and_retry(self) -> bool:
        try:
            pid, hostname, _appname = self._lock.getLockInfo()
        except Exception:
            return False
        if not pid or not hostname:
            return False
        if hostname != socket.gethostname():
            return False
        if _pid_alive(int(pid)):
            return False
        if not self._lock.removeStaleLockFile():
            return False
        return self._lock.tryLock(0)

    def release(self) -> None:
        if self._lock.isLocked():
            self._lock.unlock()


class InstanceLock:
    """Trava de instância única (pode ser usada antes do ``QApplication``)."""

    def __init__(self, home: str | Path, demo: bool = False) -> None:
        self.name = instance_key(home, demo)
        if os.name == "nt":
            self._lock = _WindowsMutexLock(self.name)
        else:
            self._lock = _QtFileLock(lock_path(home, demo))

    def acquire(self) -> bool:
        """Tenta adquirir a trava; ``True`` se esta é a instância principal."""
        return bool(self._lock.acquire())

    def release(self) -> None:
        """Libera a trava (idempotente)."""
        try:
            self._lock.release()
        except Exception:
            pass

    def notify_active(self) -> bool:
        """Pede à instância existente para mostrar o hub; ``False`` se sumiu."""
        socket = QLocalSocket()
        connected = False
        for _attempt in range(5):
            socket.connectToServer(self.name)
            if socket.waitForConnected(400):
                connected = True
                break
            socket.abort()
        if not connected:
            return False
        socket.write(SHOW_MESSAGE)
        socket.flush()
        socket.waitForBytesWritten(400)
        socket.waitForReadyRead(300)
        socket.disconnectFromServer()
        return True


class ActivationServer(QObject):
    """Escuta o canal local e emite ``activated`` quando outra instância chega."""

    activated = Signal()

    def __init__(self, name: str, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._name = name
        self._server = QLocalServer(self)
        self._server.newConnection.connect(self._accept)

    def start(self) -> bool:
        QLocalServer.removeServer(self._name)
        return self._server.listen(self._name)

    def stop(self) -> None:
        self._server.close()

    def _accept(self) -> None:
        while self._server.hasPendingConnections():
            connection = self._server.nextPendingConnection()
            connection.readyRead.connect(
                lambda conn=connection: self._read(conn)
            )
            connection.disconnected.connect(connection.deleteLater)
            if connection.bytesAvailable():
                self._read(connection)

    def _read(self, connection: QLocalSocket) -> None:
        if SHOW_MESSAGE in bytes(connection.readAll()):
            self.activated.emit()
            connection.write(ACK_MESSAGE)
            connection.flush()
