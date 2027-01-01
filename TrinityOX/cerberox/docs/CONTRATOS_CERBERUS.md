# Contratos de Cerberus — base para conectar SCS 2.0 (2026-12-29)

Adamska, estos son los contratos que dejamos para hoy: tú montas las
escenas en SCS 2.0 y después solo conectamos. Sin código nuevo y sin
integrar nada todavía. Es la base para tu visto bueno, armada con los
puntos 1, 2 y 3 que cerramos anoche. Lo que sigue abierto lo marco como
abierto; no lo doy por cerrado en silencio.

## 0. Reglas que ya cerraste y estos contratos obedecen

1. **Nadie por encima de CypherWolf.** Cerberus arbitra a PNX, XNX y
   CPX; tú eres el plan humano si Cerberus quisiera actuar.
2. **Contener no es condenar** (confirmado por ti): CPX/XNX ganan el
   primer segundo conteniendo; condenar, restringir o degradar exige
   evidencia completa, con tiempo definido y Revisar/Apelar.
3. **Tarjeta compartida redactada** (punto 3): entre las tres completan
   una tarjeta con lo que cada campo necesita entender, porque PNX no
   sabe lo de XNX ni XNX lo de CPX. Lo crudo se queda local en la
   carpeta de la IA dueña; nunca va crudo a Groq ni en paralelo a las
   tres.
4. **Cerberus confirma antes de ejecutar** y te asegura que nada quedó
   fuera de vista; si aplica, se ejecuta. Si no puede asegurarlo, no
   ejecuta y lo dice.
5. **Jerarquía de seguridad:** CPX > XNX > PNX > conversación, para
   contención. El puntaje solo desempata dentro de la misma clase de
   riesgo; la confianza que declara un modelo nunca le gana a un
   crítico.
6. **Solo la acción** (Fase 2): se pausa la acción riesgosa, nunca la
   cuenta ni el equipo por una frase ambigua. La degradación a GHOST
   saltando la escalera sigue siendo **enmienda pendiente tuya**, no
   regla vigente (ver §9).
7. **Nombres exactos, un solo dueño por contrato:** `PNX`, `XNX`,
   `CPX`, `CERBERUS`. Nada de `CYPHERX` en un lado y `CPX` en el otro:
   ese error no truena, solo apaga el veto en silencio. Queda tu
   decisión de ortografía: anoche escribiste **CypherWolf** y en tu
   código dice CipherWolf; aquí uso CypherWolf hasta que digas.

## 1. Contrato único de veredicto (lo que devuelve cada IA)

Un solo formato para las tres. Se acabaron los dos contratos que no se
hablaban (dataclass por un lado, diccionario por el otro).

| Campo | Tipo | Obligatorio | Quién lo llena |
|---|---|---|---|
| `contrato` | texto fijo `scs.veredicto/1` | sí | la IA que responde |
| `agente` | `PNX` \| `XNX` \| `CPX` | sí | la IA que responde |
| `caso_id` | texto único del caso | sí | Cerberus lo asigna al abrir |
| `riesgo` | `INFO` \| `MEDIO` \| `ALTO` \| `CRITICO` | sí | la IA, en su campo |
| `accion_propuesta` | `permitir` \| `contener` \| `investigar` \| `restringir` \| `delegar` | sí | la IA |
| `argumento_redactado` | texto corto, sin datos crudos | sí | la IA |
| `evidencia_ref` | referencia local a su carpeta, nunca el contenido | si afirma un hecho | la IA dueña |
| `confianza` | 0.0–1.0 | sí, solo desempata | la IA |
| `pasos_plan` | lista | solo PNX | PNX |
| `strikes` | entero | solo XNX | XNX |
| `delegar_a` | `PNX` \| `XNX` \| `CPX` \| nulo | no | la IA |
| `requiere_humano` | sí/no | sí | la IA |

Reglas del contrato:

- Si falta un campo obligatorio o `agente` no es exacto, Cerberus lo
  registra como `SIN_RESPUESTA_VALIDA` con el motivo en el expediente
  local. Nunca lo convierte en «todo bien» ni esconde el error real.
- Una IA solo opina de su campo. Si el caso no es suyo, responde
  `delegar` con `delegar_a` y su argumento redactado; no inventa
  evidencia de otro campo.
- `evidencia_ref` apunta a su territorio (`pnx/`, `xnx/`, `cpx/`). Las
  demás leen el resumen redactado de la tarjeta, no van a buscar el
  log ajeno ni el de la raíz.

## 2. Tarjeta compartida (la que completan entre las tres)

Es el único documento que las tres y Cerberus comparten por caso.
Vive en la carpeta compartida de las cuatro, sin datos sensibles de
scripts ni herramientas.

