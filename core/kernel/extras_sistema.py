# core/extras_sistema.py — Datos reales y ligeros para KERNEL > HARDWARE.
# Solo stdlib, sin privilegios, pensado para correr en un hilo.
# Reglas: dato ilegible = "NO VALIDADO" (nunca inventar); IP/gateway/DNS
# nacen enmascarados; puertos a no-admin solo como conteo.
import os
import platform
import re
import shutil
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

NO_VALIDADO = "NO VALIDADO"
REVELADO_SEGUNDOS = 10


def enmascarar_ip(ip):
    if not ip or ip == NO_VALIDADO:
        return NO_VALIDADO
    partes = str(ip).strip().split(".")
    if len(partes) == 4 and all(p.isdigit() for p in partes):
        return f"{partes[0]}.•••.•••.{partes[3]}"
    texto = str(ip).strip()
    return (texto[:3] + "•••") if len(texto) > 3 else "•••"


class ReveladoTemporal:
    """Valor sensible visible solo REVELADO_SEGUNDOS tras revelarlo."""

    def __init__(self, segundos=REVELADO_SEGUNDOS, reloj=time.monotonic):
        self.segundos = segundos
        self._reloj = reloj
        self._hasta = 0.0

    def revelar(self):
        self._hasta = self._reloj() + self.segundos

    def ocultar(self):
        self._hasta = 0.0

    def visible(self):
        return self._reloj() < self._hasta

    def mostrar(self, valor):
        return valor if self.visible() else enmascarar_ip(valor)


