import tkinter as tk
import customtkinter as ctk

class FourthWallAdvisor(ctk.CTkFrame):
    """Tarjeta lateral en Génesis donde la IA en guardia 'rompe la cuarta pared' con consejos."""

    DATA = {
        "PrimeNodeX": {
            "key": "pnx",
            "color": "#00ff66",
            "bg": "#07140d",
            "header": "OVERRIDE // PRIMENODEX EN LÍNEA",
            "mensajes": [
                "«Deja de mirar la gráfica como si fuera un electrocardiograma. Revisa tus puertos abiertos antes de abrir túneles.»",
                "«Un buen arquitecto no confía en la suerte: usa modo solo lectura y valida cada comando antes de ejecutar.»",
                "«Si ves tráfico saliente que no iniciaste tú, abre Util_Deck y audita los sockets activos.»",
            ],
        },
        "XentinelX": {
            "key": "xnx",
            "color": "#a855f7",
            "bg": "#11091c",
            "header": "4TH_WALL // XENTINELX OBSERVÁNDOTE",
            "mensajes": [
                "«Sé que estás ahí... ese pico en wlan0 no pasó desapercibido. ¿Estás probando algo o tenemos compañía?»",
                "«El eslabón más débil nunca es el firewall, operador: suele ser un clic impulsivo en un enlace desconocido.»",
                "«Mantén tu superficie limpia. Si vas a navegar en zonas oscuras, sella primero el perímetro con CypherX.»",
            ],
        },
        "CypherX": {
            "key": "cpx",
            "color": "#ff2a2a",
            "bg": "#170709",
            "header": "BREACH_ALERT // CYPHERX DIRECTO",
            "mensajes": [
                "«Escucha bien: cero cuentas personales en sesiones Tor y cero elevaciones root sin verificar.»",
                "«Estoy vigilando cada proceso en memoria. Si algo intenta persistencia sin firma, lo corto de raíz.»",
                "«La seguridad no es comodidad. Audita tus logs en Kernel antes de cerrar guardia.»",
            ],
        },
    }

    def __init__(self, master, turno="PrimeNodeX", imagenes_grandes: dict = None, **kwargs):
        super().__init__(
            master,
            fg_color="#07140d",
            corner_radius=10,
            border_width=2,
            border_color="#00ff66",
            **kwargs,
        )
        self.turno = turno
        self.imagenes = imagenes_grandes or {}
        self._msg_idx = 0

        # Cabecera estilo interrupción de señal
        top = ctk.CTkFrame(self, fg_color="#0b0e14", height=24, corner_radius=6)
        top.pack(fill="x", padx=8, pady=(8, 6))
        top.pack_propagate(False)

        self.tag_lbl = ctk.CTkLabel(
            top,
            text="● OVERRIDE // PRIMENODEX",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#00ff66",
        )
        self.tag_lbl.pack(side="left", padx=8)

        self.next_btn = ctk.CTkButton(
            top,
            text="TIP >",
            width=46,
            height=18,
            corner_radius=4,
            font=ctk.CTkFont(family="JetBrains Mono", size=8, weight="bold"),
            fg_color="#161b26",
            hover_color="#222b3d",
            text_color="#00ff66",
            command=self.siguiente_consejo,
        )
        self.next_btn.pack(side="right", padx=4)

        # Cuerpo horizontal: Avatar destacado rompiendo el marco a la izquierda + Mensaje directo a la derecha
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=10, pady=(2, 8))

        # Marco con miras para el retrato de la IA
        self.avatar_frame = ctk.CTkFrame(
            body, width=102, height=102, fg_color="#06080c",
            corner_radius=10, border_width=2, border_color="#00ff66"
        )
        self.avatar_frame.pack(side="left", padx=(0, 12), pady=2)
        self.avatar_frame.pack_propagate(False)

        self.avatar_lbl = ctk.CTkLabel(self.avatar_frame, text="", width=94, height=94)
        self.avatar_lbl.place(relx=0.5, rely=0.5, anchor="center")

        # Contenedor de texto directo
        txt_col = ctk.CTkFrame(body, fg_color="transparent")
        txt_col.pack(side="left", fill="both", expand=True)

        self.ia_name_lbl = ctk.CTkLabel(
            txt_col,
            text="PrimeNodeX // CONSEJO TÁCTICO",
            font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
            text_color="#00ff66",
            anchor="w",
        )
        self.ia_name_lbl.pack(fill="x", pady=(2, 4))

        self.msg_lbl = ctk.CTkLabel(
            txt_col,
            text="",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#e2e8f0",
            wraplength=280,
            justify="left",
            anchor="nw",
        )
        self.msg_lbl.pack(fill="both", expand=True)

        self.set_turno(turno)

    def set_turno(self, ia_turno: str):
        self.turno = ia_turno
        cfg = self.DATA.get(ia_turno, self.DATA["PrimeNodeX"])
        col = cfg["color"]
        k = cfg["key"]

        self.configure(border_color=col, fg_color=cfg["bg"])
        self.avatar_frame.configure(border_color=col)
        self.tag_lbl.configure(text=f"● {cfg['header']}", text_color=col)
        self.next_btn.configure(text_color=col)
        self.ia_name_lbl.configure(text=f"{ia_turno} // MENSAJE DIRECTO", text_color=col)

        img = self.imagenes.get(k)
        if img:
            self.avatar_lbl.configure(image=img, text="")
        else:
            self.avatar_lbl.configure(image=None, text=k.upper(), text_color=col)

        self.siguiente_consejo()

    def siguiente_consejo(self):
        cfg = self.DATA.get(self.turno, self.DATA["PrimeNodeX"])
        msgs = cfg["mensajes"]
        texto = msgs[self._msg_idx % len(msgs)]
        self._msg_idx += 1
        self.msg_lbl.configure(text=texto)
