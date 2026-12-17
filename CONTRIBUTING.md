# Cómo colaborar en SCS_App

Gracias por tu interés en BigShadow Labs. Este proyecto se construye con
orden: cada avance se valida en Debian real antes de darse por cerrado, y la
documentación se actualiza el mismo día que el código.

## Antes de escribir código

1. **Lógica antes que código.** Describe primero qué debe pasar, en qué orden
   y qué pasa si falla. El código viene después de validar la lógica.
2. **Una sola ventana.** Todo ocurre dentro de la ventana principal: sin
   ventanas nuevas ni popups. La única excepción es el diálogo del sistema
   (Polkit) para acciones con privilegios.
3. **Modular.** Un módulo roto solo debe tocar ese módulo. Nada de reescribir
   pantallas completas para agregar una función: se integra sobre lo validado.
4. **Ligero.** El equipo de referencia es modesto. Sin dependencias pesadas,
   sin procesos en segundo plano innecesarios y sin saturar la pantalla.

## Convenciones

- Scripts con prefijo `scs_`: `scs_<nombre>_<ia>.sh`, en
  `TrinityOX/{pnx,xnx,cpx,ext}/`. Librerías compartidas en `core/lib/`.
- Los mensajes emergentes los emite **solo la interfaz Python**. Los scripts
  bash escriben únicamente en la terminal embebida: sin `notify-send`, sin
  diálogos GUI, sin `clear`, sin `read`.
- Todo script termina con `FIN: OK` o `FIN: ERROR` y código de salida
  `0` (ok), `1` (error), `2` (falta confirmación) o `3` (sin privilegios).
- Solo lectura por defecto. Toda acción que modifique el sistema o requiera
  root exige confirmación explícita del usuario (`--confirmar` + pkexec).
- Cada herramienta nueva necesita una descripción de una línea en español
  claro: qué hace, si pide sudo y si puede borrar algo. Si no se puede
  explicar en una línea, no es para el usuario promedio.

## Secretos

Nunca subas `.env`, claves de API, contraseñas, bases de datos locales ni
respaldos de editor. Antes de cada commit, revisa `git status --short` y
confirma que no aparece ninguno. Ver `docs/seguridad_secretos.md`.

## Flujo de trabajo

1. Abre un issue o propón la lógica del cambio antes de programarlo.
2. Trabaja en una rama corta y descriptiva.
3. Valida en Debian: la función hace lo que dice, sin errores en terminal, y
   no rompe Génesis ni los demás módulos.
4. Actualiza la documentación en el mismo commit: `docs/changelog.md`,
   `docs/devlog.md` y, si cambia el plan, `docs/roadmap.md`.
5. Describe en el pull request qué validaste y cómo, no solo qué cambiaste.

## Apoyar el proyecto

Las colaboraciones y donaciones se coordinan por los canales oficiales de
BigShadow Labs. Ningún apoyo compra acceso a funciones de laboratorio: esas
quedan reservadas al administrador por diseño.