def _cmd(args, timeout=3):
    try:
        r = subprocess.run(args, capture_output=True, text=True,
                           timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def _interfaz_gateway():
    salida = _cmd(["ip", "route", "show", "default"])
    m = re.search(r"default via (\S+) dev (\S+)", salida)
    if m:
        return m.group(2), m.group(1)
    return NO_VALIDADO, NO_VALIDADO


def _dns():
    try:
        for linea in Path("/etc/resolv.conf").read_text(
                encoding="utf-8", errors="ignore").splitlines():
            partes = linea.split()
            if len(partes) == 2 and partes[0] == "nameserver":
                return partes[1]
    except OSError:
        pass
    return NO_VALIDADO


def _latencia(gateway):
    if gateway == NO_VALIDADO:
        return NO_VALIDADO
    salida = _cmd(["ping", "-c", "1", "-W", "1", gateway], timeout=3)
    m = re.search(r"time[=<]([\d.]+)\s*ms", salida)
    return f"{float(m.group(1)):.0f} ms" if m else NO_VALIDADO


def _trafico(interfaz, base):
    """Acumulado desde que se abrió SCS (base = lectura inicial)."""
    try:
        for linea in Path("/proc/net/dev").read_text(
                encoding="utf-8", errors="ignore").splitlines():
            if ":" not in linea:
                continue
            nombre, resto = linea.split(":", 1)
            if nombre.strip() == interfaz:
                campos = resto.split()
                rx, tx = int(campos[0]), int(campos[8])
                if base is None:
                    return (rx, tx), "desde ahora"
                def fmt(n):
                    n = max(0, n)
                    return (f"{n/1048576:.1f} MiB" if n >= 1048576
                            else f"{n/1024:.0f} KiB")
                return base, f"↓ {fmt(rx-base[0])} · ↑ {fmt(tx-base[1])}"
    except Exception:
        pass
    return base, NO_VALIDADO


def _puertos():
    salida = _cmd(["ss", "-tulnH"])
    if not salida:
        return NO_VALIDADO, []
    locales, expuestos, detalle = 0, 0, []
    for linea in salida.splitlines():
        campos = linea.split()
        if len(campos) < 5:
            continue
        local = campos[4]
        puerto = local.rsplit(":", 1)[-1]
        if local.startswith(("127.", "[::1]", "::1")):
            locales += 1
        else:
            expuestos += 1
        detalle.append(f"{campos[0]} {local}")
    return (f"{locales} solo-localhost · {expuestos} expuestos",
            sorted(set(detalle)))


def _ufw():
    salida = _cmd(["ufw", "status"])
    if not salida:
        return NO_VALIDADO
    if "inactive" in salida or "inactivo" in salida:
        return "Inactivo"
    if "active" in salida or "activo" in salida:
        return "Activo"
    return NO_VALIDADO


def _servicios_fallidos():
    salida = _cmd(["systemctl", "--failed", "--no-legend", "--plain"])
    if salida == "" and not shutil.which("systemctl"):
        return NO_VALIDADO
    nombres = [l.split()[0] for l in salida.splitlines() if l.split()]
    return f"{len(nombres)}" + (f": {', '.join(nombres[:4])}" if nombres else "")


def _uptime_kernel():
    try:
        seg = int(float(Path("/proc/uptime").read_text().split()[0]))
        up = f"{seg//3600} h {(seg%3600)//60} min"
    except Exception:
        up = NO_VALIDADO
    return up, platform.release() or NO_VALIDADO


def _disco_ram(raiz):
    try:
        uso = shutil.disk_usage(str(raiz))
        disco = (f"{uso.used/uso.total*100:.0f}% usado · "
                 f"{uso.free/1073741824:.1f} GiB libres")
    except Exception:
        disco = NO_VALIDADO
    ram = NO_VALIDADO
    try:
        datos = {}
        for linea in Path("/proc/meminfo").read_text().splitlines():
            if ":" in linea:
                k, v = linea.split(":", 1)
                datos[k] = int(v.split()[0])
        total, disp = datos["MemTotal"], datos["MemAvailable"]
        ram = (f"{(total-disp)/total*100:.0f}% usada · "
               f"{disp/1048576:.1f} GiB disponibles")
    except Exception:
        pass
    return disco, ram


def _actualizaciones():
    salida = _cmd(["apt", "list", "--upgradable"], timeout=8)
    if not salida:
        return NO_VALIDADO
    lineas = [l for l in salida.splitlines() if "/" in l]
    return str(len(lineas))


def _ip_publica():
    try:
        with urllib.request.urlopen("https://api.ipify.org", timeout=4) as r:
            ip = r.read().decode("utf-8", "ignore").strip()
            return ip or NO_VALIDADO
    except Exception:
        return NO_VALIDADO


def estado_ia(raiz):
    """Nube: llave presente (solo sí/no) + alcance HTTPS. Local: Ollama."""
    llave = bool(os.environ.get("GROQ_API_KEY")
                 or os.environ.get("SCS_LLM_API_KEY"))
    if not llave:
        try:
            texto = (Path(raiz) / ".env").read_text(
                encoding="utf-8", errors="ignore")
            llave = bool(re.search(
                r"^(GROQ_API_KEY|SCS_LLM_API_KEY)=.+", texto, re.M))
        except OSError:
            pass
    nube = "sin llave configurada"
    if llave:
        try:
            req = urllib.request.Request(
                "https://api.groq.com", method="HEAD")
            urllib.request.urlopen(req, timeout=3)
            nube = "en línea"
        except Exception as e:
            # 401/404 también prueban alcance; solo la red caída no.
            nube = ("en línea" if getattr(e, "code", None)
                    else "sin conexión (respaldo local activo)")
    local = "sin conexión"
    try:
        with urllib.request.urlopen(
                "http://127.0.0.1:11434/api/tags", timeout=2) as r:
            if r.status == 200:
                local = "en línea"
    except Exception:
        pass
    return nube, local


def datos_sistema(raiz, base_trafico=None):
    interfaz, gateway = _interfaz_gateway()
    tipo = ("Wi-Fi" if interfaz.startswith(("wl", "wlan"))
            else "Ethernet" if interfaz.startswith(("en", "eth"))
            else NO_VALIDADO)
    base, trafico = _trafico(interfaz, base_trafico)
    puertos, detalle = _puertos()
    uptime, kernel = _uptime_kernel()
    disco, ram = _disco_ram(raiz)
    return {
        "interfaz": (f"{interfaz} · {tipo}" if interfaz != NO_VALIDADO
                     else NO_VALIDADO),
        "gateway": gateway, "dns": _dns(),
        "latencia": _latencia(gateway), "trafico": trafico,
        "base_trafico": base, "puertos": puertos,
        "puertos_detalle": detalle, "ufw": _ufw(),
        "servicios_fallidos": _servicios_fallidos(),
        "uptime": uptime, "kernel": kernel, "disco": disco,
        "ram": ram, "actualizaciones": _actualizaciones(),
        "ip_publica": _ip_publica(),
    }


def leer_logs(raiz, max_lineas=60):
    """Registro vigente por modificación, nunca por nombre alfabético."""
    try:
        from core.kernel import kernel_salud
        return kernel_salud.leer_logger(
            raiz, "debug", False, max_lineas)[0]
    except Exception:
        carpeta = Path(raiz) / "logs"
        if not carpeta.is_dir():
            return "Sin carpeta de registros todavía. NO VALIDADO."
        candidatos = []
        for ruta in carpeta.glob("*.log"):
            try:
                candidatos.append((ruta.stat().st_mtime, ruta))
            except OSError:
                continue
        if not candidatos:
            return "Sin archivos de registro todavía. NO VALIDADO."
        _mtime, ruta = max(candidatos, key=lambda par: par[0])
        try:
            lineas = ruta.read_text(
                encoding="utf-8", errors="ignore").splitlines()[-max_lineas:]
        except OSError:
            return f"{ruta.name}: NO VALIDADO al leer."
        return f"== {ruta.name} ==\n" + "\n".join(lineas)
