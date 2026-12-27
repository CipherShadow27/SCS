import random
import tkinter as tk
import customtkinter as ctk


class MiniSparkline(ctk.CTkFrame):
    """Micro-historial en tiempo real para CPU / RAM."""

    def __init__(self, master, width=166, height=18, color="#00ff66"):
        super().__init__(master, fg_color="transparent")
        self.w, self.h, self.color = width, height, color
        self.puntos = [5] * 22
        self.cv = tk.Canvas(self, width=width, height=height, bg="#080a0e", highlightthickness=0)
        self.cv.pack()

    def push_valor(self, pct: float, color: str = None):
        if color:
            self.color = color
        self.puntos.append(max(2.0, min(98.0, float(pct))))
        self.puntos.pop(0)
        self._dibujar()

    def _dibujar(self):
        if not self.winfo_exists():
            return
        self.cv.delete("all")
        step = self.w / (len(self.puntos) - 1)
        coords = []
        for i, val in enumerate(self.puntos):
            x = i * step
            y = self.h - 2 - int((val / 100.0) * (self.h - 4))
            coords.extend([x, y])
        if len(coords) >= 4:
            self.cv.create_line(*coords, fill=self.color, width=1.5, smooth=True)
            self.cv.create_oval(
                coords[-2] - 2,
                coords[-1] - 2,
                coords[-2] + 2,
                coords[-1] + 2,
                fill="#ffffff",
                outline=self.color,
            )


class NetPacketBus(ctk.CTkFrame):
    """Bus bidireccional de paquetes (Rx descarga -> derecha, Tx subida <- izquierda)."""

    def __init__(self, master, width=166, height=22, rx_color="#00ff66", tx_color="#38bdf8"):
        super().__init__(master, fg_color="transparent")
        self.w, self.h = width, height
        self.rx_color = rx_color
        self.tx_color = tx_color
        self.rx_speed = 0.0
        self.tx_speed = 0.0
        self._running = True

        self.cv = tk.Canvas(self, width=width, height=height, bg="#080a0e", highlightthickness=0)
        self.cv.pack()

        self.rx_pkts = [[random.randint(0, width), random.randint(8, 18)] for _ in range(3)]
        self.tx_pkts = [[random.randint(0, width), random.randint(8, 18)] for _ in range(3)]
        self._animar()

    def set_traffic(self, rx_kbps: float, tx_kbps: float, rx_color: str = None):
        self.rx_speed = max(0.0, float(rx_kbps))
        self.tx_speed = max(0.0, float(tx_kbps))
        if rx_color:
            self.rx_color = rx_color

    def _animar(self):
        if not self._running or not self.winfo_exists():
            return
        self.cv.delete("all")
        y_rx, y_tx = 6, self.h - 6

        self.cv.create_line(4, y_rx, self.w - 4, y_rx, fill="#141821", width=1)
        self.cv.create_line(4, y_tx, self.w - 4, y_tx, fill="#141821", width=1)

        # Carril Rx (Descarga ->)
        if self.rx_speed > 0.15:
            vel_rx = min(8.5, 1.8 + (self.rx_speed / 8.0))
            for p in self.rx_pkts:
                x1, x2 = max(4, int(p[0])), min(self.w - 4, int(p[0] + p[1]))
                if x2 > x1:
                    self.cv.create_line(x1, y_rx, x2, y_rx, fill=self.rx_color, width=2, capstyle="round")
                    self.cv.create_oval(x2 - 1, y_rx - 1, x2 + 2, y_rx + 2, fill="#ffffff", outline="")
                p[0] += vel_rx
                if p[0] > self.w:
                    p[0] = -p[1]
        else:
            cx = self.w // 2
            self.cv.create_rectangle(cx - 5, y_rx - 1, cx + 5, y_rx + 1, fill="#242936", outline="")

        # Carril Tx (Subida <-)
        if self.tx_speed > 0.15:
            vel_tx = min(8.5, 1.8 + (self.tx_speed / 5.0))
            for p in self.tx_pkts:
                x1, x2 = max(4, int(p[0])), min(self.w - 4, int(p[0] + p[1]))
                if x2 > x1:
                    self.cv.create_line(x1, y_tx, x2, y_tx, fill=self.tx_color, width=2, capstyle="round")
                    self.cv.create_oval(x1 - 2, y_tx - 1, x1 + 1, y_tx + 2, fill="#ffffff", outline="")
                p[0] -= vel_tx
                if p[0] + p[1] < 0:
                    p[0] = self.w
        else:
            cx = self.w // 2
            self.cv.create_rectangle(cx - 5, y_tx - 1, cx + 5, y_tx + 1, fill="#242936", outline="")

        self.after(45, self._animar)

    def stop(self):
        self._running = False
