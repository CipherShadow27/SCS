"""RED // EN VIVO para SCS: entrada/salida reales + semaforo Tor/VPN.
Copiar a core/red_en_vivo.py. Sin dependencias, lectura ligera.
Verde=superficie, amarillo=VPN, rojo=Tor, rojo+amarillo=Tor+VPN.

v1.1 (auditoria 2026-12-16): las velocidades se leen SOLO de la
interfaz de la ruta por defecto (/proc/net/route), no sumando todas.
Sumar todas contaba el mismo trafico dos veces con VPN activa
(wlan0 + tunel Proton) y tambien puentes docker. Al cambiar de
interfaz (activar/quitar VPN) la base se reinicia para no inventar
un pico falso.
"""
import re, subprocess, time

def _interfaces():
    """{nombre: (rx_bytes, tx_bytes)} desde /proc/net/dev, sin lo."""
    datos = {}
    try:
        for linea in open("/proc/net/dev"):
            if ":" not in linea:
                continue
            nombre, resto = linea.split(":", 1)
            nombre = nombre.strip()
            if nombre == "lo":
                continue
            campos = resto.split()
            datos[nombre] = (int(campos[0]), int(campos[8]))
    except Exception:
        pass
    return datos

def _iface_por_defecto():
    """Interfaz de la ruta por defecto de menor metrica, o None.
    Lectura de archivo, sin subprocesos: sirve cada segundo."""
    mejor = None
    try:
        for linea in open("/proc/net/route"):
            campos = linea.split()
            # Iface Destination Gateway Flags RefCnt Use Metric ...
            if len(campos) >= 8 and campos[1] == "00000000":
                metrica = int(campos[6])
                if mejor is None or metrica < mejor[0]:
                    mejor = (metrica, campos[0])
    except Exception:
        pass
    return mejor[1] if mejor else None

def _contadores():
    """(rx, tx, interfaz) de la interfaz activa. Si no hay ruta por
    defecto, la interfaz con mas trafico acumulado."""
    ifaces = _interfaces()
    if not ifaces:
        return 0, 0, "?"
    nombre = _iface_por_defecto()
    if nombre not in ifaces:
        nombre = max(ifaces, key=lambda n: sum(ifaces[n]))
    rx, tx = ifaces[nombre]
    return rx, tx, nombre

_PATRON_VPN = re.compile(r"(proton|pvpn|wireguard|^tun\d|^wg\d)", re.I)

def interfaz_fisica():
    """Interfaz fisica (wlan0/eth0...) para el titulo RED // x.
    Con VPN la ruta por defecto es el tunel pvpn...; el titulo debe
    decir por donde sales de verdad, no el nombre del tunel."""
    candidatas=[]
    try:
        for linea in open("/proc/net/route"):
            c=linea.split()
            if len(c)>=8 and c[1]=="00000000" and not _PATRON_VPN.search(c[0]):
                candidatas.append((int(c[6]),c[0]))
    except Exception:
        pass
    if candidatas:
        return min(candidatas)[1]
    return _iface_por_defecto() or "--"

def _run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return ""

def estado_tor_vpn():
    """Revision ligera: proceso Tor Browser, puertos 9150/9151, VPN.
    Llamar cada 3-5 s, no cada segundo: lanza subprocesos.
    VPN = la ruta por defecto sale por el tunel, o una interfaz de
    tunel esta UP. Una interfaz Proton creada pero caida no cuenta."""
    ps = _run(["ps", "-eo", "args"])
    tor = any(
        re.search(r"\.tor-browser/Browser|Tor-Browser/Browser", l)
        and "red_en_vivo" not in l
        for l in ps.splitlines()
    )
    ss = _run(["ss", "-tln"])
    if re.search(r":915[01]\b", ss):
        tor = True
    activa = _iface_por_defecto() or ""
    vpn = bool(_PATRON_VPN.search(activa))
    if not vpn:
        for linea in _run(["ip", "-o", "link"]).splitlines():
            # "5: pvpnksintrf0: <...> state UP ..."
            m = re.match(r"\d+:\s+([^:@]+)", linea)
            if m and _PATRON_VPN.search(m.group(1)) and ("state UP" in linea or "state UNKNOWN" in linea) and "<" in linea and "UP" in linea.split(">")[0]:
                vpn = True
                break
    if tor and vpn:
        return "tor_vpn", "#ff2222", "TOR + VPN"
    if tor:
        return "tor", "#ff2222", "TOR ACTIVO"
    if vpn:
        return "vpn", "#ffcc00", "VPN ACTIVA"
    return "superficie", "#22ff66", "SUPERFICIE"

class RedEnVivo:
    def __init__(self):
        self._rx, self._tx, self.iface = _contadores()
        self._t = time.time()
        self.pico_rx = self.pico_tx = 0.0

    def velocidades(self):
        """KiB/s entrada, salida e interfaz. Llamar cada 1 s.
        Si la interfaz cambio (VPN on/off) o el contador se reinicio,
        ese segundo marca 0 y la base se rehace: sin picos inventados."""
        rx, tx, iface = _contadores()
        ahora = time.time()
        dt = max(ahora - self._t, 0.001)
        if iface != self.iface or rx < self._rx or tx < self._tx:
            vrx = vtx = 0.0
        else:
            vrx = (rx - self._rx) / 1024 / dt
            vtx = (tx - self._tx) / 1024 / dt
        self._rx, self._tx, self._t, self.iface = rx, tx, ahora, iface
        self.pico_rx = max(self.pico_rx, vrx)
        self.pico_tx = max(self.pico_tx, vtx)
        return vrx, vtx, iface

def formato(kib):
    return f"{kib/1024:.2f} MiBps" if kib >= 1024 else f"{kib:.2f} KiBps"

# Historial compartido para el pulso de Genesis
HIST_RX=[0.0]*114; HIST_TX=[0.0]*114
def registrar(vrx,vtx):
    HIST_RX.append(vrx); HIST_RX.pop(0); HIST_TX.append(vtx); HIST_TX.pop(0)
