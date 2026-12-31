# Interfaz de las IA

Actualizado: 2026-12-21.

Las pantallas de PrimeNodeX **[PNX]**, XentinelX **[XNX]** y CypherX
**[CPX]** comparten el mismo esqueleto de cuatro zonas. La estructura no se
mueve; lo que cambia es la personalidad de cada IA.

## Cuatro zonas

1. **Terminal** — salida de la revisión con pulso de CPU/RAM en vivo.
2. **Plan Guiado PrimeNodeX** — carpeta/cuaderno verde en las tres
   pantallas. PrimeNodeX da el plan aunque el hallazgo venga de XentinelX o
   CypherX.
3. **Deck** — chat fijo en su zona, con placa táctica, telemetría y voz de
   la IA activa.
4. **Panel de control** — acciones estilo dock, con pestañas
   Acciones / Revisiones / Root en el color de la IA.

## Plan guiado

- El texto de cada paso se ve completo; el desplazamiento llega hasta el
  último paso entero.
- Botones por paso: **Automatizar** (solo con acción segura registrada),
  **Explicar en chat** y **Confirmar hecho**, que marca el paso y avanza al
  siguiente sin repetirlo.
- Con los pasos completos, PrimeNodeX cierra indicando que todo está en
  orden.
- Con pendientes, PrimeNodeX avisa con precaución: no da el hallazgo por
  hecho ni fuerza a seguir, porque algunos análisis pueden dar falsos
  positivos. El plan se retoma solo si el operador decide
  (**Retomar cuando yo decida**).
- Sin mensajes de desarrollo en pantalla: solo instrucciones claras.

## Panel de control

Orden fijo, aunque un nombre se ajuste al validar su script:

| Orden | PrimeNodeX | XentinelX | CypherX |
|---|---|---|---|
| 1 | Inicializar BIO-CHASSIS | Inicializar NEURAL-NET | Inicializar ECM |
| 2 | Salud de la manada | Intrusiones | Análisis |
| 3 | SMART completo | Auditoría | Malware |

Historial y Limpiar terminal quedan juntos en una línea al pie, siempre
visibles; el desplazamiento mueve solo la lista de scripts. Limpiar
terminal pide confirmación y no toca el registro ni el plan. La pestaña
Root permanece separada y protegida por rol.

## Chat adaptativo

Adaptado de un prototipo propio en Python con animaciones y cambio según la
hora del día.

- La identidad la manda la pantalla activa: PrimeNodeX verde
  `[ EJECUTAR ]`, XentinelX morada `[ TRANSMITE ]`, CypherX roja
  `[ INYECTAR ]`, con placeholder y estado propios.
- El turno del día solo aporta ambiente: etiqueta, saludo y frases de
  carga. No recolorea la identidad ni el historial.
- Burbujas con esquinas cortadas, completas e inmediatas; autoscroll al
  enviar y al responder.
- Mientras la IA responde, la cabecera del Deck anima las barras de carga
  `[ ▰▰▱▱ ]` con la frase de la IA activa; al llegar la respuesta vuelve
  a su estado en línea. Así se sabe que la pantalla no está pasmada.
- En Génesis el chat no vive fijo: abre desde **Preguntar** en la
  notificación de la IA en guardia, en la misma ventana y con el expediente
  de esa IA, para que lo hablado continúe en su pantalla. El panel trae
  botón **✕ Cerrar** visible.

### Atajos de chat

Sin botones extra, para cuidar la estética:

| Atajo | Acción |
|---|---|
| `/clear` o `/limpiar` | Limpia solo la vista; el expediente queda intacto |
| `/historial` | Restaura la conversación desde el expediente |
| `/ayuda` | Lista atajos y comandos delegantes |
| `/cerrar` | Cierra el chat en Génesis; en pantallas IA el Deck permanece |

Ni los atajos ni sus avisos se guardan en el expediente. Los comandos
delegantes de cada IA siguen funcionando como siempre.

## Siguiente paso

Validar e integrar los scripts uno por uno, cada uno en la zona de su IA y
con su entrada declarada, sobre esta estructura ya cerrada.
