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

import math
import random
import tkinter as tk

import sys
from pathlib import Path
AGENT_ROOT = Path(__file__).resolve().parent.parent
AGENT_NAME = AGENT_ROOT.name

from TrinityOX.cerberox.core.ui.enters.scs_turns import get_shift_info
from TrinityOX.cerberox.logic.net_sensor import NetActivitySensor


class CerberusDaemon(tk.Canvas):
    """Núcleo holográfico táctico CerberOX con retícula óptica, seguimiento de cursor e iris."""

    MODES = [
        "REPOSO", "DESCONEXION", "ESCANEO", "ALERTA", "CUARENTENA",
        "TOR", "VPN", "TOR/VPN", "CARGA", "GLITCH"
    ]

    def __init__(self, master, size=235, bg="#0B0B10", **kwargs):
        super().__init__(master, width=size, height=size, bg=bg, highlightthickness=0, **kwargs)
        self.size = size
        self.cx = size / 2
        self.cy = size / 2
        self.angle = 0.0
        self.mode = "REPOSO"
        self.forced_shift = None
        self.running = True
        self._net_sensor = NetActivitySensor()
        self._cage_radius_mult = 1.0
        self._shockwaves = []

        # Desplazamiento suavizado del iris (efecto vigilancia activa)
        self._iris_dx = 0.0
        self._iris_dy = 0.0

        # Jaula geodésica 3D envolviendo el núcleo
        t = (1.0 + math.sqrt(5.0)) / 2.0
        raw_verts = [
            (-1,  t,  0), ( 1,  t,  0), (-1, -t,  0), ( 1, -t,  0),
            ( 0, -1,  t), ( 0,  1,  t), ( 0, -1, -t), ( 0,  1, -t),
            ( t,  0, -1), ( t,  0,  1), (-t,  0, -1), (-t,  0,  1)
        ]
        # Normalizar vértices a esfera unitaria
        self._geo_verts = []
        for vx, vy, vz in raw_verts:
            d = math.hypot(vx, vy, vz)
            self._geo_verts.append((vx / d, vy / d, vz / d))

        # Aristas del icosaedro (30 conexiones limpias)
        self._geo_edges = []
        for i in range(len(self._geo_verts)):
            for j in range(i + 1, len(self._geo_verts)):
                p1, p2 = self._geo_verts[i], self._geo_verts[j]
                if math.hypot(p1[0] - p2[0], p1[1] - p2[1], p1[2] - p2[2]) < 1.15:
                    self._geo_edges.append((i, j))

        self.speed_map = {
            "REPOSO": 0.018,
            "DESCONEXION": 0.010,
            "ESCANEO": 0.055,
            "ALERTA": 0.120,
            "CUARENTENA": 0.045,
            "TOR": 0.048,
            "VPN": 0.048,
            "TOR/VPN": 0.058,
            "CARGA": 0.085,
            "GLITCH": 0.160,
        }

        self._animate()

    def set_mode(self, mode: str):
        if mode in self.speed_map and mode != self.mode:
            self.mode = mode
            pal = self._get_palette()
            s = self.size / 560.0
            self._shockwaves.append({
                "r": 45.0 * s,
                "max_r": 250.0 * s,
                "life": 1.0,
                "color": pal["iris_ring"],
                "echo": mode in ("ALERTA", "CUARENTENA", "GLITCH"),
            })

    def set_forced_shift(self, shift: str | None):
        self.forced_shift = shift

    def _update_eye_tracking(self, s: float):
        """Calcula el seguimiento sutil del iris hacia el puntero dentro de la ventana."""
        max_offset = 12.0 * s  # ~5 px reales a size=235
        target_dx, target_dy = 0.0, 0.0
        try:
            top = self.winfo_toplevel()
            px, py = self.winfo_pointerxy()
            wx, wy = top.winfo_rootx(), top.winfo_rooty()
            ww, wh = top.winfo_width(), top.winfo_height()

            # Solo rastrea si el puntero está dentro de la ventana de TrinityOX/CerberOX
            if wx <= px <= wx + ww and wy <= py <= wy + wh:
                gx = self.winfo_rootx() + self.cx
                gy = self.winfo_rooty() + self.cy
                vx, vy = px - gx, py - gy
                dist = math.hypot(vx, vy)
                if dist > 1.0:
                    factor = min(dist / (180.0 * s), 1.0)
                    target_dx = (vx / dist) * max_offset * factor
                    target_dy = (vy / dist) * max_offset * factor
        except Exception:
            target_dx, target_dy = 0.0, 0.0

        # Suavizado exponencial (inercia mecánica)
        self._iris_dx += (target_dx - self._iris_dx) * 0.18
        self._iris_dy += (target_dy - self._iris_dy) * 0.18

    def _get_palette(self):
        m = self.mode
        if m == "REPOSO":
            turno, _, _ = get_shift_info(self.forced_shift)
            base = {
                "ext1": "#134E6F", "ext2": "#0B2E42", "ticks": "#164E63",
                "hud_dim": "#334155",
                "sphere": "#155E75", "grid": "#0A2A3B",
                "orbit_base": "#0E4F6B",
                "cerberus_glow": "#4C0519", "cerberus_seal": "#9F1239",
                "synapse_line": "#0C3B50",
                "nodes": ["#38BDF8", "#0284C7", "#7DD3FC"],
            }
            if "MAÑANA" in turno:
                return {
                    **base,
                    "guard_glow": "#064E3B", "guard_orbit": "#22C55E",
                    "iris_ring": "#10B981", "iris_core": "#86EFAC", "iris_center": "#ECFDF5",
                }
            elif "TARDE" in turno:
                return {
                    **base,
                    "guard_glow": "#3B0764", "guard_orbit": "#A855F7",
                    "iris_ring": "#8B5CF6", "iris_core": "#D8B4FE", "iris_center": "#FAF5FF",
                }
            else:
                return {
                    **base,
                    "guard_glow": "#4C0519", "guard_orbit": "#BE123C",
                    "iris_ring": "#9F1239", "iris_core": "#FB7185", "iris_center": "#FFE4E6",
                }

        elif m == "DESCONEXION":
            return {
                "ext1": "#334155", "ext2": "#1E293B", "ticks": "#334155", "hud_dim": "#475569",
                "sphere": "#475569", "grid": "#1E293B", "orbit_base": "#334155",
                "cerberus_glow": "#1E293B", "cerberus_seal": "#475569",
                "guard_glow": "#1E293B", "guard_orbit": "#64748B",
                "synapse_line": "#1E293B", "nodes": ["#64748B", "#475569", "#94A3B8"],
                "iris_ring": "#475569", "iris_core": "#94A3B8", "iris_center": "#E2E8F0",
            }
        elif m == "VPN":
            return {
                "ext1": "#EAB308", "ext2": "#0284C7", "ticks": "#CA8A04", "hud_dim": "#854D0E",
                "sphere": "#0EA5E9", "grid": "#0369A1", "orbit_base": "#38BDF8",
                "cerberus_glow": "#713F12", "cerberus_seal": "#FACC15",
                "guard_glow": "#854D0E", "guard_orbit": "#FEF08A",
                "synapse_line": "#CA8A04", "nodes": ["#FACC15", "#FDE047", "#38BDF8"],
                "iris_ring": "#EAB308", "iris_core": "#FEF08A", "iris_center": "#FFFFFF",
            }
        elif m == "TOR":
            return {
                "ext1": "#38BDF8", "ext2": "#E0F2FE", "ticks": "#7DD3FC", "hud_dim": "#0369A1",
                "sphere": "#00F0FF", "grid": "#0284C7", "orbit_base": "#7DD3FC",
                "cerberus_glow": "#0C4A6E", "cerberus_seal": "#E0F2FE",
                "guard_glow": "#075985", "guard_orbit": "#00F0FF",
                "synapse_line": "#0284C7", "nodes": ["#E0F2FE", "#00F0FF", "#BAE6FD"],
                "iris_ring": "#00F0FF", "iris_core": "#BAE6FD", "iris_center": "#FFFFFF",
            }
        elif m == "TOR/VPN":
            return {
                "ext1": "#FACC15", "ext2": "#00F0FF", "ticks": "#EAB308", "hud_dim": "#854D0E",
                "sphere": "#00F0FF", "grid": "#0284C7", "orbit_base": "#38BDF8",
                "cerberus_glow": "#0C4A6E", "cerberus_seal": "#00F0FF",
                "guard_glow": "#713F12", "guard_orbit": "#FACC15",
                "synapse_line": "#CA8A04", "nodes": ["#FACC15", "#00F0FF", "#FEF08A"],
                "iris_ring": "#00F0FF", "iris_core": "#FACC15", "iris_center": "#FFFFFF",
            }
        elif m == "ESCANEO":
            return {
                "ext1": "#22C55E", "ext2": "#84CC16", "ticks": "#4ADE80", "hud_dim": "#166534",
                "sphere": "#16A34A", "grid": "#14532D", "orbit_base": "#22C55E",
                "cerberus_glow": "#14532D", "cerberus_seal": "#A3E635",
                "guard_glow": "#065F46", "guard_orbit": "#4ADE80",
                "synapse_line": "#15803D", "nodes": ["#4ADE80", "#A3E635", "#86EFAC"],
                "iris_ring": "#22C55E", "iris_core": "#BBF7D0", "iris_center": "#FFFFFF",
            }
        elif m == "CUARENTENA":
            return {
                "ext1": "#F97316", "ext2": "#EC4899", "ticks": "#FB923C", "hud_dim": "#9A3412",
                "sphere": "#EA580C", "grid": "#7C2D12", "orbit_base": "#F472B6",
                "cerberus_glow": "#831843", "cerberus_seal": "#EC4899",
                "guard_glow": "#7C2D12", "guard_orbit": "#FB923C",
                "synapse_line": "#9A3412", "nodes": ["#FB923C", "#F472B6", "#FDBA74"],
                "iris_ring": "#F97316", "iris_core": "#F472B6", "iris_center": "#FFF7ED",
            }
        elif m == "ALERTA":
            return {
                "ext1": "#FF0022", "ext2": "#DC2626", "ticks": "#FF1744", "hud_dim": "#991B1B",
                "sphere": "#FF1744", "grid": "#7F1D1D", "orbit_base": "#DC2626",
                "cerberus_glow": "#7F1D1D", "cerberus_seal": "#FF0022",
                "guard_glow": "#991B1B", "guard_orbit": "#FF5252",
                "synapse_line": "#B91C1C", "nodes": ["#FF0022", "#FF5252", "#FFFFFF"],
                "iris_ring": "#FF0022", "iris_core": "#FF8A80", "iris_center": "#FFFFFF",
            }
        elif m == "CARGA":
            return {
                "ext1": "#F59E0B", "ext2": "#FB923C", "ticks": "#FBBF24", "hud_dim": "#92400E",
                "sphere": "#0EA5E9", "grid": "#0369A1", "orbit_base": "#38BDF8",
                "cerberus_glow": "#7F1D1D", "cerberus_seal": "#EF4444",
                "guard_glow": "#581C87", "guard_orbit": "#A855F7",
                "synapse_line": "#0284C7", "nodes": ["#22C55E", "#A855F7", "#EF4444"],
                "iris_ring": "#F59E0B", "iris_core": "#38BDF8", "iris_center": "#FFFFFF",
            }
        else:  # GLITCH
            pool = ["#FF0055", "#00FF88", "#00E5FF", "#FFD60A", "#A855F7", "#FFFFFF"]
            rc = lambda: random.choice(pool)
            return {
                "ext1": rc(), "ext2": rc(), "ticks": rc(), "hud_dim": rc(),
                "sphere": rc(), "grid": rc(), "orbit_base": rc(),
                "cerberus_glow": "#1E1B4B", "cerberus_seal": rc(),
                "guard_glow": "#1E1B4B", "guard_orbit": rc(),
                "synapse_line": rc(), "nodes": [rc(), rc(), rc()],
                "iris_ring": rc(), "iris_core": rc(), "iris_center": "#FFFFFF",
            }

    def _ellipse_point(self, rx, ry, tilt_deg, theta):
        tilt = math.radians(tilt_deg)
        x0 = rx * math.cos(theta)
        y0 = ry * math.sin(theta)
        x = self.cx + x0 * math.cos(tilt) - y0 * math.sin(tilt)
        y = self.cy + x0 * math.sin(tilt) + y0 * math.cos(tilt)
        return x, y

    def _draw_core_geodesic_cage(self, s, pal, back=True):
        """Dibuja una red geodésica 3D giratoria envolviendo el iris central."""
        r_cage = (74.0 * self._cage_radius_mult) * s
        ax = self.angle * 0.45 + (self._iris_dy * 0.04)
        ay = self.angle * 0.75 + (self._iris_dx * 0.04)
        cy_a, sy_a = math.cos(ax), math.sin(ax)
        cx_a, sx_a = math.cos(ay), math.sin(ay)

        proj = []
        for vx, vy, vz in self._geo_verts:
            y1, z1 = vy * cy_a - vz * sy_a, vy * sy_a + vz * cy_a
            x2, z2 = vx * cx_a + z1 * sx_a, -vx * sx_a + z1 * cx_a
            factor = 280.0 / (280.0 + z2 * r_cage)
            sx = self.cx + x2 * r_cage * factor
            sy = self.cy + y1 * r_cage * factor
            proj.append((sx, sy, z2))

        line_col = pal["sphere"] if back else pal["iris_ring"]
        node_col = pal["orbit_base"] if back else pal["iris_core"]

        for i, j in self._geo_edges:
            x1, y1, z1 = proj[i]
            x2, y2, z2 = proj[j]
            z_avg = (z1 + z2) * 0.5
            if (back and z_avg > 0) or (not back and z_avg <= 0):
                self.create_line(x1, y1, x2, y2, fill=line_col, width=1)

        for sx, sy, z in proj:
            if (back and z > 0) or (not back and z <= 0):
                r_n = 1.2 * s if back else 1.8 * s
                self.create_oval(sx - r_n, sy - r_n, sx + r_n, sy + r_n, fill=node_col, outline="")

    def _fade_hex(self, hex_color: str, factor: float) -> str:
        """Mezcla el color de la onda con el fondo oscuro (#0B0B10) según factor [0.0..1.0]."""
        f = max(0.0, min(1.0, factor))
        h = hex_color.lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        bg_r, bg_g, bg_b = 11, 11, 16  # #0B0B10
        nr = int(bg_r + (r - bg_r) * f)
        ng = int(bg_g + (g - bg_g) * f)
        nb = int(bg_b + (b - bg_b) * f)
        return f"#{nr:02x}{ng:02x}{nb:02x}"

    def _draw_plasma_orbit(self, rx, ry, tilt_deg, core_col, glow_col=None, width=1.8, pulse_phase=None, dash=None, jitter=0):
        steps = 76
        points = []
        for i in range(steps + 1):
            theta = (2 * math.pi * i) / steps
            x, y = self._ellipse_point(rx, ry, tilt_deg, theta)
            if jitter:
                x += random.uniform(-jitter, jitter)
                y += random.uniform(-jitter, jitter)
            points.extend([x, y])

        if glow_col:
            self.create_line(points, fill=glow_col, width=width + 3.2, smooth=True)
        self.create_line(points, fill=core_col, width=width, smooth=True, dash=dash)

        if pulse_phase is not None:
            px, py = self._ellipse_point(rx, ry, tilt_deg, pulse_phase)
            r_dot = 2.6
            self.create_oval(px - r_dot, py - r_dot, px + r_dot, py + r_dot, fill="#FFFFFF", outline=core_col, width=1)

    def _draw_optical_reticle(self, s, pal, deg):
        r_ticks = 254 * s
        for i in range(36):
            a = math.radians(i * 10)
            is_major = (i % 9 == 0)
            t_len = (6.0 if is_major else 2.8) * s
            x1 = self.cx + math.cos(a) * r_ticks
            y1 = self.cy + math.sin(a) * r_ticks
            x2 = self.cx + math.cos(a) * (r_ticks + t_len)
            y2 = self.cy + math.sin(a) * (r_ticks + t_len)
            self.create_line(x1, y1, x2, y2, fill=pal["ticks"], width=1.2 if is_major else 0.8)

        font_hud = ("Consolas", 7)
        pad = 6
        self.create_text(pad, pad, text="ARB // v3.1", fill=pal["hud_dim"], font=font_hud, anchor="nw")
        self.create_text(self.size - pad, pad, text="QRM:4/4", fill=pal["hud_dim"], font=font_hud, anchor="ne")
        self.create_text(
            pad, self.size - pad, text=f"DEG:{int(deg % 360):03d}°",
            fill=pal["hud_dim"], font=font_hud, anchor="sw"
        )
        lock_txt = "BREACH" if self.mode == "ALERTA" else "LOCKED"
        lock_col = "#FF1744" if self.mode == "ALERTA" else pal["hud_dim"]
        self.create_text(self.size - pad, self.size - pad, text=lock_txt, fill=lock_col, font=font_hud, anchor="se")

    def _draw_neural_web(self, radius, count, pal, is_glitch=False):
        nodes = []
        ix = self.cx + self._iris_dx * 0.4
        iy = self.cy + self._iris_dy * 0.4
        for i in range(count):
            if is_glitch and random.random() < 0.45:
                continue
            a = self.angle * 0.30 + (2 * math.pi * i) / count
            nx = self.cx + math.cos(a) * radius
            ny = self.cy + math.sin(a) * radius
            nodes.append((nx, ny))
            self.create_line(ix, iy, nx, ny, fill=pal["synapse_line"], width=0.8)
            r_node = 2.0 + math.sin(self.angle * 2.2 + i) * 0.7
            col = pal["nodes"][i % len(pal["nodes"])]
            self.create_oval(nx - r_node, ny - r_node, nx + r_node, ny + r_node, fill=col, outline="")

        for i in range(len(nodes)):
            if is_glitch and random.random() < 0.55:
                continue
            x1, y1 = nodes[i]
            x2, y2 = nodes[(i + 1) % len(nodes)]
            self.create_line(x1, y1, x2, y2, fill=pal["synapse_line"], width=0.7)

    def _draw_iris_core(self, s, pal, deg, is_glitch=False):
        pulse = math.sin(self.angle * 3.0) * (3.0 * s if is_glitch else 1.8 * s)

        ix = self.cx + self._iris_dx
        iy = self.cy + self._iris_dy
        px = self.cx + self._iris_dx * 1.35
        py = self.cy + self._iris_dy * 1.35

        r_mask = 54 * s
        self.create_oval(
            self.cx - r_mask, self.cy - r_mask, self.cx + r_mask, self.cy + r_mask,
            fill="#07090F", outline=pal["sphere"], width=1.1
        )

        r_iris1 = 42 * s
        for offset in (0, 120, 240):
            self.create_arc(
                ix - r_iris1, iy - r_iris1, ix + r_iris1, iy + r_iris1,
                start=deg * 1.4 + offset, extent=85, style="arc",
                outline=pal["iris_ring"], width=2.4
            )

        r_iris2 = 31 * s
        for offset in (0, 90, 180, 270):
            self.create_arc(
                ix - r_iris2, iy - r_iris2, ix + r_iris2, iy + r_iris2,
                start=-deg * 2.0 + offset, extent=55, style="arc",
                outline=pal["iris_core"], width=1.6
            )

        r_mid = 19 * s + pulse * 0.6
        r_hot = 8.5 * s + pulse * 0.3
        self.create_oval(
            px - r_mid, py - r_mid, px + r_mid, py + r_mid,
            fill=pal["iris_ring"], outline=pal["iris_core"], width=1.4
        )
        self.create_oval(
            px - r_hot, py - r_hot, px + r_hot, py + r_hot,
            fill=pal["iris_center"], outline=""
        )

    def _animate(self):
        if not self.running:
            return

        self.delete("all")

        # Actualizar expansión de la jaula geodésica según tráfico de red y estado
        try:
            net_load = self._net_sensor.update(peak_kbps=350.0)
        except Exception:
            net_load = 0.0

        state_bias = {
            "REPOSO": 0.0,
            "DESCONEXION": -0.14,
            "ESCANEO": 0.12,
            "TOR": 0.10,
            "VPN": 0.10,
            "TOR/VPN": 0.15,
            "CARGA": 0.18,
            "CUARENTENA": -0.10,
            "ALERTA": 0.24,
            "GLITCH": random.uniform(-0.18, 0.28),
        }.get(self.mode, 0.0)

        breath = math.sin(self.angle * 3.0) * 0.035
        target_mult = 1.0 + breath + (net_load * 0.26) + state_bias
        self._cage_radius_mult += (target_mult - self._cage_radius_mult) * 0.20

        s = self.size / 560.0
        deg = math.degrees(self.angle)
        pal = self._get_palette()
        is_glitch = (self.mode == "GLITCH")
        jitter = 4.0 * s if is_glitch else 0

        self._update_eye_tracking(s)
        self._draw_optical_reticle(s, pal, deg)

        dir_ext = 1.6 if self.mode in ("CARGA", "GLITCH", "ALERTA") else 0.16
        r_ext1, r_ext2 = 236 * s, 222 * s
        self.create_arc(
            self.cx - r_ext1, self.cy - r_ext1, self.cx + r_ext1, self.cy + r_ext1,
            start=deg * dir_ext * 2, extent=135, style="arc", outline=pal["ext1"], width=2.0
        )
        self.create_arc(
            self.cx - r_ext1, self.cy - r_ext1, self.cx + r_ext1, self.cy + r_ext1,
            start=deg * dir_ext * 2 + 180, extent=135, style="arc", outline=pal["ext1"], width=2.0
        )
        self.create_arc(
            self.cx - r_ext2, self.cy - r_ext2, self.cx + r_ext2, self.cy + r_ext2,
            start=-deg * dir_ext * 1.5, extent=110, style="arc", outline=pal["ext2"], width=1.2
        )
        self.create_arc(
            self.cx - r_ext2, self.cy - r_ext2, self.cx + r_ext2, self.cy + r_ext2,
            start=-deg * dir_ext * 1.5 + 180, extent=110, style="arc", outline=pal["ext2"], width=1.2
        )

        r_sphere = 204 * s
        self.create_oval(
            self.cx - r_sphere, self.cy - r_sphere, self.cx + r_sphere, self.cy + r_sphere,
            outline=pal["sphere"], width=1.1, dash=(4, 6)
        )
        self._draw_plasma_orbit(204 * s, 62 * s, 0, pal["grid"], width=0.9, jitter=jitter)
        self._draw_plasma_orbit(178 * s, 44 * s, 0, pal["grid"], width=0.7, dash=(4, 6), jitter=jitter)
        self._draw_plasma_orbit(204 * s, 62 * s, 90, pal["grid"], width=0.9, jitter=jitter)

        self._draw_neural_web(180 * s, count=10, pal=pal, is_glitch=is_glitch)
        self._draw_plasma_orbit(198 * s, 82 * s, 20 + deg * 0.25, pal["orbit_base"], width=1.0, dash=(10, 8), jitter=jitter)

        self._draw_plasma_orbit(
            192 * s, 72 * s, -32 - deg * 0.85,
            core_col=pal["cerberus_seal"], glow_col=pal["cerberus_glow"],
            width=2.0, pulse_phase=-self.angle * 2.2, jitter=jitter
        )
        self._draw_plasma_orbit(
            190 * s, 70 * s, 78 + deg * 1.15,
            core_col=pal["guard_orbit"], glow_col=pal["guard_glow"],
            width=2.2, pulse_phase=self.angle * 2.6, jitter=jitter
        )

        # Ondas de choque expansivas al cambiar de estado
        for wave in self._shockwaves[:]:
            wave["r"] += (wave["max_r"] - wave["r"]) * 0.14 + (3.5 * s)
            wave["life"] -= 0.055
            if wave["life"] <= 0.02 or wave["r"] >= wave["max_r"]:
                self._shockwaves.remove(wave)
                continue

            rw = wave["r"]
            w_col = self._fade_hex(wave["color"], wave["life"] ** 1.4)
            w_thick = max(1.0, 2.6 * wave["life"])
            self.create_oval(
                self.cx - rw, self.cy - rw,
                self.cx + rw, self.cy + rw,
                outline=w_col, width=w_thick
            )

            # Segundo anillo eco fino detrás de la onda principal en estados críticos
            if wave.get("echo"):
                r_echo = rw - (19.0 * s)
                if r_echo > 42.0 * s:
                    echo_col = self._fade_hex(wave["color"], (wave["life"] ** 1.6) * 0.65)
                    self.create_oval(
                        self.cx - r_echo, self.cy - r_echo,
                        self.cx + r_echo, self.cy + r_echo,
                        outline=echo_col, width=1.0
                    )

        # 1. Mitad trasera de la red geodésica (detrás del iris)
        self._draw_core_geodesic_cage(s, pal, back=True)

        # 2. Iris central
        self._draw_iris_core(s, pal, deg, is_glitch=is_glitch)

        # 3. Mitad delantera de la red geodésica (envuelve el iris por enfrente)
        self._draw_core_geodesic_cage(s, pal, back=False)

        self.angle += self.speed_map[self.mode]
        self.after(30, self._animate)
