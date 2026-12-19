# Devlog

Diario de trabajo de BigShadow Labs: decisiones, validaciones y correcciones.
El changelog dice qué cambió; este diario dice por qué.

## 2026-12-18 — La Trinity deja de sonar a bot

- Los prompts cortos de adjetivos producían respuestas de bot. Se
  reescribieron detallados desde el lore del proyecto y la web pública:
  origen, voz, contradicción, relación entre hermanas, misión y valores,
  con ejemplos de tono. Validado en pantalla por el operador: ya son
  acordes a las personalidades diseñadas.
- Hallazgo de la validación: ante una petición indebida, el modelo en
  la nube respondía con la negativa genérica de bot, pisando la
  personalidad. Solución de arquitectura, no de prompt: guardia local de
  intención que detecta la petición antes de la nube y responde en
  personaje. El modelo en la nube no entrena con el uso; la personalidad
  mejora iterando prompt y reglas locales.
- Principio que queda fijado: la ingeniería social de XentinelX mira en
  las dos direcciones. Muchas veces es el propio usuario quien quiere
  cometer algo indebido y eso no lo ve ningún antivirus.
- Sensor `.onion` conectado a la tarjeta: XentinelX detecta, CypherX
  dictamina. Se validó primero el silencio (Tor y VPN en uso normal,
  incluido buscador `.onion`) y después la simulación de niveles. Esta
  fase solo avisa; la acción automática espera a que la tarjeta tenga
  credibilidad probada.
- Lluvia de ideas de la beta cerrada con análisis de viabilidad contra
  la máquina real. Decisiones del operador: roles y Laboratorio entran
  a la beta sustituyendo condicionales; anti-engaño como comando de
  chat `/engaño` con Ayuda por IA; ClamAV programado en horario muerto;
  cerrar normal con botón de bandeja como referencia comunicada en
  personaje; Extras rediseñado por rol tras revisar capturas reales;
  salud de la manada y SMART como primer script nuevo. Detalle y fases
  en `roadmap.md`.

## 2026-12-16 — RED en vivo y sensor .onion

- El sensor .onion se probó en vivo en cinco estados (sin Tor, Tor sin VPN,
  Tor con VPN, VPN sin Tor, tras cerrar Tor): sin falsas alarmas. La primera
  versión se quedaba pegada escaneando todo el home; se acotó el escaneo
  (solo texto, límites de tamaño y tiempo) porque dentro de SCS un sensor
  pegado causaría errores en cadena.
- Regla de CypherX ante riesgo alto: matar solo el proceso sospechoso,
  contención solo si hay persistencia y reportar la evidencia sin borrarla.
  Cambiar MAC o bloquear IPs no corta una fuga por Tor.
- RED // EN VIVO quedó validado tras corregir tres detalles encontrados en
  uso real: la actualización moría en silencio por un `.pack()` encadenado,
  faltaba importar la interfaz física y la detección de Proton VPN parpadeaba
  porque su interfaz reporta estado `UNKNOWN` con el túnel activo.
- Punto grabado en Git (`c8460ec`) antes de seguir agregando: si algo se
  rompe, se regresa a ese commit.
- Se decidió pausar el analizador de enlaces de Telegram: no es algo que un
  usuario normal ocupe; la mayoría usa WhatsApp. Prioridad al analizador Tor.

## 2026-12-14 / 15 — Debian diario y laboratorio Tor

- Debian quedó completo como sistema de diario (multimedia, oficina,
  seguridad) y se creó punto de restauración. Decisión: dejar de instalar;
  lo que falta se decide por necesidad, no por catálogo.
- Tor Browser se instaló siguiendo solo la página oficial, sin tutoriales de
  terceros. Validado entrando a un .onion conocido, cerrando y comprobando
  que no queda rastro.
- Laboratorio de medición: Tor sin VPN y con VPN primero, revisando puertos
  y captura de tráfico, para diseñar el sensor con datos reales. Hallazgo
  clave: con VPN primero solo se ve el túnel, así que el sensor debe mirar
  procesos y puertos locales, no solo la red.

## 2026-12-11 — Trinity real y asistente Fase 2

- Los tres módulos ejecutan scripts reales en la terminal embebida.
  Herramientas quedó completa con terminal fija y cancelación segura:
  el usuario manda sobre los procesos largos.
- Root con pkexec: SCS nunca ve la contraseña. Se validó activando y
  desactivando contención real.
- Nube para PrimeNodeX y XentinelX, local para CypherX. La clave vive solo
  en `.env` local. Cada IA con su chat independiente, sin mezclar
  conversaciones.

## 2026-12-06 — Asistente Fase 1

- Tarjetas de aviso probadas con eventos reales de CPU, RAM y error.
  Confirmado el concepto: asistente que avisa, no chatbot que interrumpe.
- Debian endurecido para red compartida y punto de restauración creado.

## 2026-12-04 / 05 — Esqueleto

- Decisión fundacional: una sola ventana para todo, como la web. Login,
  Cerberus, Génesis y módulos dentro del mismo marco.
- TrinityOX definida como una mente con tres vistas y turnos de guardia.
  Laboratorio solo para administrador, con explicación visible para todos:
  enseñar sin ocultar nada.
