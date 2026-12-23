# SCS_App — BigShadow Labs

<!-- cierre-fase1-pnx-2026-12-22:inicio -->
## Fase 1 — PrimeNodeX [PNX]

PrimeNodeX quedó integrado de principio a fin en su zona: revisa el equipo,
convierte la evidencia en un **Plan Guiado PrimeNodeX** paso a paso y acompaña
el seguimiento en su Deck, sin depender todavía de XentinelX ni CypherX.

- Contrato común de scripts (`scs_lib.sh` + `scs_lib.py`): resultado
  estructurado `scs.result/1`, estados honestos —en orden, hallazgo,
  no validado, no instalado, sin permiso, entrada inválida— y evidencia
  redactada. La terminal es detalle; la lógica lee la evidencia.
- Cinco piezas integradas una por una y validadas: arranque
  (`boot_doctor`), higiene (`cyber_hygiene`), resumen del chasis
  (`analyze_system`, botón **Inicializar BIO-CHASSIS**), discos/SMART
  (`disk_health`, **Salud de la manada** sin root y **SMART completo** con
  una sola elevación) y consolidación del plan (`plan_builder`, sin
  reejecutar sensores ni duplicar pasos).
- Cada paso del plan ofrece **Automatizar** cuando aplica, **Explicar en
  chat** y **Confirmar hecho**, con precaución ante posibles falsos
  positivos: nada se da por hecho ni se fuerza la revisión.
- Si queda un plan pendiente, PrimeNodeX avisa una sola vez al llegar a
  Génesis (**Ver plan** / **Preguntar**); si todo está en orden, silencio.

Detalle completo: [Fase 1 — PrimeNodeX](docs/fase1_pnx.md).
<!-- cierre-fase1-pnx-2026-12-22:fin -->
<!-- actualizacion-2026-12-21:inicio -->
## Interfaz de las IA y chat adaptativo

Las pantallas de PrimeNodeX, XentinelX y CypherX comparten una estructura de
cuatro zonas: terminal, **Plan Guiado PrimeNodeX**, Deck de chat y panel de
control. Cada pantalla conserva la identidad visual de su IA sin perder
coherencia: la seguridad no tiene por qué ser siempre cuadrada.

- Plan guiado por pasos, con **Automatizar**, **Explicar en chat** y
  **Confirmar hecho** para avanzar sin repetir tareas.
- Deck con identidad según la pantalla activa y, en Génesis, según la IA en
  guardia.
- Atajos de chat sin botones: `/clear`, `/historial`, `/ayuda` y `/cerrar`.
- Acciones en orden fijo, con Historial y Limpiar terminal siempre visibles.

Detalle completo: [Interfaz de las IA](docs/interfaz_ia.md).
<!-- actualizacion-2026-12-21:fin -->

<!-- readme-screenshots-scs:inicio -->
## Capturas

SCS en una sola ventana: Génesis, las tres IA con su Plan Guiado PrimeNodeX y Deck, y KERNEL con roles y registro de eventos. Pulsa una captura para verla en tamaño completo.

