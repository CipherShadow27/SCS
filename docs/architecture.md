# Arquitectura

SCS_App es una aplicación de escritorio en Python (CustomTkinter) para
Debian. Su decisión de arquitectura central es simple y no negociable:
**todo ocurre en una sola ventana**, igual que en la web del proyecto. No hay
ventanas secundarias ni popups; las pantallas se intercambian dentro del área
principal. El único diálogo externo es el de Polkit cuando una acción
requiere privilegios, y ese lo muestra el sistema operativo.

## Flujo de pantallas

```text
Login ──► Cerberus (carga) ──► Génesis ──┬─► Módulo PrimeNodeX
                                         ├─► Módulo XentinelX
                                         ├─► Módulo CypherX
                                         ├─► KERNEL
                                         └─► Salir ──► Login
```

- **Login.** Marco táctico con LED según la IA en guardia, logo BigShadow
  Labs con retroiluminación, terminal Trinity en vivo (frases con efecto
  máquina de escribir, limpiar, pausar, forzar siguiente y `exit`), tarjeta
  de acceso centrada con iconos de campo y mostrar contraseña, las tres IA
  con anillo de color —la guardia más grande y con anillo marcado— y enlaces
  sociales minimalistas que abren en el navegador externo y quedan
  registrados en la terminal. Al ingresar, la contraseña se cifra
  visualmente antes de pasar a Cerberus; si falla, la tarjeta se sacude y
  los intentos quedan pausados por seguridad.
- **Cerberus.** Pantalla de carga con las tres cabezas: la IA en guardia a
  todo color y las demás atenuadas, indicadores SYS/SEC/NET/PWR y sello de
  acceso concedido. Las imágenes de lobo de Cerberus son exclusivas de esta
  pantalla; Génesis y los módulos usan las formas principales de cada IA.
- **Génesis.** Lobby del sistema: tarjetas de TrinityOX, IA en guardia,
  dock de control, tarjetas de alerta en una sola posición con cola y
  contador, y chat de la guardia bajo demanda. Salir es un botón
  rectangular tipo paro de emergencia.
- **Módulos IA.** Esquema de cuatro secciones idéntico en las tres IA:
  terminal y Plan Guiado arriba, Deck de chat amplio abajo a la izquierda y
  Acciones/Root abajo a la derecha. El Plan Guiado es siempre de
  PrimeNodeX. El script completo de cada IA vive en su tarjeta de Génesis,
  no dentro de su pantalla.
- **KERNEL.** Configuración del aplicativo en pestañas NÚCLEO, RED_NEURAL,
  UTIL_DECK, HARDWARE y DOSSIER, dentro de la misma ventana.

## IA en guardia

La interfaz cambia de identidad según el turno, sin cambiar la función:
6–12 PrimeNodeX, 12–19 XentinelX y 19–6 CypherX. El marco, los encabezados,
las tarjetas y el pie toman la voz y el color de la guardia; los destinos
GÉNESIS/PNX/XNX/CPX/KERNEL y SALIR permanecen literales. El cambio de turno
se repinta en vivo sin cerrar la aplicación.

## Estructura del proyecto

```text
SCS/
├── main.py            Punto de entrada
├── ui/
│   ├── login_frame.py     Login
│   ├── dashboard_frame.py Génesis, dock y KERNEL
│   ├── screens/           Pantallas PNX, XNX y CPX
│   └── widgets/
│       ├── chat/          Deck, overlay y terminal Trinity
│       ├── ia/            Esquema IA, personalidad y notificaciones
│       ├── carga/         Cerberus y pantallas de carga
│       ├── efectos/       Marco táctico, glitch y efecto cifrado
│       └── entradas/      Iconos de campo y sociales
├── core/
│   ├── app.py             Flujo de ventana única
│   ├── auth_manager.py    Autenticación y roles
│   ├── sesion.py          Sesión activa
│   ├── registro/          Manifiestos, chequeos y expediente
│   ├── ia/                Acciones, planes y puentes entre IA
│   ├── kernel/            Salud, extras y base de roles
│   ├── red/               Red en vivo y sensor .onion
│   ├── sistema/           Turnos, recursos, temas y ejecución root
│   └── lib/               Librería común scs_lib
├── brain/             Prompts modulares y clasificador de intención
├── TrinityOX/
│   ├── pnx/           Superficies de PrimeNodeX
│   ├── xnx/           Superficies de XentinelX
│   └── cpx/           Superficies de CypherX
├── assets/            Imágenes, fuentes y sonidos
├── data/  db/         Datos locales y base de datos (nunca en el repo)
├── docs/              Esta documentación
└── tests/             Pruebas
```

