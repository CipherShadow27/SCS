import time
import tkinter as tk
import customtkinter as ctk

class TacticalMonitorShell(ctk.CTkFrame):
    """Marco exterior estilo monitor táctico con esquinas biseladas, LEDs, reloj y pie dinámico."""

    def __init__(self, master, color="#00ff66", titulo="BSL_MONITOR // GENESIS",
                 version="v0.2.5 Beta Genesis - BigShadow Labs", **kwargs):
        super().__init__(master, fg_color="#050608", corner_radius=0, **kwargs)
        self.color = color
        self.titulo = titulo
        self.version = version
        self._led_step = 0
        self._running = True

        # Estado para el pie dinámico (cuando sales de Génesis)
        self._footer_dinamico = False
        self._footer_color = color
        self._footer_texto = ""
        self._ticker_offset = 0

        self.cv = tk.Canvas(self, bg="#050608", highlightthickness=0)
        self.cv.place(x=0, y=0, relwidth=1, relheight=1)

        self.body = ctk.CTkFrame(self, fg_color="#050608", corner_radius=0)
        self.body.pack(fill="both", expand=True, padx=24, pady=(34, 30))

        self.cv.bind("<Configure>", lambda e: self._dibujar())
        self._tick_leds()
        self._tick_ticker()

    def set_theme(self, color: str, titulo: str = None):
        self.color = color
        if titulo:
            self.titulo = titulo
        self._dibujar()

    def set_footer_mode(self, dinamico: bool, texto: str = "", color: str = None):
        """Alterna entre versión estática (Génesis) y ticker móvil de guardia (resto de pantallas)."""
        self._footer_dinamico = dinamico
        if texto:
            self._footer_texto = texto
        if color:
            self._footer_color = color
        self._dibujar()

    def _dibujar(self):
        w = self.cv.winfo_width()
        h = self.cv.winfo_height()
        if w < 100 or h < 100:
            return

        c = self.cv
        c.delete("all")
        m = 10
        k = 14
        col = self.color

        # 1. Polígono principal
        pts = [
            m + k, m, w - m - k, m, w - m, m + k, w - m, h - m - k,
            w - m - k, h - m, m + k, h - m, m, h - m - k, m, m + k,
        ]
        c.create_polygon(pts, fill="#050608", outline="#1e2430", width=1)

        # 2. Escuadras iluminadas en las 4 esquinas
        L = 26
        c.create_line(m, m + k + L, m, m + k, m + k, m, m + k + L, m, fill=col, width=2)
        c.create_line(w - m - k - L, m, w - m - k, m, w - m, m + k, w - m, m + k + L, fill=col, width=2)
        c.create_line(m, h - m - k - L, m, h - m - k, m + k, h - m, m + k + L, h - m, fill=col, width=2)
        c.create_line(w - m - k - L, h - m, w - m - k, h - m, w - m, h - m - k, w - m, h - m - k - L, fill=col, width=2)

        # 3. Barra superior: LEDs + Título + Reloj
        for i, (lbl, lcol) in enumerate([("SYS", "#00ff66"), ("SEC", col)]):
            lx = m + 28 + (i * 58)
            ly = m + 12
            on = (self._led_step % 2 == i % 2)
            c.create_oval(lx, ly - 3, lx + 6, ly + 3, fill=lcol if on else "#1e2430", outline="")
            c.create_text(lx + 11, ly, text=lbl, anchor="w", fill="#94a3b8", font=("JetBrains Mono", 8, "bold"))

        c.create_text(w // 2, m + 12, text=self.titulo, fill="#cbd5e1", font=("JetBrains Mono", 9, "bold"))
        c.create_text(w - m - 28, m + 12, text=time.strftime("%H:%M:%S"), anchor="e", fill=col, font=("JetBrains Mono", 9, "bold"))

        # 4. Barra inferior: LED NET + Pie (Estático en Génesis / Ticker móvil en otras vistas) + LED PWR
        ly_bot = h - m - 11
        net_on = (self._led_step % 2 == 0)
        c.create_oval(m + 28, ly_bot - 3, m + 34, ly_bot + 3, fill="#38bdf8" if net_on else "#1e2430", outline="")
        c.create_text(m + 39, ly_bot, text="NET", anchor="w", fill="#64748b", font=("JetBrains Mono", 8, "bold"))

        if self._footer_dinamico and self._footer_texto:
            # Ventana deslizante centrada entre los LEDs laterales
            ancho_disp = max(240, w - 240)
            max_chars = max(35, int(ancho_disp / 6.2))
            full_str = self._footer_texto + "   ·   "
            idx = self._ticker_offset % len(full_str)
            ventana = (full_str * 3)[idx:idx + max_chars]
            c.create_text(
                w // 2, ly_bot,
                text=f"● {ventana}",
                fill=self._footer_color,
                font=("JetBrains Mono", 8, "bold"),
            )
        else:
            c.create_text(w // 2, ly_bot, text=self.version, fill="#475569", font=("JetBrains Mono", 8))

        c.create_text(w - m - 39, ly_bot, text="PWR", anchor="e", fill="#64748b", font=("JetBrains Mono", 8, "bold"))
        c.create_oval(w - m - 34, ly_bot - 3, w - m - 28, ly_bot + 3, fill="#00ff66", outline="")

    def _tick_leds(self):
        if not self._running or not self.winfo_exists():
            return
        self._led_step = (self._led_step + 1) % 4
        self._dibujar()
        self.after(650, self._tick_leds)

    def _tick_ticker(self):
        if not self._running or not self.winfo_exists():
            return
        if self._footer_dinamico:
            self._ticker_offset += 1
            self._dibujar()
        self.after(190, self._tick_ticker)

    def stop(self):
        self._running = False
