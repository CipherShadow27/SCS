import math
import time

class NetActivitySensor:
    """Lee tráfico RX/TX en Linux (/proc/net/dev) y devuelve una carga suavizada [0.0..1.0]."""

    def __init__(self, iface_filter: str | None = None):
        self.iface_filter = iface_filter  # None = todas excepto 'lo', o ej. 'tun0', 'eth0', 'wlan0'
        self._last_bytes = self._read_bytes()
        self._last_time = time.monotonic()
        self.load = 0.0
        self.bps = 0.0

    def _read_bytes(self) -> int:
        total = 0
        try:
            with open("/proc/net/dev", "r") as f:
                for line in f.readlines()[2:]:
                    parts = line.split(":")
                    if len(parts) != 2:
                        continue
                    iface = parts[0].strip()
                    if iface == "lo":
                        continue
                    if self.iface_filter and iface != self.iface_filter:
                        continue
                    fields = parts[1].split()
                    total += int(fields[0]) + int(fields[8])
        except Exception:
            pass
        return total

    def update(self, peak_kbps: float = 350.0) -> float:
        now = time.monotonic()
        dt = now - self._last_time
        if dt >= 0.25:
            curr = self._read_bytes()
            self.bps = max(0, curr - self._last_bytes) / dt
            self._last_bytes = curr
            self._last_time = now
            kbps = self.bps / 1024.0
            target = min(1.0, math.log1p(kbps) / math.log1p(peak_kbps))
        else:
            target = self.load

        self.load += (target - self.load) * 0.18
        return self.load

    def feed_network_telemetry(self, rx_kibps: float, tx_kibps: float, peak_kbps: float = 350.0):
        """Recibe directamente los KiBps calculados por el dock de TrinityOX."""
        total_kbps = max(0.0, rx_kibps + tx_kibps)
        target = min(1.0, math.log1p(total_kbps) / math.log1p(peak_kbps))
        # Guarda el objetivo para suavizarlo en _animate()
        self._external_net_target = target