Nombres funcionales en `core/` y `ui/widgets/`; nombres de identidad
cyberpunk solo en las superficies de cada IA. Ningún script suelto: cada
archivo vive en la carpeta de su función y las pantallas llaman módulos
compartidos en vez de mezclar responsabilidades.

## Fases

1. **PrimeNodeX** — cerrada: Plan Guiado, Deck, scripts de salud y
   consolidación sin re-ejecutar.
2. **XentinelX** — cerrada: clasificador de intención, escalera de
   restricción solo sobre la acción, apelación y comandos locales de
   análisis de engaño, comandos, metadatos, payloads y enlaces.
3. **PrimeNodeX + XentinelX** — comunicación entre IA: la evidencia de
   XentinelX alimenta el resumen y el Plan Guiado de PrimeNodeX.
4. **CypherX** — defensa local y contención.
5. **XentinelX + CypherX.**
6. **Trinity completa** — beta final.
7. **SCS FINAL** — instalador probado fuera de producción.

## Principios

- **Modular:** un módulo roto se repara sin tocar los demás. Las funciones
  nuevas se integran sobre las pantallas validadas, no las reemplazan.
- **Ligero:** pensado para hardware modesto; pantallas ocultas dormidas,
  un trabajo a la vez y sin efectos que muevan ventanas ni dejen procesos
  vivos.
- **Coherente:** los mensajes emergentes los emite solo la interfaz Python;
  los scripts escriben en la terminal embebida con nombre de producto,
  nunca con nombre de archivo.
- **Seguro por defecto:** solo lectura salvo confirmación explícita; root
  solo vía pkexec y solo para el rol FIXER, sin que la app vea la
  contraseña. Secretos solo en `.env` local; nada del equipo del operador
  viaja en el repositorio.
- **Roles:** FIXER, RUNNER, VIGÍA y GHOST en la interfaz, con permisos por
  acción. VIGÍA conversa pero no ejecuta; GHOST es el laboratorio.
- **Privacidad:** información visible sin ser reveladora; usuario y rol
  solo en NÚCLEO, datos sensibles enmascarados, documentos y prompts dentro
  de SCS y solo la web oficial abre el navegador.

## cierre 2026-12-26/27 — cadena de pantallas
`main.py` -> `core/app.py` -> `ui/cp_login_frame.py` (Cerberus Perimeter + gate) -> `ui/widgets/carga/cv_loading_frame.py` (Cerberus Veil) -> `ui/dashboard_frame.py` (Génesis/PNX/XNX/CPX/KERNEL).
Guardia y tema: `core/sistema/scs_guardia.py`. Efectos: `ui/widgets/efectos/scs_fx_phantom.py` + marco táctico/HUD. Auth: `core/auth_manager.py` + `roles_db`; núcleo criptográfico CPX en `core/ia/cpx_kernel_scs.py`. Detalle de Cerberus en `docs/cerberus_docs.md`.


## Beta 2.5 — CerberOX como subsistema
CerberOX vive aislado dentro de TrinityOX (`TrinityOX/cerberox/`) con
sus widgets, configuración visual y funcionamiento; las rutas apuntan
solo a su carpeta. Valida el ecosistema en segundo plano y comunica
por tarjetas y estado visual, sin canal directo con el usuario.

Flujo: login CerberOX → carga/transición → Génesis (panel CerberOX +
tarjetas IA + dock) → vistas PNX/XNX/CPX/KERNEL de 4 secciones.

Si CerberOX se desconecta, SCS entra en modo autónomo: sigue
protegiendo con sensores, tarjetas y registro, pero no toma
veredictos de cerrar o no puertos ni decisiones finales de las IA
hasta que CerberOX sea desplegado y reintegrado. Una contaminación
queda contenida en su carpeta, sin salir a la raíz.

<!-- docs-beta25-2027-01-01 -->
## Validación CerberOX — estado 2027-01-01
Validado: arranque login → carga → Génesis con CerberOX montado sin
ventana extra; canales VPN/Tor/Tor+VPN con colores cerrados y
coincidencia ojo/dock/terminal; simulador de arbitraje (consulta
normal, inyección frenada, contención CPX, ingeniería social N3 y
estrés 10x) sin picos de RAM ni hilos; bases PNX y XNX conectadas.
Pendiente: base CPX y, con las tres, veredicto entre IA, contención
CPX primero, tarjeta compartida redactada y desconexión en modo
autónomo sin veredictos de puertos.
