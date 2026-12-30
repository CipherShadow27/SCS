"""
============================================================
BIGSHADOW LABS | CerberOX
------------------------------------------------------------
Module:  CerberOX Engine
Version: 0.1.0-beta
------------------------------------------------------------
@Author:  CypherWolf
@Module:     main.py
@Description: Nunca se cansa de casar es como si siempre tuviera hambre.por lo que su  flujo de sangre es igual para los datos  y al streaming constante de telemetria
============================================================
"""
from datetime import datetime
import math
import random
import customtkinter as ctk
import tkinter as tk
from core.ui.enters.scs_turns import PALETA, get_shift_info


class CerberusDaemon(tk.Canvas):
    """
    Widget animable del núcleo holográfico neuronal de CerberOX / SCS (v3).
    """
    MODES = [
        "REPOSO", "DESCONEXION", "ESCANEO", "ALERTA", "CUARENTENA",
        "TOR", "VPN", "TOR/VPN", "CARGA", "GLITCH"
    ]

    def __init__(self, master, size=540, bg="#000000", **kwargs):
        super().__init__(master, width=size, height=size, bg=bg, highlightthickness=0, **kwargs)
        self.size = size
        self.cx = size / 2
        self.cy = size / 2
        self.angle = 0.0
        self.mode = "REPOSO"
        self.forced_shift = None  # None = reloj real | "MANANA" | "TARDE" | "NOCHE"
        self.running = True
        self.speed_map = {
            "REPOSO": 0.020,
            "DESCONEXION": 0.018,
            "ESCANEO": 0.052,
            "ALERTA": 0.115,
            "CUARENTENA": 0.042,
            "TOR": 0.048,
            "VPN": 0.048,
            "TOR/VPN": 0.058,
            "CARGA": 0.085,
            "GLITCH": 0.16,
        }
        self._animate()

    def set_mode(self, mode: str):
        if mode in self.speed_map:
            self.mode = mode

    def set_forced_shift(self, shift: str | None):
        """Permite simular MAÑANA, TARDE o NOCHE, o volver al reloj real (None)."""
        self.forced_shift = shift

    def get_current_shift(self) -> tuple[str, str, str]:
        """Devuelve (turno, agente, color_etiqueta) según reloj o simulación."""
        if self.forced_shift == "MANANA":
            return "MAÑANA (06-12)", "PrimeNodeX", PALETA["pnx"]["activo"]
        elif self.forced_shift == "TARDE":
            return "TARDE (12-19)", "XentinelX", PALETA["xnx"]["activo"]
        elif self.forced_shift == "NOCHE":
            return "NOCHE (19-06)", "CypherX", PALETA["cpx"]["activo"]

        hora = datetime.now().hour
        if 6 <= hora < 12:
            return "MAÑANA (06-12)", "PrimeNodeX", PALETA["pnx"]["activo"]
        elif 12 <= hora < 19:
            return "TARDE (12-19)", "XentinelX", PALETA["xnx"]["activo"]
        else:
            return "NOCHE (19-06)", "CypherX", PALETA["cpx"]["activo"]

    def _get_palette(self):
        m = self.mode
        if m == "REPOSO":
            turno, _, _ = self.get_current_shift()
            if "MAÑANA" in turno:
                # Mañana: verde dominante + anillos azules, base azul y exterior naranja/amarillo
                return {
                    "ext1": "#ff9e00", "ext2": "#ffd60a", "ticks": "#ffaa00",
                    "sphere": "#00b4d8", "grid": "#005f73",
                    "orbit_base1": "#00e5ff", "orbit_base2": "#0096c7", "orbit_base3": "#00b4d8",
                    "prime": "#4DFF88", "xentinel": "#00e5ff", "cypher": "#10B981", "cypher_sub": "#00b4d8",
                    "synapse_line": "#10B981",
                    "nodes": ["#4DFF88", "#00e5ff", "#10B981"],
                    "hud": ["#4DFF88", "#00e5ff", "#10B981", "#00b4d8", "#4DFF88", "#ffd60a"],
                    "core": ["#0B1D16", "#10B981", "#4DFF88"],
                    "label": "#4DFF88",
                }
            elif "TARDE" in turno:
                # Tarde: dominante morado, estructura base azul y exterior naranja/amarillo
                return {
                    "ext1": "#ff9e00", "ext2": "#ffd60a", "ticks": "#ffaa00",
                    "sphere": "#00b4d8", "grid": "#005f73",
                    "orbit_base1": "#00e5ff", "orbit_base2": "#0096c7", "orbit_base3": "#8B5CF6",
                    "prime": "#8B5CF6", "xentinel": "#C86BFF", "cypher": "#A64DFF", "cypher_sub": "#00e5ff",
                    "synapse_line": "#8B5CF6",
                    "nodes": ["#C86BFF", "#8B5CF6", "#00e5ff"],
                    "hud": ["#C86BFF", "#8B5CF6", "#00e5ff", "#A64DFF", "#C86BFF", "#ffd60a"],
                    "core": ["#170F2B", "#8B5CF6", "#C86BFF"],
                    "label": "#C86BFF",
                }
            else:
                # Noche: dominante rojo, estructura base azul y exterior naranja/amarillo
                return {
                    "ext1": "#ff9e00", "ext2": "#ffd60a", "ticks": "#ffaa00",
                    "sphere": "#00b4d8", "grid": "#005f73",
                    "orbit_base1": "#00e5ff", "orbit_base2": "#0096c7", "orbit_base3": "#EF4444",
                    "prime": "#EF4444", "xentinel": "#00e5ff", "cypher": "#E61938", "cypher_sub": "#D92C22",
                    "synapse_line": "#EF4444",
                    "nodes": ["#E61938", "#EF4444", "#00e5ff"],
                    "hud": ["#E61938", "#EF4444", "#00e5ff", "#D92C22", "#E61938", "#ffd60a"],
                    "core": ["#210B0B", "#EF4444", "#E61938"],
                    "label": "#E61938",
                }

        elif m == "DESCONEXION":
            return {
                "ext1": "#00d4ff", "ext2": "#0077b6", "ticks": "#005f73",
                "sphere": "#0096c7", "grid": "#004e64",
                "orbit_base1": "#00e5ff", "orbit_base2": "#00b4d8", "orbit_base3": "#0077b6",
                "prime": "#0096c7", "xentinel": "#00b4d8", "cypher": "#66101f", "cypher_sub": "#4a0c18",
                "synapse_line": "#005f73",
                "nodes": ["#00e5ff", "#00b4d8", "#7a1c28"],
                "hud": ["#00e5ff", "#0096c7", "#00b4d8", "#7a1c28", "#00d4ff", "#4a0c18"],
                "core": ["#005f73", "#00e5ff", "#e0fbfc"],
                "label": "#00e5ff",
            }
        elif m == "ESCANEO":
            return {
                "ext1": "#ffee00", "ext2": "#00ff88", "ticks": "#9ef01a",
                "sphere": "#38b000", "grid": "#1a5319",
                "orbit_base1": "#00ff88", "orbit_base2": "#ccff00", "orbit_base3": "#70e000",
                "prime": "#00ff88", "xentinel": "#ffee00", "cypher": "#9ef01a", "cypher_sub": "#ccff00",
                "synapse_line": "#2b9348",
                "nodes": ["#00ff88", "#ffee00", "#9ef01a"],
                "hud": ["#00ff88", "#ffee00", "#70e000", "#ccff00", "#00ff88", "#ffd60a"],
                "core": ["#007200", "#ccff00", "#ffffea"],
                "label": "#aaff00",
            }
        elif m == "ALERTA":
            return {
                "ext1": "#ff0000", "ext2": "#b30000", "ticks": "#800000",
                "sphere": "#ff2a2a", "grid": "#590000",
                "orbit_base1": "#ff1744", "orbit_base2": "#d50000", "orbit_base3": "#ff5252",
                "prime": "#ff0000", "xentinel": "#d50000", "cypher": "#ff1744", "cypher_sub": "#ff5252",
                "synapse_line": "#800000",
                "nodes": ["#ff0000", "#ff2a2a", "#ff5252"],
                "hud": ["#ff0000", "#d50000", "#ff1744", "#b30000", "#ff2a2a", "#ff5252"],
                "core": ["#800000", "#ff1744", "#ffe5e5"],
                "label": "#ff1744",
            }
        elif m == "CUARENTENA":
            return {
                "ext1": "#ffd60a", "ext2": "#ff2a2a", "ticks": "#00b4d8",
                "sphere": "#0096c7", "grid": "#004e64",
                "orbit_base1": "#00e5ff", "orbit_base2": "#ffd60a", "orbit_base3": "#ff2a2a",
                "prime": "#ffd60a", "xentinel": "#00b4d8", "cypher": "#ff2a2a", "cypher_sub": "#ffd60a",
                "synapse_line": "#0077b6",
                "nodes": ["#ffd60a", "#ff2a2a", "#00e5ff"],
                "hud": ["#ffd60a", "#ff2a2a", "#00e5ff", "#ffd60a", "#ff2a2a", "#00b4d8"],
                "core": ["#0077b6", "#ffd60a", "#fff3b0"],
                "label": "#ffd60a",
            }
        elif m == "TOR":
            return {
                "ext1": "#ff2a2a", "ext2": "#00f0ff", "ticks": "#00e5ff",
                "sphere": "#00f5ff", "grid": "#00b4d8",
                "orbit_base1": "#00f5ff", "orbit_base2": "#00d4ff", "orbit_base3": "#00e5ff",
                "prime": "#ff2a2a", "xentinel": "#ff1744", "cypher": "#ff2a2a", "cypher_sub": "#ff5555",
                "synapse_line": "#ff1744",
                "nodes": ["#ff2a2a", "#ff1744", "#ff4d4d"],
                "hud": ["#00f5ff", "#ff2a2a", "#ff1744", "#ff2a2a", "#00e5ff", "#ff1744"],
                "core": ["#0077b6", "#00f5ff", "#ffffff"],
                "label": "#ff2a2a",
            }
        elif m == "VPN":
            return {
                "ext1": "#ffd60a", "ext2": "#00f0ff", "ticks": "#00e5ff",
                "sphere": "#00f5ff", "grid": "#00b4d8",
                "orbit_base1": "#00f5ff", "orbit_base2": "#00d4ff", "orbit_base3": "#00e5ff",
                "prime": "#ffd60a", "xentinel": "#ffee00", "cypher": "#ffd60a", "cypher_sub": "#fff3b0",
                "synapse_line": "#ffd60a",
                "nodes": ["#ffd60a", "#ffee00", "#ffea00"],
                "hud": ["#00f5ff", "#ffd60a", "#ffee00", "#ffd60a", "#00e5ff", "#ffee00"],
                "core": ["#0077b6", "#00f5ff", "#ffffff"],
                "label": "#ffd60a",
            }
        elif m == "TOR/VPN":
            return {
                "ext1": "#ffd60a", "ext2": "#00f0ff", "ticks": "#ff2a2a",
                "sphere": "#00f5ff", "grid": "#00b4d8",
                "orbit_base1": "#00f5ff", "orbit_base2": "#00d4ff", "orbit_base3": "#00e5ff",
                "prime": "#ffd60a", "xentinel": "#ffee00", "cypher": "#ff1744", "cypher_sub": "#ffd60a",
                "synapse_line": "#ff1744",
                "nodes": ["#ff1744", "#ff2a2a", "#ffd60a"],
                "hud": ["#ffd60a", "#ffee00", "#ffd60a", "#ffee00", "#ff1744", "#ffd60a"],
                "core": ["#0077b6", "#00f5ff", "#ffffff"],
                "label": "#ff9e00",
            }
        elif m == "CARGA":
            return {
                "ext1": "#ff8800", "ext2": "#ffd60a", "ticks": "#ffaa00",
                "sphere": "#00e5ff", "grid": "#0096c7",
                "orbit_base1": "#00e5ff", "orbit_base2": "#00d4ff", "orbit_base3": "#00b4d8",
                "prime": "#00ff88", "xentinel": "#b5179e", "cypher": "#ff2a2a", "cypher_sub": "#ff9e00",
                "synapse_line": "#00b4d8",
                "nodes": ["#00ff88", "#b5179e", "#ff2a2a"],
                "hud": ["#ff9e00", "#ffd60a", "#00e5ff", "#b5179e", "#00ff88", "#ff2a2a"],
                "core": ["#0077b6", "#00f5ff", "#ffffff"],
                "label": "#ff9e00",
            }
        else:  # GLITCH
            glitch_pool = ["#ff0055", "#00ff88", "#00e5ff", "#ffd60a", "#b5179e", "#ff2a2a", "#ffffff"]
            rc = lambda: random.choice(glitch_pool)
            return {
                "ext1": rc(), "ext2": rc(), "ticks": rc(),
                "sphere": rc(), "grid": rc(),
                "orbit_base1": rc(), "orbit_base2": rc(), "orbit_base3": rc(),
                "prime": rc(), "xentinel": rc(), "cypher": rc(), "cypher_sub": rc(),
                "synapse_line": rc(),
                "nodes": [rc(), rc(), rc()],
                "hud": [rc() for _ in range(6)],
                "core": [rc(), rc(), "#ffffff"],
                "label": rc(),
            }

    def _draw_tilted_ellipse(self, rx, ry, tilt_deg, color, width=2, steps=76, glow=False, dash=None, jitter=0):
        tilt = math.radians(tilt_deg)
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        points = []
        for i in range(steps + 1):
            theta = (2 * math.pi * i) / steps
            jx = random.uniform(-jitter, jitter) if jitter else 0
            jy = random.uniform(-jitter, jitter) if jitter else 0
            x0 = rx * math.cos(theta)
            y0 = ry * math.sin(theta)
            x = self.cx + x0 * cos_t - y0 * sin_t + jx
            y = self.cy + x0 * sin_t + y0 * cos_t + jy
            points.extend([x, y])

        if glow:
            self.create_line(points, fill=color, width=width + 4, smooth=True, stipple="gray25")
        self.create_line(points, fill=color, width=width, smooth=True, dash=dash)

    def _draw_degree_ticks(self, radius, count=48, length=6, color="#005f73", phase=0.0):
        for i in range(count):
            a = phase + (2 * math.pi * i) / count
            x1 = self.cx + math.cos(a) * radius
            y1 = self.cy + math.sin(a) * radius
            tick_len = length * 1.8 if i % 3 == 0 else length
            x2 = self.cx + math.cos(a) * (radius + tick_len)
            y2 = self.cy + math.sin(a) * (radius + tick_len)
            self.create_line(x1, y1, x2, y2, fill=color, width=1.3)

    def _draw_neural_nodes(self, radius, count, pal, is_glitch=False):
        nodes = []
        for i in range(count):
            if is_glitch and random.random() < 0.45:
                continue
            a = self.angle * 0.38 + (2 * math.pi * i) / count
            nx = self.cx + math.cos(a) * radius
            ny = self.cy + math.sin(a) * radius
            nodes.append((nx, ny))
            self.create_line(self.cx, self.cy, nx, ny, fill=pal["synapse_line"], width=1.1)
            r_node = 3.2 + math.sin(self.angle * 2.5 + i) * 1.3
            node_color = pal["nodes"][i % len(pal["nodes"])]
            self.create_oval(nx - r_node, ny - r_node, nx + r_node, ny + r_node,
                            fill=node_color, outline="")

        for i in range(len(nodes)):
            if is_glitch and random.random() < 0.55:
                continue
            x1, y1 = nodes[i]
            x2, y2 = nodes[(i + 1) % len(nodes)]
            self.create_line(x1, y1, x2, y2, fill=pal["synapse_line"], width=0.9)

    def _draw_bubble_shield(self, s, color, rot_deg):
        r = 212 * s
        for offset in (0, 120, 240):
            self.create_arc(self.cx - r, self.cy - r, self.cx + r, self.cy + r,
                            start=rot_deg + offset, extent=95, style="arc",
                            outline=color, width=2.8)
        self._draw_tilted_ellipse(212 * s, 195 * s, rot_deg * 0.6, color, width=1.5, dash=(18, 12))

    def _draw_glitch_artifacts(self, s):
        for _ in range(random.randint(6, 12)):
            y = random.uniform(40 * s, self.size - 40 * s)
            x1 = random.uniform(10 * s, self.size * 0.4)
            x2 = x1 + random.uniform(80 * s, 320 * s)
            col = random.choice(["#ff0055", "#00ff88", "#00e5ff", "#ffd60a", "#ffffff"])
            self.create_line(x1, y, x2, y, fill=col, width=random.uniform(1, 3))

    def _animate(self):
        if not self.running:
            return

        self.delete("all")
        s = self.size / 560.0
        deg = math.degrees(self.angle)
        pal = self._get_palette()
        is_glitch = (self.mode == "GLITCH")
        jitter = 4.0 * s if is_glitch else 0

        dir_ext1 = 1.6 if self.mode in ("CARGA", "GLITCH") else 0.18
        dir_ext2 = -2.2 if self.mode in ("CARGA", "GLITCH") else -0.14
        self._draw_degree_ticks(244 * s, count=48, length=5 * s, color=pal["ticks"], phase=self.angle * dir_ext1)
        r_ext1, r_ext2 = 236 * s, 224 * s
        self.create_arc(self.cx - r_ext1, self.cy - r_ext1, self.cx + r_ext1, self.cy + r_ext1,
                        start=deg * dir_ext1 * 2, extent=140, style="arc", outline=pal["ext1"], width=3)
        self.create_arc(self.cx - r_ext1, self.cy - r_ext1, self.cx + r_ext1, self.cy + r_ext1,
                        start=deg * dir_ext1 * 2 + 180, extent=140, style="arc", outline=pal["ext1"], width=3)
        self.create_arc(self.cx - r_ext2, self.cy - r_ext2, self.cx + r_ext2, self.cy + r_ext2,
                        start=deg * dir_ext2 * 2, extent=120, style="arc", outline=pal["ext2"], width=2.2)
        self.create_arc(self.cx - r_ext2, self.cy - r_ext2, self.cx + r_ext2, self.cy + r_ext2,
                        start=deg * dir_ext2 * 2 + 180, extent=120, style="arc", outline=pal["ext2"], width=2.2)

        if self.mode == "TOR":
            self._draw_bubble_shield(s, "#ff2a2a", deg * 1.4)
        elif self.mode == "VPN":
            self._draw_bubble_shield(s, "#ffd60a", -deg * 1.4)
        elif self.mode == "TOR/VPN":
            self._draw_bubble_shield(s, "#ffd60a", deg * 1.2)
            self._draw_bubble_shield(s * 0.96, "#ff1744", -deg * 1.8)

        r_sphere = 200 * s
        self.create_oval(self.cx - r_sphere, self.cy - r_sphere, self.cx + r_sphere, self.cy + r_sphere,
                        outline=pal["sphere"], width=1.4 if self.mode in ("TOR", "VPN", "TOR/VPN", "CARGA") else 1,
                        dash=(4, 6))
        self._draw_tilted_ellipse(200 * s, 65 * s, 0, pal["grid"], width=1.1, jitter=jitter)
        self._draw_tilted_ellipse(200 * s, 65 * s, 90, pal["grid"], width=1.1, jitter=jitter)

        self._draw_neural_nodes(182 * s, count=12, pal=pal, is_glitch=is_glitch)

        self._draw_tilted_ellipse(204 * s, 82 * s, 15 + deg * 0.2, pal["orbit_base1"], width=1.7, jitter=jitter)
        self._draw_tilted_ellipse(204 * s, 82 * s, -15 - deg * 0.16, pal["orbit_base2"], width=1.3, dash=(10, 8), jitter=jitter)
        self._draw_tilted_ellipse(194 * s, 112 * s, 75 + deg * 0.14, pal["orbit_base3"], width=1.5, jitter=jitter)

        self._draw_tilted_ellipse(192 * s, 68 * s, 30 + deg, pal["prime"], width=3.5, glow=True, jitter=jitter)
        self._draw_tilted_ellipse(188 * s, 75 * s, -45 - deg * 0.85, pal["xentinel"], width=3.5, glow=True, jitter=jitter)
        self._draw_tilted_ellipse(182 * s, 80 * s, 105 + deg * 1.35, pal["cypher"], width=4, glow=True, jitter=jitter)
        self._draw_tilted_ellipse(170 * s, 64 * s, -10 + deg * 1.1, pal["cypher_sub"], width=1.8, dash=(20, 10), jitter=jitter)

        hud_radii = [108, 96, 84, 72, 60, 48]
        hud_widths = [1.8, 1.6, 3.0, 2.5, 2.2, 2.2]
        for idx, (r_base, w) in enumerate(zip(hud_radii, hud_widths)):
            r_hud = r_base * s
            direction = 1 if idx % 2 == 0 else -1
            start_ang = deg * (0.9 + idx * 0.4) * direction
            extent = 100 + (idx % 3) * 15
            col = pal["hud"][idx]
            self.create_arc(self.cx - r_hud, self.cy - r_hud, self.cx + r_hud, self.cy + r_hud,
                            start=start_ang, extent=extent, style="arc", outline=col, width=w)
            self.create_arc(self.cx - r_hud, self.cy - r_hud, self.cx + r_hud, self.cy + r_hud,
                            start=start_ang + 180, extent=extent * 0.72, style="arc", outline=col, width=w)

        pulse = math.sin(self.angle * 3.4) * (5 * s if is_glitch else 3.5 * s)
        for r, col in zip([36 * s + pulse, 24 * s + pulse * 0.6, 12 * s], pal["core"]):
            self.create_oval(self.cx - r, self.cy - r, self.cx + r, self.cy + r, fill=col, outline="")

        if is_glitch:
            self._draw_glitch_artifacts(s)

        self.angle += self.speed_map[self.mode]
        self.after(30, self._animate)
