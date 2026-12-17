# Asistente y personalidad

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
