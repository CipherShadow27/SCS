# SCS_App — BigShadow Labs

<!-- beta25-2027-01-01:inicio -->
## Beta 2.5 — Genesis (v0.2.5)

SCS entra en su interfaz nueva de cuatro secciones con **CerberOX**
montado en Génesis: terminal y ojo del árbitro local por reglas, sin
comunicación directa con el usuario. Su canal es visual —estado,
apariencia y tarjetas— y dictamina sobre los votos redactados de la
Trinidad; ninguna IA está por encima del operador.

- **PrimeNodeX conectado de principio a fin:** terminal, Plan Guiado,
  Deck mentor y panel (Acciones / Revisiones / Root) trabajando
  juntos. El diagnóstico principal se ejecuta en Génesis sin saltar
  de pantalla y, si hay falla, el dock habilita **Asistencia PNX**
  en todas las pantallas menos la suya.
- **XentinelX definida y validada:** Intrusiones, Exposición, CPU,
  RAM, Auditoría y Fuga DNS, más los comandos locales del Deck
  (`/engaño`, `/comando`, `/metadatos`, `/payload`, `/enlace`,
  `/revisar`, `/apelar`). El clasificador lee **intención antes que
  palabra**: la defensa nunca se bloquea ni se delega, el
  laboratorio se valida por propósito, objetivo, alcance y
  autorización, y la escalera pausa solo la capacidad riesgosa,
  nunca la cuenta, el equipo ni la defensa.
- **Canales en tiempo real:** el ojo, el dock y la terminal coinciden
  en Superficie, VPN (amarillo+azul), Tor (rojo claro+azul) y
  Tor+VPN (amarillo/rojo/azul), con mensajes de guardia y tips
  discretos en la terminal de Génesis y pie en movimiento en las
  demás pantallas.
- **KERNEL completo y modular** en su pantalla: NÚCLEO, RED_NEURAL,
  UTIL_DECK, HARDWARE y DOSSIER, en azul CerberOX.
- **Enseñar sin ocultar:** cuando una acción no puede validarse por
  permisos del entorno, SCS lo declara **NO VALIDADO** y muestra el
  comando exacto para ejecutarlo en terminal; nunca da nada por
  hecho.
- **Pendiente declarado:** conectar la base de CypherX a la par de
  PNX/XNX y, con las tres bases listas, validar el contrato
  completo de CerberOX (veredicto, contención primero, tarjeta
  compartida redactada y modo autónomo sin CerberOX).

La siguiente beta se declara cuando PrimeNodeX funcione con todos
sus scripts junto a CerberOX, la estética esté revisada pantalla
por pantalla y el código se mantenga modular donde el script lo
permita.
<!-- beta25-2027-01-01:fin -->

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

SCS en una sola ventana, v0.2.5 Beta Genesis: login por turno de
guardia, carga Cerberus, Génesis con terminal y ojo CerberOX,
PrimeNodeX con Plan Guiado, XentinelX en defensa y KERNEL. Pulsa
una captura para verla en tamaño completo.

<table>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/01-login-matutino.png"><img src="docs/screenshots/01-login-matutino.png" alt="Login en turno matutino con PrimeNodeX en guardia y perímetro de credenciales en rojo CypherX." width="100%"></a><br><strong>Login — matutino.</strong> PrimeNodeX en guardia; el perímetro de credenciales permanece en rojo CypherX.</td>
<td width="50%" valign="top"><a href="docs/screenshots/02-carga-cerberus.png"><img src="docs/screenshots/02-carga-cerberus.png" alt="Carga Cerberus con protocolo de autorización Trinity y auditoría de arranque." width="100%"></a><br><strong>Carga — Cerberus.</strong> Protocolo de autorización Trinity y auditoría de arranque.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/03-genesis-nocturno.png"><img src="docs/screenshots/03-genesis-nocturno.png" alt="Génesis en turno nocturno con CypherX en guardia, dock ampliado y ojo CerberOX en reposo." width="100%"></a><br><strong>Génesis — nocturno.</strong> CypherX en guardia, dock ampliado, terminal y ojo CerberOX.</td>
<td width="50%" valign="top"><a href="docs/screenshots/04-genesis-tor.png"><img src="docs/screenshots/04-genesis-tor.png" alt="Génesis en turno vespertino con canal Tor activo en dock, terminal y ojo CerberOX." width="100%"></a><br><strong>Génesis — Tor.</strong> Canal Tor en rojo claro y azul, coincidiendo en dock, terminal y ojo.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/05-genesis-tor-vpn.png"><img src="docs/screenshots/05-genesis-tor-vpn.png" alt="Génesis con Tor y VPN activos detectados en tiempo real." width="100%"></a><br><strong>Génesis — Tor+VPN.</strong> Detección en tiempo real: amarillo, rojo y azul en el ojo CerberOX.</td>
<td width="50%" valign="top"><a href="docs/screenshots/06-primenodex-plan-guiado.png"><img src="docs/screenshots/06-primenodex-plan-guiado.png" alt="PrimeNodeX con Plan Guiado activo, Deck mentor y panel de control." width="100%"></a><br><strong>PrimeNodeX — Plan Guiado.</strong> Paso activo con Atender, Tomar como resuelto, Explicar en chat y Confirmar hecho.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/07-xentinelx-defensa.png"><img src="docs/screenshots/07-xentinelx-defensa.png" alt="XentinelX explica defensa separando hecho, inferencia y no validado." width="100%"></a><br><strong>XentinelX — defensa.</strong> Hecho, inferencia y no validado, sin delegar ni bloquear la defensa.</td>
<td width="50%" valign="top"><a href="docs/screenshots/08-kernel-util-deck.png"><img src="docs/screenshots/08-kernel-util-deck.png" alt="KERNEL UTIL_DECK con dock reducido y utilidades del sistema." width="100%"></a><br><strong>KERNEL — UTIL_DECK.</strong> Centro de control modular en azul CerberOX, dock reducido.</td>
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
- Estado: **v0.2.5 Beta Genesis (Beta 2.5) en desarrollo activo** (ver `docs/roadmap.md`)
- Plataforma de referencia: Debian 13, Python 3.13, XFCE

## TrinityOX

Una sola mente, tres vistas. Cada IA tiene rol, color, personalidad y turno de
guardia propios, y su conversación es independiente de las demás.

| IA | Clave | Rol | Color |
|---|---|---|---|
| PrimeNodeX | PNX | Lógica, líder y arquitecto. Contacto directo con el usuario; siempre deja un plan | Verde |
| XentinelX | XNX | Visión y centinela. Vigilancia de recursos y análisis de ingeniería social | Morado |
| CypherX | CPX | Defensa y guardián. Respuesta de seguridad inmediata ante riesgo alto | Rojo |

Turnos de guardia: 06:00–11:59 PrimeNodeX · 12:00–18:59 XentinelX ·
19:00–05:59 CypherX. La IA en guardia relabela el marco en su voz y
color, nunca la función.

Sobre la Trinidad actúa **CerberOX**, árbitro local por reglas: escucha
los votos redactados de las tres IA, contiene primero y condena solo
con evidencia completa. No usa modelo en la nube ni habla directo con
el usuario; su canal es visual. PrimeNodeX y XentinelX pueden usar un
modelo en la nube con redacción previa; CypherX y CerberOX son
locales.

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
