# SCS_App — Shadow Core Security

**BigShadow Labs · TrinityOX**

SCS_App es la aplicación de escritorio de BigShadow Labs. Un solo
programa, una sola ventana, para unificar los scripts de TrinityOX,
la inteligencia colectiva de 3 IAs, con su terminal embebida, su
asistente y su sistema de seguridad.

> **Filosofía de BigShadow Labs: enseñar sin ocultar nada.**
> El usuario final puede ver qué hace cada herramienta y para qué
> sirve, aunque solo el administrador pueda ejecutarla.

---

## TrinityOX — una mente, tres formas de ver el mundo

| IA | Rol | Personalidad | Color |
|---|---|---|---|
| **PrimeNodeX [PRI]** | Lógica / líder / arquitecto | Johnny Silverhand — directo, irónico, siempre deja un plan | Verde |
| **XentinelX [XEN]** | Visión / centinela / base de datos | Judy Alvarez — coqueta y geek, con los datos primero | Morado |
| **CypherX [CYP]** | Defensa / guardián / seguridad | Skynet / Reina Roja — fría, calculadora, casi un reporte | Rojo |

Las 3 se comunican por un bus central. Según la hora del día, una
está **en guardia**:

- **06:00–11:59** — PrimeNodeX, turno diurno
- **12:00–18:59** — XentinelX, turno vespertino
- **19:00–05:59** — CypherX, turno nocturno

---

## Qué hace

- **Login** — acceso restringido, con mini-terminal en vivo y las
  3 IA a los lados. Sin saturar, estilo cyberpunk / Umbrella.
- **Cerberus** — pantalla de carga con las 3 cabezas de TrinityOX,
  color según el turno, barra de progreso con %, LEDs SYS / SEC /
  NET / PWR, onda analógica y sello `ACCESO CONCEDIDO`.
- **Génesis** — el lobby principal. Las 3 IA en tarjetas, la de
  guardia en forma humana, diálogo `PERSONALITY_CORE.log` rotando,
  barra de monitoreo, CPU/RAM en vivo, IP pública y ticker.
- **Módulos PRI / XEN / CYP** — cada IA con su terminal embebida
  dentro de la misma ventana, encabezado centrado, chips de estado,
  reloj en vivo y pulso `SYSTEM_PULSE`.
- **Asistente Trinity** *(en construcción)* — notificaciones no
  invasivas con la IA que corresponde a cada evento (CPU/RAM,
  red, seguridad), y chat solo bajo demanda, para aclarar dudas
  o generar un log.
- **Extras** *(en construcción)* — configuración por pestañas:
  General, IA, Herramientas y Sistema.
- **Estudio / Laboratorio** *(en construcción, solo admin)* —
  herramientas de vulnerabilidad y OSINT, solo para estudio
  defensivo: entender cómo funcionan para protegerse de ellas.
  El usuario final puede ver qué hacen, pero no ejecutarlas.

Todo corre en **una sola ventana**. Sin ventanas emergentes, sin
popups. Login, Cerberus, Génesis y módulos cambian dentro de la
misma pantalla.

---

## Estructura

```
SCS/
├── main.py
├── ui/
│   ├── login_frame.py
│   ├── dashboard_frame.py        # Génesis + HUD + dock
│   ├── screens/
│   │   ├── pnx.py                # PrimeNodeX [PRI]
│   │   ├── xnx.py                # XentinelX [XEN]
│   │   └── cpx.py                # CypherX [CYP]
│   └── widgets/
│       └── loading_frame.py      # Cerberus
├── core/
│   ├── app.py
│   ├── auth_manager.py
│   └── script_executor.py
├── brain/
│   ├── llm_manager.py
│   └── prompts/
│       ├── pnx.txt
│       ├── xnx.txt
│       └── cpx.txt
├── config/
│   └── themes.json
├── db/
│   ├── setup_db.py               # crea las tablas (código, sin datos)
│   ├── bigshadow.py
│   └── user.py                   # crea un usuario, con contraseña genérica
├── assets/
│   └── images/
├── docs/
├── tests/
└── TrinityOX/
```

> Las bases de datos (`*.db`), el entorno virtual, los logs y las
> credenciales **no van al repositorio**. Están en el `.gitignore`.

---

## Instalación (Debian)

Requisitos: Debian 12/13, Python 3.11+, `python3-tk`.

```bash
# 1. Clonar
git clone https://github.com/CipherShadow27/SCS.git
cd SCS

# 2. Entorno virtual
python3 -m venv .venv
source .venv/bin/activate

# 3. Dependencias
pip install customtkinter Pillow

# 4. Crear la base de datos (local, no se sube)
python3 db/setup_db.py

# 5. Crear un usuario
# Edita db/user.py y pon tu contraseña en password = "****",
# luego corre:
python3 db/user.py

# 6. Correr la app
python3 main.py
```

Alias útil, en `~/.bashrc`, para no escribir el comando de limpiar
caché cada vez:

```bash
alias scs='cd /bsl-sctx/SCS && find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; python3 main.py'
```

Luego `source ~/.bashrc` y solo escribes `scs`.

---

## Configuración

- **Temas y colores:** `config/themes.json` — color por IA y ancho
  del sidebar.
- **Usuarios autorizados:** `authorized_nodes.txt` — hostnames
  autorizados para entrar. No se sube al repo.
- **Variables:** `.env` — llaves de API y secretos. Nunca se sube
  al repo. Copia `.env.example` si existe, y pon tus valores ahí.
- **Asistente:** thresholds de CPU/RAM, cooldown de notificaciones
  y nube vs local, en Extras > IA (cuando esté listo).

---

## Seguridad

- Las contraseñas se guardan como hash, nunca en claro. La base de
  datos local (`db/*.db`) **nunca** se sube a GitHub.
- Solo el administrador (BigShadow Labs) puede ejecutar las
  herramientas de laboratorio. Los demás usuarios solo pueden ver
  qué hacen, con mensajes informativos.
- Las herramientas de vulnerabilidad y OSINT son **solo para estudio
  defensivo**. No se distribuyen en la versión para el usuario
  promedio.
- Si encuentras una vulnerabilidad en SCS_App, repórtala por un
  issue, no la publiques con un exploit.

---

## Estado del proyecto

Esqueleto cerrado (diciembre 2026): login, Cerberus, Génesis, 3
módulos con terminal embebida, Salir y HUD heredado.

En curso, en este orden:
1. Scripts reales por IA (`.sh`, tipo Terminal primero)
2. Asistente Trinity (notificaciones + chat bajo demanda)
3. Extras por pestañas
4. Base de datos con roles (`admin` / `usuario`)

---

## Licencia

MIT — ver `LICENSE`.

## Créditos

- **BigShadow Labs** — https://bigshadowlabs.com
- **Shadoweb** (web pública) — https://shadoweb.pages.dev/
- Autor: CypherWolf / CipherShadow27
