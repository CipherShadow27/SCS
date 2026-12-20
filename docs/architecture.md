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
                                         ├─► Extras / Herramientas
                                         └─► Salir ──► Login
```

- **Login.** Tarjeta de acceso centrada, terminal decorativa y las tres IAs.
  Foco automático y navegación con Enter.
- **Cerberus.** Pantalla de carga con las tres cabezas: la IA en guardia a
  todo color y las demás atenuadas, indicadores SYS/SEC/NET/PWR y sello de
  acceso concedido. Las imágenes de lobo de Cerberus son exclusivas de esta
  pantalla; Génesis y los módulos usan las formas principales de cada IA.
- **Génesis.** Lobby del sistema: tarjetas de TrinityOX, IA en guardia en
  forma humana, dock de control, diálogo de personalidad, `SISTEMA // EN
  VIVO` y `RED // EN VIVO`. Salir es un botón rectangular tipo paro de
  emergencia.
- **Módulos.** Cada IA tiene su pantalla con terminal embebida: encabezado,
  estado del script (en espera / ejecutando / listo / error), reloj en vivo
  e Inicializar. Desde Génesis, el botón de cada IA no-guardia ejecuta todos
  sus scripts; el dock entra al módulo sin ejecutar, para elegir uno.
- **Extras / Herramientas.** Pestañas General, IA, Herramientas y Sistema,
  dentro de la misma ventana. En Herramientas la terminal es fija arriba y
  solo desplazan las tarjetas; cada herramienta limpia la salida anterior y
  puede cancelarse con un botón que termina el árbol de procesos completo.

## Estructura del proyecto

```text
SCS/
├── main.py            Punto de entrada
├── ui/                Pantallas y widgets (login, Cerberus, Génesis, módulos)
├── core/              Núcleo: tema, red en vivo, ejecución root, sonidos
│   └── lib/           Librerías bash compartidas (scs_lib.sh y visuales)
├── logic/             Lógica de negocio
├── brain/             Asistente Trinity y cerebro de chat
├── config/            Configuración
├── data/  db/         Datos y base de datos local
├── docs/              Esta documentación
├── tests/             Pruebas (nunca código definitivo)
├── assets/            Imágenes y sonidos
├── logs/              Bitácoras locales
└── TrinityOX/
    ├── pnx/           Scripts de PrimeNodeX
    ├── xnx/           Scripts de XentinelX
    ├── cpx/           Scripts de CypherX
    └── util_deck/           Herramientas
```

## Principios

- **Modular:** un módulo roto se repara sin tocar los demás. Las funciones
  nuevas se integran sobre las pantallas validadas, no las reemplazan.
- **Ligero:** lecturas de CPU, RAM y red desde `/proc`, sin dependencias
  pesadas. Pensado para hardware modesto.
- **Coherente:** los mensajes emergentes los emite solo la interfaz Python;
  los scripts escriben en la terminal embebida (ver `scripts_trinityox.md`).
- **Seguro por defecto:** solo lectura salvo confirmación explícita; root
  solo vía pkexec, sin que la app vea la contraseña.

## Extras en la beta (decidido 2026-12-18)

Diseño cerrado tras revisar capturas reales; depende de la base de datos
con roles (Fase 2 del roadmap). Génesis queda como está.

- **General:** sin selectores de tema e idioma (post-beta; no se promete
  lo que no existe). Usuario logueado visible en línea del dock con su
  rol y constancia en General. Botón de bandeja como referencia: al
  pulsarlo, tarjeta de la IA en guardia indicando fase beta y
  habilitación próxima. Cerrar sigue siendo cerrar normal.
- **Acerca de:** pestaña propia con quiénes somos resumido, misión y
  valores, contacto y botón hacia la web pública.
- **IA:** prompts solo con máximos permisos; temperaturas en solo
  lectura para roles normales y editables para administración. Fuente
  única de prompts entre Extras y el chat.
- **Herramientas:** modo experto solo con máximos permisos, con
  Laboratorio dentro y terminal dedicada coherente con la de
  Herramientas.
- **Sistema:** logs en vivo, estado en tiempo real de IA en nube y
  local, IP pública enmascarada por defecto.

<!-- cierre-docs-2026-12-20 -->
## Actualización 2026-12-20 — Pantalla KERNEL [VALIDADO]

La antigua pantalla Extras es ahora **KERNEL** en la interfaz, dentro de la
misma ventana única. Solo cambió la etiqueta visible y la organización; los
módulos internos conservan su nombre para no romper lo validado.

| Pestaña | Responsabilidad |
|---|---|
| NÚCLEO | Sesión, sonido, idioma/formato regional, arranque y sesión, actualizaciones manuales, limpieza propia |
| RED_NEURAL | Estado nube/local, rol y límites por IA, temperaturas, prompts modulares versionados |
| UTIL_DECK | Utilidades públicas y Laboratorio solo con máximos permisos |
| HARDWARE | Telemetría de módulos, equipo/red con privacidad, registro de eventos |
| DOSSIER | Identidad, créditos, contacto oficial y documentos en visor interno |

Principios que la pantalla cumple: información visible sin ser reveladora
(usuario solo en NÚCLEO, datos sensibles enmascarados, ticker sin IP
pública); modificación protegida por permisos sin ocultar información
(temperaturas y prompts); nada sale de SCS salvo la web oficial; y un solo
punto de decisión de administración en la sesión, listo para que la beta lo
sustituya por roles reales sin tocar la pantalla.

Salir también forma parte de la arquitectura de cierre: confirmación en la
misma ventana, limpieza solo de procesos hijos propios verificados,
registro de la salida y cierre. Cancelar no altera ningún proceso.