<table>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/01-genesis-alerta-tor.png"><img src="docs/screenshots/01-genesis-alerta-tor.png" alt="Génesis con CypherX en guardia y aviso de sesión Tor aislada." width="100%"></a><br><strong>Génesis — alerta Tor.</strong> Génesis con PrimeNodeX en guardia y aviso de sesión Tor aislada.</td>
<td width="50%" valign="top"><a href="docs/screenshots/02-primenodex-plan-guiado.png"><img src="docs/screenshots/02-primenodex-plan-guiado.png" alt="PrimeNodeX traduce un hallazgo SMART a precaución y plan guiado sin forzar al operador." width="100%"></a><br><strong>PrimeNodeX — Plan Guiado.</strong> PrimeNodeX traduce un hallazgo SMART a precaución y plan guiado sin forzar al operador.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/03-xentinelx-intrusiones.png"><img src="docs/screenshots/03-xentinelx-intrusiones.png" alt="XentinelX revisa dispositivos e intrusiones y deja el dictamen en su Deck." width="100%"></a><br><strong>XentinelX — intrusiones.</strong> XentinelX revisa dispositivos e intrusiones y deja el dictamen en su Deck.</td>
<td width="50%" valign="top"><a href="docs/screenshots/04-cypherx-auditoria.png"><img src="docs/screenshots/04-cypherx-auditoria.png" alt="CypherX audita persistencia y arranque; Plan Guiado PrimeNodeX confirma que no hay pasos pendientes." width="100%"></a><br><strong>CypherX — auditoría.</strong> CypherX audita persistencia y arranque; Plan Guiado PrimeNodeX confirma que no hay pasos pendientes.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/05-genesis-atajos-chat.png"><img src="docs/screenshots/05-genesis-atajos-chat.png" alt="Chat de la IA en guardia con atajos /clear, /historial, /ayuda y /cerrar." width="100%"></a><br><strong>Chat — atajos del Deck.</strong> Chat de la IA en guardia con atajos /clear, /historial, /ayuda y /cerrar.</td>
<td width="50%" valign="top"><a href="docs/screenshots/06-kernel-roles-permisos.png"><img src="docs/screenshots/06-kernel-roles-permisos.png" alt="KERNEL administra roles FIXER, RUNNER, VIGÍA y GHOST con permisos auditados." width="100%"></a><br><strong>KERNEL — roles y permisos.</strong> KERNEL administra roles FIXER, RUNNER, VIGÍA y GHOST con permisos auditados.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/07-kernel-registro-eventos.png"><img src="docs/screenshots/07-kernel-registro-eventos.png" alt="Registro estructurado de eventos por categoría y nivel dentro de KERNEL." width="100%"></a><br><strong>KERNEL — registro de eventos.</strong> Registro estructurado de eventos por categoría y nivel dentro de KERNEL.</td>
<td width="50%" valign="top"><a href="docs/screenshots/08-kernel-herramientas.png"><img src="docs/screenshots/08-kernel-herramientas.png" alt="KERNEL UTIL_DECK con utilidades del sistema y laboratorio." width="100%"></a><br><strong>KERNEL — herramientas.</strong> UTIL_DECK con utilidades del sistema y laboratorio.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/09-genesis-alerta-xnx.png"><img src="docs/screenshots/09-genesis-alerta-xnx.png" alt="Génesis en turno matutino con tarjeta discreta de restricción XentinelX nivel 3." width="100%"></a><br><strong>Génesis — alerta XentinelX.</strong> Tarjeta discreta de restricción por capacidad, con Ver en XNX y Entendido.</td>
<td width="50%"></td>
</tr>
</table>
<!-- readme-screenshots-scs:fin -->

**TrinityOX · Core System**
*Protegiendo la manada con garras digitales.*

SCS_App es la aplicación de escritorio de BigShadow Labs para Debian. Unifica en
una sola ventana los módulos de TrinityOX, la inteligencia colectiva de tres
IAs, con terminal embebida, herramientas del sistema, asistente no invasivo y
monitoreo de seguridad en vivo.

> Filosofía del proyecto: **enseñar sin ocultar nada.** El usuario puede ver qué
> hace cada herramienta antes de ejecutarla; las herramientas de laboratorio
> quedan reservadas al administrador.

- Sitio del proyecto: https://bigshadowlabs.pages.dev/
- Estado: **beta 0.1.0-beta en desarrollo activo** (ver `docs/roadmap.md`)
- Plataforma de referencia: Debian 13, Python 3.13, XFCE

## TrinityOX

Una sola mente, tres vistas. Cada IA tiene rol, color, personalidad y turno de
guardia propios, y su conversación es independiente de las demás.

| IA | Clave | Rol | Color |
|---|---|---|---|
| PrimeNodeX | PRI / PNX | Lógica, líder y arquitecto. Contacto directo con el usuario; siempre deja un plan | Verde |
| XentinelX | XEN / XNX | Visión y centinela. Vigilancia de recursos y análisis de ingeniería social | Morado |
| CypherX | CYP / CPX | Defensa y guardián. Respuesta de seguridad inmediata ante riesgo alto | Rojo |

Turnos de guardia: 06:00–11:59 PrimeNodeX · 12:00–18:59 XentinelX ·
19:00–05:59 CypherX. La IA en guardia no lleva botón en Génesis: se entra por
el dock y ella misma ofrece ejecutar su análisis con una tarjeta.

## Qué incluye hoy

