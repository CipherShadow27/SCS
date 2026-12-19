# Seguridad y secretos

SCS es un producto de seguridad: sus propias reglas son las primeras que debe
cumplir. Este documento es el contrato mínimo para quien colabore.

## Secretos

- El archivo `.env` (claves de API y configuración local) vive solo en el
  equipo del usuario. **Nunca** se sube al repositorio, ni se pega en chats,
  issues o capturas.
- Tampoco se suben bases de datos locales, credenciales, respaldos de editor
  (`*.py~`) ni archivos personales.
- Antes de cada commit: `git status --short` y confirmar que no aparece
  ningún secreto. Si una clave se expone, se revoca y se genera otra; no se
  «esconde» con otro commit.
- Antes de enviar texto a un modelo en la nube, el asistente redacta claves,
  contraseñas, códigos, IPs, rutas, hashes y teléfonos. CypherX nunca sale a
  la nube.

## Privilegios

- Solo lectura por defecto. Toda acción que modifica el sistema exige
  confirmación explícita en ventana y `--confirmar` en el script.
- Root solo vía **pkexec/Polkit**: la contraseña la pide el sistema y SCS
  nunca la ve, la guarda ni la registra.
- Nada de desconexiones de red, cambios de MAC o borrados automáticos por
  una alerta. La respuesta de riesgo alto está definida en
  `sensor_onion_red.md`: proceso sospechoso primero, contención solo con
  persistencia, evidencia intacta.

## Laboratorio

Las herramientas de estudio defensivo viven separadas del uso general:

- Solo el administrador puede ejecutarlas. Otros usuarios ven una explicación
  informativa de qué hace cada una — enseñar sin ocultar nada.
- Todo intento de ejecución no autorizado queda registrado para XentinelX.
- No se distribuyen en el repositorio público ni en respaldos generales.

## Red y Tor

- En red compartida, los servicios locales escuchan solo en `127.0.0.1`.
  Un puerto abierto hacia la red local debe ser una decisión, no un descuido.
- Tor Browser se usa sin modificar configuración ni extensiones, sin cuentas
  personales y sin descargas de sitios desconocidos; VPN solo cuando la red
  bloquea Tor o hay que ocultar su uso, siempre VPN primero y Tor después.
- Para herramientas delicadas, fuentes oficiales únicamente: nada de
  tutoriales de terceros ni canales experimentales.

## Actualización 2026-12-18 — roles, pantalla y datos

- **Roles en la beta:** administrador y usuario en base local, con hash
  fuerte y ningún secreto en el repositorio. Prompts de las IAs, modo
  experto y Laboratorio quedan tras máximos permisos; las temperaturas
  se ven en solo lectura y solo administración las modifica. No se
  oculta información: se protege la modificación.
- **Pantalla informativa, no reveladora:** la IP pública se enmascara
  por defecto y solo administración la muestra bajo demanda. Las
  capturas para el README se revisan una a una antes de subir.
- **Datos del operador:** ninguna función de la beta envía datos
  personales a terceros. La revisión de exposición en la deep con
  herramientas externas quedó fuera de la beta por contradecir la
  visión de privacidad del proyecto.
- **Respaldo de configuración:** por lista blanca de claves; jamás
  `.env`, llaves ni hashes.
