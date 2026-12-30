import math
import random
import string
import time
import tkinter as tk
import customtkinter as ctk
from ui.widgets.dashboard.tactical_monitor_frame import TacticalMonitorShell

class CerberusVeilFrame(ctk.CTkFrame):
    """Pantalla de acceso megacorporativa con 3 lobos, ojo vigilante, terminal cifrada y mapa Onion."""

    FASES = [
        (0, "PNX", "PrimeNodeX", "#00ff66", "VERIFICANDO ARQUITECTURA Y POLKIT...",
         "PrimeNodeX: 'Núcleo lógico desbloqueado. Modo solo lectura verificado.'"),
        (34, "XNX", "XentinelX", "#a855f7", "CALIBRANDO ÓPTICA DE RED Y SENSORES...",
         "XentinelX: 'Te estoy observando... superficie de red escaneada sin intrusos.'"),
        (68, "CPX", "CypherX", "#ff2a2a", "ARMANDO CONTENCIÓN Y PERÍMETRO...",
         "CypherX: 'Perímetro sellado. Protocolos de defensa listos.'"),
    ]

    CHECKS = [
        (18, "INTEGRIDAD DE KERNEL Y HASHES"),
        (45, "SANDBOX SOLO LECTURA (OPSEC)"),
        (72, "SENSORES .ONION Y TRÁFICO SALIENTE"),
        (92, "SINCRONIZACIÓN TRINITYOX (3 NODOS)"),
    ]

    def __init__(self, master, imagenes_lobos: dict = None, on_complete=None, on_complete_callback=None, **kwargs):
        super().__init__(master, fg_color="#050608", **kwargs)
        self.on_complete = on_complete or on_complete_callback
        self.progreso = 0
        self._fase_idx = -1
        self._check_idx = 0
        self._ang = 0
        self._eye_x = 0.0
        self._eye_target_x = 0.0
        self._blink = 0
        self._pkt_t = 0.0
        self._running = True
        self._tk_imgs = {}

        if not imagenes_lobos:
            from pathlib import Path as _P
            _r = _P(__file__).resolve().parents[5] / "assets/images/trinityox"
            imagenes_lobos = {"PNX": _r/"pnx/wolf_pnx.png", "XNX": _r/"xnx/wolf_xnx.png", "CPX": _r/"cpx/wolf_cpx.png"}
        if imagenes_lobos:
            try:
                from PIL import Image, ImageDraw, ImageTk
                for k, ruta in imagenes_lobos.items():
                    if ruta:
                        im = Image.open(ruta).convert("RGBA").resize((66, 66), Image.LANCZOS)
                        mask = Image.new("L", (66, 66), 0)
                        ImageDraw.Draw(mask).ellipse((0, 0, 66, 66), fill=255)
                        im.putalpha(mask)
                        self._tk_imgs[k] = ImageTk.PhotoImage(im)
            except Exception:
                pass

        self.monitor = TacticalMonitorShell(
            self,
            color="#38bdf8",
            titulo="BSL_DEFENSE // RESTRICTED ACCESS TERMINAL",
        )
        self.monitor.pack(fill="both", expand=True)
        body = self.monitor.body

        # 1. Encabezado clasificado Megacorpo
        top_banner = ctk.CTkFrame(body, fg_color="#0b0e14", corner_radius=6, border_width=1, border_color="#1c2330")
        top_banner.pack(fill="x", padx=75, pady=(2, 5))

        ctk.CTkLabel(
            top_banner,
            text="⚠  BIGSHADOW LABS  //  DIVISION DE CIBERSEGURIDAD TÁCTICA  ⚠",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#38bdf8",
        ).pack(pady=(4, 1))

        ctk.CTkLabel(
            top_banner,
            text="CERBERUS  //  PROTOCOLO DE AUTORIZACIÓN TRINITY",
            font=ctk.CTkFont(family="JetBrains Mono", size=16, weight="bold"),
            text_color="#f8fafc",
        ).pack(pady=(0, 4))

        # 2. Zona Central: Tríada de 3 Lobos + Checklist
        mid_row = ctk.CTkFrame(body, fg_color="transparent")
        mid_row.pack(fill="x", padx=75, pady=(2, 4))
        mid_row.grid_columnconfigure(0, weight=1, uniform="cerb_cols")
        mid_row.grid_columnconfigure(1, weight=1, uniform="cerb_cols")

        triad_box = ctk.CTkFrame(mid_row, fg_color="#080a0f", corner_radius=8, border_width=1, border_color="#1a202c")
        triad_box.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        ctk.CTkLabel(
            triad_box,
            text="TRINITY_NODES // 3 CABEZAS · 1 GUARDIÁN",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#64748b",
        ).pack(pady=(5, 2))

        self.triad_cv = tk.Canvas(triad_box, width=340, height=160, bg="#06080c", highlightthickness=0)
        self.triad_cv.pack(padx=8, pady=(0, 6))

        check_box = ctk.CTkFrame(mid_row, fg_color="#080a0f", corner_radius=8, border_width=1, border_color="#1a202c")
        check_box.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        ctk.CTkLabel(
            check_box,
            text="SECURITY CLEARANCE // AUDITORÍA DE ARRANQUE",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#64748b",
        ).pack(pady=(5, 6))

        self.check_labels = []
        for _, desc in self.CHECKS:
            row_f = ctk.CTkFrame(check_box, fg_color="#0c0f16", corner_radius=5, height=27)
            row_f.pack(fill="x", padx=12, pady=2)
            row_f.pack_propagate(False)

            st_lbl = ctk.CTkLabel(
                row_f,
                text="[ WAIT ]",
                font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
                text_color="#475569",
                width=64,
            )
            st_lbl.pack(side="left", padx=(8, 4))

            tx_lbl = ctk.CTkLabel(
                row_f,
                text=desc,
                font=ctk.CTkFont(family="JetBrains Mono", size=9),
                text_color="#94a3b8",
                anchor="w",
            )
            tx_lbl.pack(side="left", fill="x", expand=True)
            self.check_labels.append((st_lbl, tx_lbl))

        # 3. Barra de progreso segmentada por bloques
        prog_box = ctk.CTkFrame(body, fg_color="transparent")
        prog_box.pack(fill="x", padx=75, pady=(3, 4))

        self.bar_cv = tk.Canvas(prog_box, height=12, bg="#0a0d12", highlightthickness=1, highlightbackground="#1e2430")
        self.bar_cv.pack(fill="x")

        self.status_lbl = ctk.CTkLabel(
            prog_box,
            text="INICIANDO SECUENCIA...",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color="#38bdf8",
        )
        self.status_lbl.pack(pady=(3, 0))

        # 4. Ojo Centinela (Overwatch)
        bio_box = ctk.CTkFrame(body, fg_color="#080a0f", corner_radius=8, border_width=1, border_color="#1a202c")
        bio_box.pack(fill="x", padx=75, pady=(2, 6))

        self.bio_cv = tk.Canvas(bio_box, height=54, bg="#06080c", highlightthickness=0)
        self.bio_cv.pack(fill="x", padx=8, pady=4)

        # 5. SECCIÓN INFERIOR DIVIDIDA 50% / 50%:
        # Izquierda: Terminal con desencriptado | Derecha: Mapa de Circuito Deep Web (.onion)
        bottom_split = ctk.CTkFrame(body, fg_color="transparent")
        bottom_split.pack(fill="both", expand=True, padx=75, pady=(0, 4))
        bottom_split.grid_columnconfigure(0, weight=1, uniform="bot_cols")
        bottom_split.grid_columnconfigure(1, weight=1, uniform="bot_cols")
        bottom_split.grid_rowconfigure(0, weight=1)

        # --- MITAD IZQUIERDA: Terminal Criptográfica ---
        log_frame = ctk.CTkFrame(bottom_split, fg_color="#080a0e", corner_radius=8, border_width=1, border_color="#1c222d")
        log_frame.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        log_head = ctk.CTkFrame(log_frame, fg_color="#0d1017", height=22, corner_radius=5)
        log_head.pack(fill="x", padx=6, pady=(5, 2))
        log_head.pack_propagate(False)

        ctk.CTkLabel(
            log_head,
            text="ENCRYPTED_STREAM // AES-256",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#38bdf8",
        ).pack(side="left", padx=8)

        self.log_clock = ctk.CTkLabel(
            log_head,
            text=time.strftime("%H:%M:%S"),
            font=ctk.CTkFont(family="JetBrains Mono", size=9),
            text_color="#64748b",
        )
        self.log_clock.pack(side="right", padx=8)

        self.log_box = ctk.CTkTextbox(
            log_frame,
            fg_color="transparent",
            text_color="#cbd5e1",
            font=ctk.CTkFont(family="JetBrains Mono", size=9),
            wrap="word",
        )
        self.log_box.pack(fill="both", expand=True, padx=8, pady=(0, 4))
        self.log_box.configure(state="disabled")

        # --- MITAD DERECHA: Mapa Criptográfico Deep Web / Circuito Onion ---
        map_frame = ctk.CTkFrame(bottom_split, fg_color="#080a0e", corner_radius=8, border_width=1, border_color="#1c222d")
        map_frame.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        map_head = ctk.CTkFrame(map_frame, fg_color="#0d1017", height=22, corner_radius=5)
        map_head.pack(fill="x", padx=6, pady=(5, 2))
        map_head.pack_propagate(False)

        ctk.CTkLabel(
            map_head,
            text="DEEPWEB_ROUTING // ONION_v3_MAP",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#a855f7",
        ).pack(side="left", padx=8)

        self.onion_state_lbl = ctk.CTkLabel(
            map_head,
            text="3-HOP ISOLATED",
            font=ctk.CTkFont(family="JetBrains Mono", size=8, weight="bold"),
            text_color="#00ff66",
        )
        self.onion_state_lbl.pack(side="right", padx=8)

        self.map_cv = tk.Canvas(map_frame, bg="#06080c", highlightthickness=0)
        self.map_cv.pack(fill="both", expand=True, padx=6, pady=(2, 6))

        self._log_encrypted("KERNEL", "Autenticando terminal en modo aislado...")
        self._animar_visuales()
        self._avanzar()

    def _hex_hash(self, n=8) -> str:
        return "".join(random.choice("0123456789ABCDEF") for _ in range(n))

    def _log_encrypted(self, tag: str, msg: str):
        """Inserta la línea primero cifrada en hexadecimal y la desencripta en vivo."""
        if not self.winfo_exists():
            return
        hora = time.strftime("%H:%M:%S")
        cipher_prefix = f"0x{self._hex_hash(6)}"
        prefijo = f"[{hora}] [{cipher_prefix}] [{tag}] > "
        chars_cifrados = "#@%&*01X$?"

        self.log_box.configure(state="normal")
        linea_inicio = self.log_box.index("end-1c")
        self.log_box.insert("end", prefijo + ("*" * len(msg)) + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

        def _desencriptar(revelados=0):
            if not self.winfo_exists():
                return
            parcial = "".join(
                ch if (ch == " " or i < revelados) else random.choice(chars_cifrados)
                for i, ch in enumerate(msg)
            )
            self.log_box.configure(state="normal")
            self.log_box.delete(linea_inicio, f"{linea_inicio} lineend")
            self.log_box.insert(linea_inicio, prefijo + parcial)
            self.log_box.see("end")
            self.log_box.configure(state="disabled")

            if revelados < len(msg):
                self.after(20, lambda: _desencriptar(revelados + 3))

        _desencriptar(0)

    def _dibujar_lobo_ciber_fallback(self, c, cx, cy, color, activo):
        borde = color if activo else "#242b38"
        relleno = "#0d121a" if activo else "#07090d"
        pts = [
            cx - 19, cy - 25, cx - 8, cy - 11, cx + 8, cy - 11, cx + 19, cy - 25,
            cx + 23, cy - 2, cx + 11, cy + 15, cx, cy + 23, cx - 11, cy + 15, cx - 23, cy - 2,
        ]
        c.create_polygon(pts, fill=relleno, outline=borde, width=2 if activo else 1)
        c.create_line(cx, cy - 12, cx, cy + 22, fill=borde, width=1, dash=(2, 2))
        ojo = color if activo else "#1e2430"
        c.create_line(cx - 13, cy - 2, cx - 5, cy + 1, fill=ojo, width=2)
        c.create_oval(cx + 5, cy - 4, cx + 13, cy + 4, outline=ojo, width=2)

    def _dibujar_mapa_deepweb(self):
        """Dibuja la topología de enrutamiento cebolla (Tor / Deep Web) con paquetes cifrados."""
        mc = self.map_cv
        mw, mh = mc.winfo_width(), mc.winfo_height()
        if mw < 60 or mh < 40:
            return
        mc.delete("all")

        # 1. Rejilla de coordenadas criptográficas de fondo
        for gx in range(0, mw, 28):
            mc.create_line(gx, 0, gx, mh, fill="#0d111a")
        for gy in range(0, mh, 24):
            mc.create_line(0, gy, mw, gy, fill="#0d111a")

        # 2. Nodos del circuito Onion (Local -> Guard -> Relay -> Hidden .onion)
        nodos = [
            (int(mw * 0.14), int(mh * 0.62), "LOCAL", "#38bdf8"),
            (int(mw * 0.38), int(mh * 0.30), "GUARD_01", "#00ff66"),
            (int(mw * 0.64), int(mh * 0.68), "RELAY_02", "#a855f7"),
            (int(mw * 0.87), int(mh * 0.34), ".ONION", "#ff2a2a"),
        ]

        # Nodos señuelo (ruido de red oscura) conectados tenuemente
        decoys = [
            (int(mw * 0.26), int(mh * 0.22)),
            (int(mw * 0.52), int(mh * 0.24)),
            (int(mw * 0.76), int(mh * 0.76)),
        ]
        for dx, dy in decoys:
            mc.create_oval(dx - 3, dy - 3, dx + 3, dy + 3, fill="#19202e", outline="#283247")
        mc.create_line(nodos[0][0], nodos[0][1], decoys[0][0], decoys[0][1], fill="#141924", dash=(2, 4))
        mc.create_line(nodos[1][0], nodos[1][1], decoys[1][0], decoys[1][1], fill="#141924", dash=(2, 4))
        mc.create_line(nodos[2][0], nodos[2][1], decoys[2][0], decoys[2][1], fill="#141924", dash=(2, 4))

        # 3. Enlaces activos del túnel cifrado (3 saltos)
        for i in range(len(nodos) - 1):
            x1, y1, _, col1 = nodos[i]
            x2, y2, _, _ = nodos[i + 1]
            mc.create_line(x1, y1, x2, y2, fill="#242d3d", width=2)
            mc.create_line(x1, y1, x2, y2, fill=col1, width=1, dash=(4, 4))

        # 4. Paquete cifrado viajando por los 3 saltos (cambia de color por capa cebolla)
        self._pkt_t = (self._pkt_t + 0.045) % 3.0
        tramo = int(self._pkt_t)
        frac = self._pkt_t - tramo
        x1, y1, _, col_capa = nodos[tramo]
        x2, y2, _, _ = nodos[tramo + 1]
        px = x1 + (x2 - x1) * frac
        py = y1 + (y2 - y1) * frac

        mc.create_oval(px - 6, py - 6, px + 6, py + 6, outline=col_capa, width=1)
        mc.create_oval(px - 3, py - 3, px + 3, py + 3, fill="#ffffff", outline=col_capa)

        # 5. Dibujar los 4 nodos principales y sus etiquetas
        for nx, ny, etiqueta, col in nodos:
            mc.create_oval(nx - 8, ny - 8, nx + 8, ny + 8, fill="#090c12", outline=col, width=2)
            mc.create_oval(nx - 3, ny - 3, nx + 3, ny + 3, fill=col, outline="")
            mc.create_text(nx, ny + 14, text=etiqueta, fill="#cbd5e1", font=("JetBrains Mono", 7, "bold"))

        # 6. Telemetría criptográfica inferior dentro del mapa
        hash_vivo = f"SHA256:{self._hex_hash(4)}..{self._hex_hash(4)}"
        mc.create_text(8, mh - 8, text=hash_vivo, anchor="sw", fill="#64748b", font=("JetBrains Mono", 7))
        mc.create_text(mw - 8, mh - 8, text="ENC: 3-LAYER ONION", anchor="se", fill="#a855f7", font=("JetBrains Mono", 7, "bold"))

    def _animar_visuales(self):
        if not self._running or not self.winfo_exists():
            return

        # A. Tríada de lobos con anillos HUD
        c = self.triad_cv
        c.delete("all")
        nodos = [
            ("CPX", 170, 44, "#ff2a2a", self.progreso >= 68),
            ("PNX", 84, 110, "#00ff66", self.progreso >= 0),
            ("XNX", 256, 110, "#a855f7", self.progreso >= 34),
        ]

        c.create_line(170, 44, 84, 110, fill="#1e293b", width=1, dash=(3, 3))
        c.create_line(170, 44, 256, 110, fill="#1e293b", width=1, dash=(3, 3))
        c.create_line(84, 110, 256, 110, fill="#1e293b", width=1, dash=(3, 3))

        for key, nx, ny, col, activo in nodos:
            r_in = 32
            r_out = 38
            if key in self._tk_imgs:
                c.create_image(nx, ny, image=self._tk_imgs[key])
            else:
                self._dibujar_lobo_ciber_fallback(c, nx, ny, col, activo)

            c.create_oval(
                nx - r_in, ny - r_in, nx + r_in, ny + r_in,
                outline=col if activo else "#1c222e", width=2 if activo else 1
            )

            if activo:
                bbox = (nx - r_out, ny - r_out, nx + r_out, ny + r_out)
                c.create_arc(bbox, start=self._ang - 35, extent=70, style="arc", outline=col, width=2)
                c.create_arc(bbox, start=self._ang + 145, extent=70, style="arc", outline=col, width=2)
                for deg in (self._ang, self._ang + 180):
                    rad = math.radians(deg)
                    c.create_line(
                        nx + math.cos(rad) * r_out, ny - math.sin(rad) * r_out,
                        nx + math.cos(rad) * (r_out + 6), ny - math.sin(rad) * (r_out + 6),
                        fill=col, width=2,
                    )

            c.create_text(
                nx, ny + r_out + 8, text=key, fill=col if activo else "#475569",
                font=("JetBrains Mono", 8, "bold")
            )

        self._ang = (self._ang + 4) % 360

        # B. Ojo Centinela Overwatch
        bc = self.bio_cv
        bw, bh = bc.winfo_width(), bc.winfo_height()
        if bw > 40:
            bc.delete("all")
            cx, cy = bw // 2, bh // 2

            if random.random() < 0.06:
                self._eye_target_x = random.uniform(-16.0, 16.0)
            self._eye_x += (self._eye_target_x - self._eye_x) * 0.18

            if self._blink == 0 and random.random() < 0.015:
                self._blink = 4
            if self._blink > 0:
                self._blink -= 1

            _, _, _, col_vigia, _, _ = self.FASES[max(0, self._fase_idx)]
            if self.progreso >= 100:
                col_vigia = "#00ff66"

            bc.create_text(
                14, 12, text="OVERWATCH // RETINA_LOCK", anchor="nw",
                fill=col_vigia, font=("JetBrains Mono", 8, "bold")
            )
            bc.create_text(
                14, bh - 10, text=f"GAZE_X: {self._eye_x:+.2f}  |  IRIS_SYNC: {self.progreso}%",
                anchor="sw", fill="#64748b", font=("JetBrains Mono", 8)
            )

            bc.create_text(
                bw - 14, 12, text="SUBJECT: OPERATOR_01", anchor="ne",
                fill="#94a3b8", font=("JetBrains Mono", 8, "bold")
            )
            bc.create_text(
                bw - 14, bh - 10, text="STATUS: WATCHING", anchor="se",
                fill=col_vigia, font=("JetBrains Mono", 8, "bold")
            )

            ew, eh = 46, 18
            bc.create_arc(
                cx - ew, cy - eh * 2, cx + ew, cy + eh * 2, start=200, extent=140,
                style="arc", outline=col_vigia, width=2
            )
            bc.create_arc(
                cx - ew, cy - eh * 2, cx + ew, cy + eh * 2, start=20, extent=140,
                style="arc", outline=col_vigia, width=2
            )

            if self._blink == 0:
                px = cx + int(self._eye_x)
                bc.create_oval(px - 13, cy - 13, px + 13, cy + 13, outline=col_vigia, width=2)
                bc.create_oval(px - 9, cy - 9, px + 9, cy + 9, outline="#38bdf8", width=1, dash=(2, 2))
                bc.create_oval(px - 4, cy - 4, px + 4, cy + 4, fill=col_vigia, outline="")
                bc.create_line(px - 21, cy, px - 14, cy, fill=col_vigia, width=1)
                bc.create_line(px + 14, cy, px + 21, cy, fill=col_vigia, width=1)
            else:
                bc.create_line(cx - ew + 6, cy, cx + ew - 6, cy, fill=col_vigia, width=2)

        # C. Mapa Deep Web / Circuito Onion
        self._dibujar_mapa_deepweb()

        self.log_clock.configure(text=time.strftime("%H:%M:%S"))
        self.after(45, self._animar_visuales)

    def _avanzar(self):
        if not self._running or not self.winfo_exists():
            return

        if self.progreso < 100:
            self.progreso += 1

            for idx, (umbral, _, nombre, col, msg_barra, msg_log) in enumerate(self.FASES):
                if self.progreso >= umbral and idx > self._fase_idx:
                    self._fase_idx = idx
                    self._log_encrypted(nombre.upper(), msg_log.split(": ", 1)[1])

            while self._check_idx < len(self.CHECKS) and self.progreso >= self.CHECKS[self._check_idx][0]:
                st_lbl, tx_lbl = self.check_labels[self._check_idx]
                st_lbl.configure(text="[  OK  ]", text_color="#00ff66")
                tx_lbl.configure(text_color="#e2e8f0")
                self._check_idx += 1

            _, _, _, col_act, msg_barra, _ = self.FASES[self._fase_idx]
            self.status_lbl.configure(text=f"{msg_barra}  [{self.progreso}%]", text_color=col_act)

            bw = self.bar_cv.winfo_width()
            if bw > 10:
                self.bar_cv.delete("all")
                bloques = 42
                llenos = int((self.progreso / 100.0) * bloques)
                step = (bw - 6) / bloques
                for i in range(bloques):
                    x1 = 3 + i * step + 1
                    x2 = x1 + step - 3
                    if i < llenos:
                        col_b = "#00ff66" if i < 14 else ("#a855f7" if i < 28 else "#ff2a2a")
                    else:
                        col_b = "#12161f"
                    self.bar_cv.create_rectangle(x1, 2, x2, 10, fill=col_b, outline="")

            self.after(45, self._avanzar)
        else:
            self._secuencia_acceso_concedido()

    def _secuencia_acceso_concedido(self):
        objetivo = "CLEARANCE: OMEGA  //  ACCESO CONCEDIDO"
        chars = string.ascii_uppercase + string.digits + "#@%&*"

        def _scramble(paso=0):
            if not self.winfo_exists():
                return
            if paso <= len(objetivo):
                txt = "".join(
                    ch if (ch == " " or i < paso) else random.choice(chars)
                    for i, ch in enumerate(objetivo)
                )
                self.status_lbl.configure(text=txt, text_color="#00ff66")
                self.after(22, lambda: _scramble(paso + 2))
            else:
                self.status_lbl.configure(text=objetivo, text_color="#00ff66")
                self.monitor.set_theme("#00ff66", "BSL_DEFENSE // ACCESO CONCEDIDO")

                bw = self.bar_cv.winfo_width()
                if bw > 10:
                    self.bar_cv.delete("all")
                    bloques = 42
                    step = (bw - 6) / bloques
                    for i in range(bloques):
                        x1 = 3 + i * step + 1
                        x2 = x1 + step - 3
                        self.bar_cv.create_rectangle(x1, 2, x2, 10, fill="#00ff66", outline="")

                self._log_encrypted("CERBERUS", "Identidad confirmada. ACCESO CONCEDIDO.")
                if self.on_complete:
                    self.after(1400, self._cerrar)

        _scramble(0)

    def _cerrar(self):
        self._running = False
        self.monitor.stop()
        if self.on_complete:
            self.on_complete()

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.title("BigShadow Labs — Cerberus DeepWeb & Overwatch")
    app.geometry("1180x700")

    rutas_lobos = {
        "PNX": "/bsl-scs/Pruebas/ideas/Genesis_Citadel/assets/images/wolf_pnx.png",
        "XNX": "/bsl-scs/Pruebas/ideas/Genesis_Citadel/assets/images/wolf_xnx.png",
        "CPX": "/bsl-scs/Pruebas/ideas/Genesis_Citadel/assets/images/wolf_cpx.png",
    }

    boot = CerberusVeilFrame(
        app,
        imagenes_lobos=rutas_lobos,
        on_complete=lambda: print("-> Entrando a Génesis..."),
    )
    boot.pack(fill="both", expand=True)

    app.mainloop()