- **Una sola ventana, sin popups.** Login, carga Cerberus, Génesis, módulos,
  KERNEL y Salir cambian dentro de la misma ventana. El único
  diálogo externo es el del sistema (Polkit/pkexec) cuando una acción
  requiere privilegios.
- **Génesis en vivo.** Tarjetas de las tres IAs, dock de control, diálogo de
  personalidad, `SISTEMA // EN VIVO` (CPU/RAM reales) y `RED // EN VIVO` con
  interfaz física, velocidades de entrada/salida cada segundo y estado
  `SUPERFICIE` / `TOR` con `[VPN ACTIVA|DESACTIVADA]` siempre visible.
  `SYSTEM_PULSE // LIVE_FEED` dibuja el tráfico real: verde entrada, morado
  salida.
- **Módulos con terminal embebida.** Cada IA ejecuta sus scripts dentro de la
  ventana, con estado en espera / ejecutando / listo / error.
- **Scripts reales por IA.** XentinelX: CPU, RAM e intrusiones. CypherX:
  estado y análisis de solo lectura, y acciones de contención con root solo
  tras confirmación explícita. PrimeNodeX: análisis completo del equipo.
- **Herramientas.** Utilidades del sistema con salida en vivo en terminal
  fija, una salida limpia a la vez y cancelación segura del proceso completo.
- **Asistente Trinity.** No es un chatbot: avisa con una tarjeta no invasiva
  (Preguntar / ✕, se retira sola, nunca roba el foco) y el chat solo se abre
  bajo demanda, independiente por IA.
- **Sensor .onion.** XentinelX detecta actividad Tor no autorizada y CypherX
  aplica la regla de riesgo definida en `docs/sensor_onion_red.md`.

## Instalación (Debian)

Requisitos: Debian 13, Python 3.11 o superior, `python3-tk` y `python3-venv`.

```bash
git clone https://github.com/CipherShadow27/SCS.git
cd SCS
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

SCS_App está pensado para equipos modestos: sin dependencias pesadas, lecturas
de sistema desde `/proc` y procesos ligeros. No requiere GPU dedicada.

## Configuración

La configuración local vive en un archivo `.env` en la raíz del proyecto.
**Ese archivo nunca se sube al repositorio** (ver `docs/seguridad_secretos.md`).

```ini
SCS_LLM_BASE_URL=https://api.groq.com/openai/v1
SCS_LLM_MODEL=openai/gpt-oss-120b
SCS_LLM_API_KEY=
SCS_SONIDO_IA=0
```

PrimeNodeX y XentinelX pueden responder con un modelo en la nube compatible
con la API de OpenAI; sin clave o sin internet, el asistente cae a respuestas
locales. CypherX responde siempre en local. Antes de enviar cualquier texto a
la nube, el sistema redacta claves, contraseñas, códigos, IPs, rutas, hashes
y teléfonos.

## Seguridad en una frase

Solo lectura por defecto; toda acción con privilegios exige confirmación en
ventana y la contraseña la pide el sistema vía Polkit — SCS nunca ve ni guarda
tu contraseña. Detalle completo en `docs/seguridad_secretos.md`.

## Documentación

| Documento | Contenido |
|---|---|
| `docs/architecture.md` | Arquitectura de la ventana única y flujo de pantallas |
| `docs/scripts_trinityox.md` | Convenciones y catálogo de scripts por IA |
| `docs/sensor_onion_red.md` | Sensor .onion, regla CypherX y panel RED // EN VIVO |
| `docs/asistente_personalidad.md` | Asistente, personalidades, nube vs. local y sonidos |
| `docs/seguridad_secretos.md` | Secretos, privilegios y reglas de laboratorio |
| `docs/changelog.md` | Cambios validados por fecha y commit |
| `docs/devlog.md` | Diario de trabajo y decisiones |
| `docs/roadmap.md` | Pendientes hacia la beta, en orden |

## Colaborar

Lee `CONTRIBUTING.md` antes de proponer cambios: lógica antes que código,
convenciones de nombres `scs_*`, una sola ventana y documentación actualizada
en el mismo commit que el avance.

## Licencia

Ver el archivo `LICENSE` en la raíz del repositorio.

---

*BigShadow Labs — La manada del futuro nunca duerme: protege la red con
garras digitales.*
