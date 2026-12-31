# Asistente y personalidad

<!-- actualizacion-2026-12-21:inicio -->
## Identidad visual en pantalla (2026-12-21)

La personalidad de TrinityOX también se ve. PrimeNodeX firma el plan guiado
en las tres pantallas, porque es quien da el plan de acción; XentinelX y
CypherX detectan y dictaminan desde su zona, y su Deck responde con su
propia voz, color y botón de envío.

- PrimeNodeX: mentor rebelde, verde, `[ EJECUTAR ]`.
- XentinelX: sentinel que lee intención, morada, `[ TRANSMITE ]`.
- CypherX: defensa militar y fría, roja, `[ INYECTAR ]`.

El turno del día cambia el ambiente —etiqueta, saludo y frases de carga—,
nunca la identidad de la IA activa. En Génesis manda la IA en guardia.
<!-- actualizacion-2026-12-21:fin -->
TrinityOX no es un chatbot. Es un **asistente**: vigila en silencio, avisa
cuando algo importa y solo conversa cuando el usuario lo pide.

## La tarjeta de aviso

- Tarjeta pequeña en la esquina inferior de la ventana, con la IA que
  corresponde al evento, una línea clara y dos acciones: **Preguntar** y ✕.
- Se retira sola a los pocos segundos, nunca roba el foco, no hace ruido por
  defecto y respeta un enfriamiento por tipo de aviso para no repetir.
- IA por evento: CPU/RAM → XentinelX · firewall/Tor → CypherX · error de
  script → PrimeNodeX · turno y bienvenida → la IA en guardia.
- Los registros del asistente solo se muestran cuando el usuario los pide.

## Chat bajo demanda

Preguntar abre el chat dentro de la misma ventana, con el contexto del
evento. Cada IA tiene su conversación **independiente**: lo escrito a
PrimeNodeX no aparece en XentinelX ni en CypherX.

| IA | Personalidad | Respuesta |
|---|---|---|
| PrimeNodeX | Rebelde, directo, irónico; siempre deja un plan | Nube o local |
| XentinelX | Geek, datos primero; analiza ingeniería social | Nube o local |
| CypherX | Fría, calculadora, militar; estado / hecho / acción | Siempre local |

XentinelX analiza mensajes sospechosos con indicadores deterministas locales
antes de cualquier nube: urgencia, amenaza, falsa autoridad, premio, petición
de credenciales o códigos, enlaces acortados o por IP y dominios de
suplantación. A la nube solo llega el texto limpio con sus indicadores.

## Nube vs. local

- PrimeNodeX y XentinelX pueden usar un modelo en la nube compatible con la
  API de OpenAI (configuración en `.env`, ver README). La nube responde
  rápido y no carga el equipo; a cambio necesita internet y el texto sale a
  un tercero, por eso se redacta antes de enviar: claves, contraseñas,
  códigos, IPs, rutas, hashes y teléfonos nunca salen.
- CypherX es seguridad: responde en local, con plantillas frías y sin
  inventar estado. Si no ha validado algo, lo dice. Nunca ejecuta acciones
  desde el chat: para eso están las Acciones con confirmación y pkexec.
- Sin clave, sin internet o con error de la API, el asistente cae a
  respuestas locales. La meta a largo plazo es modelo local completo.

## Sonidos

Cada IA tiene un tono corto propio al avisar. **Apagado por defecto**: solo
suena si `SCS_SONIDO_IA=1` en el `.env` local. La voz hablada es una
posibilidad futura con síntesis local ligera; no se instala nada sin decisión
del usuario.

## Actualización 2026-12-18 — prompts detallados y guardia de intención

Los prompts de las tres IAs se reescribieron detallados conforme al lore
del proyecto y a la web pública (misión, visión y valores lealtad,
precisión y evolución), con origen, voz, contradicción y ejemplos de
tono por IA. Reglas anti-bot: variar aperturas, nada de «como IA», texto
plano sin markdown en el chat y negativas siempre en personaje. La
respuesta de la nube se limpia de markdown antes de mostrarse.

XentinelX lee la intención en las dos direcciones: el mensaje sospechoso
que llega y la petición del propio operador. Una guardia local detecta
peticiones de dañar, espiar o entrar a cuentas de terceros antes de
cualquier nube y responde en personaje, cortando y redirigiendo a
defensa, aprendizaje o laboratorio autorizado. Pedir proteger lo propio,
recuperar la cuenta propia o analizar un mensaje sospechoso no dispara
la guardia.

En la beta (Fase 5 del roadmap) el chat suma comandos estilo bot, con
`/engaño <mensaje>` en XentinelX y botón Ayuda por IA listando sus
comandos. Las acciones con privilegios siguen fuera del chat.

Sonidos por evento cerrados y validados: login correcto y erróneo,
alerta CypherX, VPN, Tor, fin de tarea y salir, con interruptor en
Extras que persiste entre sesiones.

<!-- cierre-docs-2026-12-20 -->
## Actualización 2026-12-20 — Prompts modulares en RED_NEURAL [VALIDADO]

Los prompts de la Trinity dejaron de ser un bloque pegado en pantalla y en
código. Cada IA tiene módulos versionados de **instrucciones base, reglas y
contexto dinámico**, con manifiesto de versión y fecha. El chat compone los
tres módulos en cada respuesta, con respaldo al prompt embebido si faltara
algún módulo: una sola fuente de verdad, la misma que RED_NEURAL muestra.

Solo administración abre el editor interno de cada módulo, dentro de SCS y
sin rutas visibles. Guardar crea respaldo, sube la versión del módulo y
aplica a la siguiente conversación; cancelar no toca nada. Las temperaturas
se leen de la misma fuente que usa el chat, visibles para todos y editables
solo con máximos permisos: no se oculta información, se protege la
modificación. Rol y límites de cada IA se declaran en su tarjeta, incluida
la regla bidireccional de XentinelX: también lee la intención del operador.
