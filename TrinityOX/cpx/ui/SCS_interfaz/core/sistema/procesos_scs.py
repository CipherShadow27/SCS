# core/procesos_scs.py — Registro de procesos hijos propios de SCS.
# Solo se limpian procesos REGISTRADOS por SCS al lanzarlos (scripts de
# módulos/Génesis, UTIL_DECK incl. transferencia) y verificados como
# hijos directos de este proceso. Nunca procesos ajenos: si el padre ya
# no es SCS, se omite y se declara. Cierre ordenado: SIGTERM al grupo
# propio (start_new_session), espera breve y SIGKILL solo si sigue vivo.
import os
import signal
import threading
import time

_lock = threading.Lock()
_registro = {}  # pid -> {"proc", "nombre", "tipo"}


def registrar(proc, nombre, tipo="script"):
    """Registra un Popen lanzado por SCS. Devuelve el mismo proc."""
    try:
        if proc is not None and getattr(proc, "pid", None):
            with _lock:
                _registro[int(proc.pid)] = {
                    "proc": proc,
                    "nombre": str(nombre or "proceso"),
                    "tipo": str(tipo or "script"),
                }
    except Exception:
        pass
    return proc


def olvidar(proc):
    try:
        with _lock:
            _registro.pop(int(proc.pid), None)
    except Exception:
        pass


def _podar():
    muertos = [pid for pid, datos in _registro.items()
               if datos["proc"].poll() is not None]
    for pid in muertos:
        _registro.pop(pid, None)


def activos():
    """Procesos registrados que siguen vivos: [{nombre, tipo, pid}]."""
    with _lock:
        _podar()
        return [{"nombre": d["nombre"], "tipo": d["tipo"], "pid": pid}
                for pid, d in sorted(_registro.items())]


def _es_hijo_directo(pid):
    """True/False según /proc; None si no se puede verificar."""
    try:
        with open(f"/proc/{int(pid)}/stat", encoding="utf-8") as f:
            campos = f.read().rsplit(") ", 1)[-1].split()
        return int(campos[1]) == os.getpid()  # ppid tras state
    except Exception:
        return None


def _senalar(proc, senal):
    """Señala el grupo SOLO si es grupo propio (pgid == pid, nunca el
    grupo de SCS); si no, solo al proceso registrado."""
    try:
        pgid = os.getpgid(proc.pid)
    except Exception:
        pgid = None
    if pgid is not None and pgid == proc.pid and pgid != os.getpgid(0):
        os.killpg(pgid, senal)
    else:
        proc.send_signal(senal)


def limpiar(timeout=3.0):
    """Cierra ordenadamente los hijos registrados. Reporte honesto:
    cerrados / forzados / omitidos (no verificados como propios) /
    restantes (siguen vivos, p. ej. hijo root de pkexec)."""
    reporte = {"cerrados": [], "forzados": [], "omitidos": [],
               "restantes": []}
    with _lock:
        _podar()
        entradas = list(_registro.values())
    pendientes = []
    for datos in entradas:
        proc, nombre = datos["proc"], datos["nombre"]
        if proc.poll() is not None:
            continue
        if _es_hijo_directo(proc.pid) is False:
            reporte["omitidos"].append(nombre)
            continue
        try:
            _senalar(proc, signal.SIGTERM)
            pendientes.append(datos)
        except Exception:
            reporte["omitidos"].append(nombre)
    limite = time.monotonic() + max(0.1, float(timeout))
    for datos in pendientes:
        proc = datos["proc"]
        try:
            proc.wait(timeout=max(0.05, limite - time.monotonic()))
            reporte["cerrados"].append(datos["nombre"])
        except Exception:
            pass
    for datos in pendientes:
        proc = datos["proc"]
        if proc.poll() is None:
            try:
                _senalar(proc, signal.SIGKILL)
                proc.wait(timeout=1.0)
                reporte["forzados"].append(datos["nombre"])
            except Exception:
                pass
            if proc.poll() is None:
                reporte["restantes"].append(datos["nombre"])
    with _lock:
        _podar()
    return reporte