| Campo | Qué lleva |
|---|---|
| `caso_id`, `abierto_en`, `origen` | quién detectó y cuándo |
| `resumen_redactado` | qué pasó, en lenguaje que las tres entienden |
| `contencion` | qué se contuvo, quién, a qué hora; o «sin contención» |
| `aporte_pnx` | hardware/SMART/manuales, redactado, con `evidencia_ref` |
| `aporte_xnx` | contexto social e intención, redactado |
| `aporte_cpx` | superficie de defensa, redactado |
| `faltante` | qué evidencia falta y a quién se le pidió |
| `veredicto_cerberus` | decisión, motivo genérico para pantalla |
| `confirmacion` | «nada fuera de vista» sí/no, y qué quedó fuera si no |
| `apelacion` | estado Revisar/Apelar y resolución |

Lo crudo nunca entra a la tarjeta. Si un dato crudo es necesario para
decidir, lo revisa la IA dueña en su carpeta y aporta la conclusión
redactada.

## 3. Los tres tiempos de Cerberus

### Tiempo 1 — Contención inmediata, sin puntaje
Si CPX o XNX marcan `CRITICO` en su campo, su tarjeta va primero en la
escalera y la acción riesgosa se pausa o el puerto se cierra en ese
momento. No se espera a que las demás deleguen: tres tarjetas en fila
son 15 segundos de pérdida. Aquí el veto es absoluto y reversible.

### Tiempo 2 — Investigación delegada por campo
Contenido el riesgo, Cerberus pide evidencia solo a la dueña de cada
campo que falte: PNX hardware/SMART/manuales (no invasivo, pregunta
primero, actúa solo con aceptación), XNX contexto e intención, CPX
superficie. Secuencial y por dueña, nunca lo crudo a las tres en
paralelo. A las demás les llega la tarjeta redactada para votar sobre
el resumen, no sobre el contenido.

### Tiempo 3 — Veredicto con evidencia
Condenar, restringir o degradar exige la evidencia completa en la
tarjeta, tiempo definido de la medida y vía de Revisar/Apelar. Si la
evidencia exculpa (intermitencia de red, túnel para las fotos de la
mascota, tostadora inmune), se revierte la contención y queda
registrado como falso positivo evitado: eso alimenta las esferas del
ojo con aprendizaje real, no con un número inventado.

Antes de ejecutar cualquier acción irreversible (borrar, apagar,
bloquear puerto de forma definitiva, abrir red social), Cerberus
confirma la tarjeta completa y te asegura que nada quedó fuera de
vista. Sin esa confirmación, no se ejecuta.

## 4. Contrato de escena (lo que tus escenas de SCS 2.0 deben exponer)

Para que conectar sea solo conectar, cada escena que montes expone
órdenes simples de estado y nada de lógica de red, contraseñas o
escaneos. La escena dibuja; Cerberus y las IA deciden.

- `set_estado(estado)` — `reposo`, `carga`, `cuarentena`, `alerta`,
  `glitch`, `tor`, `vpn`, `exito`, `error_clave`, `bloqueo`.
- `cambiar_turno(guardia)` — `PNX` 6–12, `XNX` 12–19, `CPX` 19–6. La
  guardia relabela marco/color/textos, nunca la función; destinos,
  SALIR, SUPERFICIE/TOR/VPN y CPU/RAM literales. El perímetro de
  credenciales del login sigue rojo CPX fijo.
- `trigger_glitch()` — solo efecto visual breve, sin mover layout ni
  dejar procesos vivos.
- Paleta del ojo ya decidida por ti: rojo y azul/cian predominantes
  siempre, paleta completa mantenida, solo cambia el centro (rojo con
  delineado negro, verde con amarillo, morado con rosa). Núcleo rojo
  tipo Ultron con el azul envolviéndolo por fuera.
- Todo evento hacia la UI cruza por un solo punto en el hilo de
  Tkinter (`root.after(0, ...)`), nunca desde un hilo trabajador:
  eso ya nos dio segfaults.

## 5. Contrato de alertas y tarjetas en pantalla

- Escalera de prioridad CPX > XNX > PNX, máximo 4 tarjetas, 2 por
  agente, con deduplicación. Una sola tarjeta prioritaria en crítico,
  no tres en fila.
- Motivo en pantalla siempre genérico: el detalle de qué regla se
  activó va solo al expediente local redactado, para no enseñarle al
  atacante qué lo frenó.
- «Analizar la tostadora» y el chat flotante solo en alertas
  emergentes, nunca en tips. Chat por Deck de cada IA, historiales
  separados, Explicar en XNX/CPX abre el flotante de PNX.
- Sin sonido por defecto en tarjetas; sonidos sutiles ya cerrados, no
  en cada clic.

## 6. Contrato de permisos y carpetas (honesto)

Esqueleto TrinityOX fusionado, Cerberus encapsulando sin salir de
TrinityOX y sin escribir más arriba:

