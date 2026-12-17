# Roadmap hacia la beta

Orden de trabajo acordado. Se avanza de arriba abajo y cada cierre se valida
en Debian real antes de pasar al siguiente punto.

## En curso

1. **Documentación viva.** Esta estructura queda como estándar: cada avance
   actualiza changelog, devlog y roadmap en el mismo commit.
2. **Personalidad y sonidos.** Validar en uso diario los tonos por IA y el
   ajuste de encendido/apagado desde Extras.
3. **Sensor .onion → CypherX.** Conectar las detecciones del sensor con la
   tarjeta de aviso y la regla de riesgo alto ya definida (proceso
   sospechoso, contención solo con persistencia, evidencia intacta).

## Siguiente

4. **Base de datos y roles.** Login real con roles: administrador con acceso
   a laboratorio, usuarios con vista informativa. Registro de intentos no
   autorizados para XentinelX.
5. **Laboratorio.** Sección separada de estudio defensivo, solo
   administrador, con advertencias y modo experto.
6. **Extras completo.** Ajustes de IA y sistema que se guardan y se aplican,
   y visor de registros del asistente dentro de la ventana.
7. **Terminal de módulos.** Cancelar proceso, progreso y estado por script,
   copiar/guardar salida, al nivel de Herramientas.

## Cierre de beta

8. **Empaquetado.** Instalación limpia en Debian desde el repositorio,
   probada de principio a fin siguiendo solo el README.
9. **Revisión de seguridad.** Secretos fuera del repo, puertos locales,
   permisos y lista blanca del sensor, todo verificado antes de publicar.

## Fuera de la beta

- Voz hablada local para las IAs (solo si el equipo la mueve sin saturarse).
- Modelo local completo para PrimeNodeX y XentinelX, como meta a largo
  plazo frente a la nube.
- Tema visual del escritorio: en pausa hasta cerrar la beta de SCS.