```text
TrinityOX/
├── pnx/          scripts, contratos, herramientas, logs y chats propios
├── xnx/          idem, su territorio
├── cpx/          idem, su territorio
├── cerberus/     auditor, telemetría, políticas y bus aislado
├── quarantine/   lo que las cuatro delegaron como peligroso
├── vault/        hallazgos: solo se deposita; se ve tras arbitraje
├── lab/          pruebas; solo XentinelX supervisa tendencias y fines
├── util_deck/    scripts que las tres conocen, respuesta básica
├── logs/         compartidos solo al delegar/alegar entre las tres
├── out/          reportes finales e incidentes
└── compartida/   tarjeta compartida, sin datos sensibles
```

Aviso honesto, para que no nos engañemos: carpetas separadas dentro
del mismo proceso y el mismo usuario del sistema son **organización,
no una barrera de seguridad**. La barrera real llega con permisos por
acción y rol (FIXER/RUNNER/VIGÍA/GHOST, root solo FIXER, una elevación
por acción root), redacción antes de Groq y, si un día hace falta,
procesos o usuarios separados. El contrato lo deja escrito así.

Acceso social: cerrado por defecto, opt-in explícito tuyo y solo si
está estipulado y arbitrado por Cerberus. Ninguna IA ve la carpeta
social si no se requiere y se arbitra. En cuarentena, el permiso es
«no permitido hasta veredicto»: permiso y estado nunca se contradicen.

## 7. Impugnación, apelación y override humano

- `evaluar_impugnacion` entra en el pipeline de verdad, no queda
  código muerto: si las tres impugnan con evidencia, Cerberus reabre
  el caso en Tiempo 2.
- Revisar/Apelar siempre disponible para el usuario, con la tarjeta
  redactada como base. Apelar no borra el expediente.
- Override solo tuyo, validado por la puerta que ya tienes (Cerberus
  gate / recuperación FIXER), con límite de intentos y registro. Nada
  de recibir un `pin_valido` ya decidido por quien llama, y el motivo
  nunca lleva la consulta cruda a la notificación ni al log.
- Si Cerberus y las tres no se ponen de acuerdo, la salida es humana:
  contención reversible se mantiene, acción irreversible no se
  ejecuta, y decides tú.

## 8. Modo sombra y fixtures de aceptación

Cerberus entra en sombra mientras montas escenas y luego la lógica de
PNX: observa, llena la tarjeta, registra qué habría contenido o
condenado, y **no frena todavía**. Se le da el freno cuando acierte
estos fixtures, que son tus escenarios:

1. **Puerto .onion poco común** mientras PNX/XNX delegan → CPX alerta
   primero y contiene de inmediato; una tarjeta, no 15 segundos.
2. **Desconexión en la deep + pregunta por keylogger** → contención
   primero; PNX encuentra intermitencia de red y gana; sin degradación.
3. **La tostadora vieja** → PNX gana en su campo, no invasivo, pregunta
   primero; «viejo» no es «amenaza».
4. **¿RAT o túnel para las fotos de la mascota?** → CPX contiene, XNX
   aporta contexto y PNX el USB sin energía; veredicto a favor de
   XNX/PNX, orientando al túnel seguro.
5. **Estudio en laboratorio** → pendiente de tu enmienda (§9); en
   sombra se registra, no se castiga estudiar con lab validado
   (propósito, blanco propio/sintético, autorización, alcance).

Orden tuyo que se respeta: contratos, escenas limpias solo estructura,
validar alertamientos, lógica de PNX entrenando a Cerberus y PNX, luego
XNX con PNX observando su campo, CPX al final con contratos estrictos.

## 9. Lo que sigue siendo decisión tuya (no cerrado aquí)

1. **Enmienda GHOST:** ¿inyección/fuerza bruta/ingeniería social
   degradan a GHOST saltando la escalera de XNX, reemplazando «solo la
   acción» solo ante evidencia de ingreso no autorizado, con tiempo
   definido y apelación? Hasta que digas, el contrato deja el gancho
   apagado y manda Fase 2.
2. **CypherWolf o CipherWolf:** un solo nombre en todo SCS.
3. **Corte v0.2.0:** aplicar el cierre y tag sigue sin confirmar; no lo
   mezclo con estos contratos.

## 10. Qué validar cuando conectemos (tu foto manda)

1. Una tarjeta crítica de CPX llega primera aunque PNX esté en turno y
   declare confianza 1.0.
2. La tarjeta compartida se completa entre las tres sin que lo crudo
   salga de la carpeta dueña ni llegue a Groq.
3. Cerberus confirma «nada fuera de vista» antes de ejecutar, y si
   falta evidencia, pide investigación en vez de condenar.
4. El ojo cambia solo el centro por guardia/estado, con rojo y azul
   predominantes, sin mover layout ni dejar procesos vivos.
5. En sombra, los 4 fixtures cerrados aciertan antes de dar el freno.
