# Diagramas de flujo — SCS_App

**BigShadow Labs · TrinityOX**
Documentación de software: cómo fluye el sistema, quién decide qué y dónde
se valida cada paso. Diagramas en Mermaid: se renderizan en GitHub, se
versionan como texto y se revisan en el mismo commit que el código, sin
binarios que queden obsoletos en silencio.

## Cómo leer este documento

Cada diagrama lleva su estado, y el estado manda:

- **[VALIDADO]** — funciona hoy en la máquina del operador y fue probado
  en pantalla. Si el código cambia, este diagrama se actualiza el mismo día.
- **[DECIDIDO]** — aprobado en el roadmap beta del 2026-12-18, aún no
  implementado ni validado. Está diagramado para construir contra él,
  nunca para presentarlo como hecho.

Reglas que todos los flujos respetan: una sola ventana; ligero siempre
para equipos modestos; laboratorio solo para administración; ningún dato
personal sale a terceros sin autorización explícita; CypherX no borra a
ciegas; secretos solo en `.env` local; información visible informativa,
no reveladora.

Este documento complementa, no sustituye, a `architecture.md` (cómo está
construida la app), `sensor_onion_red.md` (sensor y panel RED),
`asistente_personalidad.md` (asistente y personalidades) y
`seguridad_secretos.md` (secretos, privilegios y laboratorio). Si un
diagrama y el código validado no coinciden, manda el código y el diagrama
se corrige ese mismo día.

---

## 1. Flujo general: una sola ventana [VALIDADO]

**Por qué:** SCS_App no abre ventanas sueltas. Login, Cerberus, Génesis,
módulos, Extras y Salir son pantallas que se intercambian dentro de la
misma ventana, como la web pública. Eso mantiene el contexto, evita
ventanas perdidas y hace que la IA en guardia siempre esté presente.

**Qué valida:** que ningún módulo rompa la ventana única y que Salir
siempre cierre limpio desde cualquier pantalla.

```mermaid
flowchart TD
    A[Arranque SCS_App] --> B[Login]
    B -->|credenciales incorrectas| B
    B -->|acceso concedido| C[Cerberus: carga y saludo de la IA en guardia]
    C --> D[Génesis: lobby TrinityOX]
    D --> E[Módulo PrimeNodeX]
    D --> F[Módulo XentinelX]
    D --> G[Módulo CypherX]
    D --> H[Extras por pestañas]
    E --> D
    F --> D
    G --> D
    H --> D
    D --> I[Salir: cierre limpio]
    E --> I
    F --> I
    G --> I
    H --> I
```

Notas de estado: Extras por pestañas existe hoy en su forma actual; su
rediseño por rol es **[DECIDIDO]** en la Fase 3 del roadmap. El botón de
bandeja como referencia con tarjeta de fase beta también es **[DECIDIDO]**:
en beta, cerrar es cerrar normal.

---

## 2. Sincronización neuronal de la Trinity [VALIDADO en su base]

**Por qué:** TrinityOX no es una colección de bots. Es un organismo con
tres funciones: XentinelX ve y lee intenciones, PrimeNodeX calcula,
reconstruye y enseña, CypherX contiene y ejecuta solo lo autorizado,
reportando con evidencia. Un antivirus detecta y borra; la manada
detecta, explica, propone y solo actúa con regla y rastro.

**Qué valida:** que ninguna IA actúe sola fuera de su función y que toda
acción de defensa tenga regla previa, confirmación cuando aplica y
reporte posterior.

```mermaid
flowchart LR
    A[Evento o petición del operador] --> B[XentinelX: detecta y lee intención]
    B --> C[PrimeNodeX: calcula estrategia y la explica]
    C --> D{¿Riesgo y regla?}
    D -->|bajo| E[Solo aviso y registro]
    D -->|medio| F[CypherX propone y espera confirmación]
    D -->|alto| G[CypherX ejecuta lo autorizado por la regla]
    F -->|operador confirma| G
    F -->|operador rechaza| E
    G --> H[Reporte con evidencia en bitácora]
    E --> H
```

Notas de estado: la regla de riesgo bajo, medio y alto y la ejecución con
confirmación en ventana están validadas en el módulo CypherX. La bitácora
legible con evidencia es **[DECIDIDO]** en la Fase 4; hoy el registro
existe y la vista filtrable está por construir.

---

## 3. Sensor .onion conectado a la tarjeta [VALIDADO]

**Por qué:** XentinelX vigila señales `.onion` sin convertir el uso
legítimo de Tor en alarma. El chequeo periódico es ligero (procesos,
puertos, configuración y persistencia, sin barrer archivos del usuario)
para no saturar equipos modestos; el escaneo completo sigue siendo
manual. CypherX dictamina por nivel y firma la tarjeta.

**Qué valida:** silencio total con Tor y VPN en uso normal, en todas las
combinaciones, y tarjeta solo cuando el nivel lo exige. Validado el
2026-12-18, incluido buscador `.onion` con y sin VPN.

```mermaid
flowchart TD
    A[Chequeo ligero cada 5 minutos en hilo] --> B{¿Señal .onion fuera de lista blanca?}
    B -->|no| C[INFO: silencio, sin tarjeta]
    B -->|sí| D[CypherX dictamina nivel de riesgo]
    D -->|BAJO| E[Solo registro, sin tarjeta]
    D -->|MEDIO| F[Tarjeta CypherX: propone y espera]
    D -->|ALTO| G[Tarjeta CypherX de alerta con sonido si está activo]
    F --> H{¿Mismo evento en cooldown de 5 minutos?}
    G --> H
    H -->|sí| E
    H -->|no, o subió de nivel| I[Se muestra la tarjeta una vez]
    I --> J[Operador decide: Preguntar, revisar o cerrar]
    J --> K[Registro con nivel y evidencia]
```

Reglas del flujo: la lista blanca cubre el uso legítimo conocido (repo
onion oficial de Tor, Tor Browser local, Privoxy y puertos Tor solo en
127.0.0.1); un puerto Tor expuesto fuera de localhost es alerta real.
Con VPN activa, no ver Tor no prueba que no haya Tor, y el sensor no
finge lo contrario. **En esta fase solo avisa: ninguna acción automática**,
ni matar procesos ni contención, hasta validar credibilidad sin falsas
alarmas.

---

## 4. Chat Trinity: guardia, redacción y nube o local [VALIDADO; comandos DECIDIDO]

**Por qué:** el chat es la puerta de entrada a la manada, pero ningún
texto sensible sale de la máquina y ninguna petición indebida se responde
como bot genérico. La guardia local lee primero la intención, también la
del propio operador: un antivirus no ve intenciones, XentinelX sí.

**Qué valida:** que lo indebido se corte en personaje y se redirija a
defensa, que lo sensible se oculte antes de cualquier envío, y que
CypherX nunca dependa de la nube para decir la verdad de su estado.

```mermaid
flowchart TD
    A[Operador escribe en el chat de una IA] --> B{¿Comando de chat?}
    B -->|/ayuda| C[Lista de comandos de esa IA]
    B -->|/engaño mas mensaje| D[XentinelX analiza indicadores locales]
    B -->|texto normal| E{¿Intención indebida contra terceros?}
    E -->|sí| F[Respuesta local en personaje: corta y redirige a defensa]
    E -->|no| G[Redacción de sensibles: llaves, códigos, IP, rutas, hashes]
    D --> G
    G --> H{¿Qué IA responde?}
    H -->|PrimeNodeX o XentinelX| I[Modelo en nube con prompt de personalidad]
    H -->|CypherX| J[Respuesta local por reglas: NO VALIDADO si no leyó el sistema]
    I -->|sin llave, sin red o error| K[Plantilla local de respaldo]
    I --> L[Respuesta en texto plano, en personaje]
    J --> L
    K --> L
```

Notas de estado: guardia local de intención, redacción previa,
PrimeNodeX y XentinelX en nube, CypherX local y respaldo sin conexión
están **[VALIDADO]** el 2026-12-18. Los comandos `/engaño` y el botón
Ayuda por IA están **[DECIDIDO]** en la Fase 5: diagramados aquí como
diseño aprobado, aún no implementados. Ningún comando de chat ejecuta
acciones del sistema; las acciones con privilegios siguen por su vía con
confirmación en ventana.

---

## 5. Roles y Laboratorio [DECIDIDO — Fase 2 y 3 del roadmap]

**Por qué:** la beta deja de ser monousuario. Quien opera a diario no
necesita ver cómo está pensada la manada por dentro ni ejecutar
herramientas de laboratorio; quien administra sí. No se oculta
información por capricho: se protege la modificación y la ejecución.

**Qué valida, cuando se implemente:** que un rol normal use SCS completo
sin poder ejecutar laboratorio ni ver prompts, y que administración opere
como hoy sin fricción extra.

```mermaid
flowchart TD
    A[Login con usuario y rol] --> B{¿Rol?}
    B -->|administrador: máximos permisos| C[SCS completo]
    B -->|operador| D[SCS de uso diario]
    B -->|invitado| E[Vista informativa]
    C --> C1[Prompts visibles y editables]
    C --> C2[Temperaturas editables]
    C --> C3[Modo experto y Laboratorio ejecutable con terminal dedicada]
    C --> C4[IP pública visible bajo demanda]
    D --> D1[Cara pública de cada IA, sin prompts]
    D --> D2[Temperaturas en solo lectura]
    D --> D3[Laboratorio: vista informativa, sin ejecución]
    D --> D4[IP pública enmascarada]
    E --> E1[Solo información general y Acerca de]
    E --> D3
```

Notas de estado: todo este diagrama es **[DECIDIDO]**, aún no
implementado. La base local con roles y contraseñas con hash fuerte es la
Fase 2 y dependencia del rediseño de Extras de la Fase 3. Ningún hash ni
secreto va al repositorio, y la migración no debe romper el login actual.

---

## 6. Casos de uso principales por actor

**Por qué:** antes de escribir código, quién hace qué. Si un caso de uso
no tiene actor claro o mezcla permisos, se replantea en papel, no en la
máquina del operador.

| Actor | Caso de uso | IA que firma | Estado |
|---|---|---|---|
| Operador | Entrar y ver estado general en Génesis | IA en guardia | VALIDADO |
| Operador | Analizar la máquina y recibir plan | PrimeNodeX | VALIDADO |
| Operador | Vigilar recursos, red y señales .onion | XentinelX detecta, CypherX dictamina | VALIDADO |
| Operador | Pegar un mensaje sospechoso y entender el engaño | XentinelX | VALIDADO en chat; comando /engaño DECIDIDO |
| Operador | Preguntar a la manada desde la tarjeta | IA en guardia | VALIDADO |
| Operador | Salud de la manada y discos SMART al entrar | PrimeNodeX | DECIDIDO, Fase 1 |
| Operador | Auditar qué detectó e hizo CypherX | CypherX, bitácora | DECIDIDO, Fase 4 |
| Administrador | Acciones de defensa con privilegios y confirmación | CypherX | VALIDADO |
| Administrador | Ver y editar prompts y temperaturas | Trinity | DECIDIDO, Fase 2 y 3 |
| Administrador | Ejecutar Laboratorio en terminal dedicada | Modo experto | DECIDIDO, Fase 2 y 3 |
| Invitado | Conocer BigShadow Labs y la Trinity | Acerca de | DECIDIDO, Fase 3 |
| Sistema | Avisar sin robar foco y sin repetir en cooldown | IA en guardia | VALIDADO |

```mermaid
flowchart LR
    OP[Operador] --> UC1[Estado y plan]
    OP --> UC2[Anti-engaño]
    OP --> UC3[Preguntar a la manada]
    AD[Administrador] --> UC4[Defensa con confirmación]
    AD --> UC5[Prompts y Laboratorio]
    AD --> UC1
    IN[Invitado] --> UC6[Acerca de e información]
    UC1 --> PNX[PrimeNodeX]
    UC2 --> XNX[XentinelX]
    UC3 --> TR[Trinity]
    UC4 --> CPX[CypherX]
    UC5 --> TR
```

---

## 7. Secuencia de la tarjeta de guardia [VALIDADO]

**Por qué:** el asistente avisa sin invadir: tarjeta pequeña, sin robar
foco, con cooldown por tipo y sonido solo si el operador lo activó. Una
tarjeta que grita sin motivo pierde credibilidad, y la manada deja de ser
creída.

**Qué valida:** que un evento real avise una vez, que el mismo evento no
repita cada ciclo, y que Preguntar y Ejecutar lleven a donde prometen.

```mermaid
sequenceDiagram
    participant S as Sensor o chequeo
    participant G as IA en guardia
    participant T as Tarjeta
    participant O as Operador
    participant C as Chat Trinity
    S->>G: evento con nivel y evidencia
    G->>G: revisar cooldown de 5 minutos por tipo
    alt mismo evento en cooldown
        G->>G: solo registro, sin tarjeta
    else evento nuevo o subió de nivel
        G->>T: mostrar tarjeta sin robar foco
        T->>O: aviso con Preguntar y cerrar
        alt operador pulsa Preguntar
            O->>C: abre chat de esa IA con contexto
            C->>O: respuesta en personaje
        else operador pulsa Ejecutar
            O->>G: confirma la acción propuesta
            G->>O: ejecuta solo lo autorizado y reporta
        else sin respuesta
            T->>T: se retira sola y queda registro
        end
    end
```

Notas de estado: tarjeta, cooldown, Preguntar y Ejecutar están
**[VALIDADO]**. La línea de evidencia concreta en la tarjeta y su reflejo
en bitácora legible son **[DECIDIDO]** en la Fase 4.

---

## Mantenimiento de estos diagramas

- Todo cambio de flujo en código actualiza su diagrama en el mismo commit
  de cierre diario, junto a changelog y devlog.
- Lo **[DECIDIDO]** pasa a **[VALIDADO]** solo tras probarse en la máquina
  del operador, nunca por compilar.
- Si un diagrama crece hasta no leerse, se parte en dos: precisión también
  es que se entienda.

*BigShadow Labs — Protegiendo la manada con garras digitales. El futuro no
se predice, se compila.*

<!-- cierre-docs-2026-12-20 -->
## Actualización 2026-12-20 — KERNEL, registro y salida [VALIDADO]

```mermaid
flowchart TD
    A[Login correcto] --> B[Sesión registrada]
    B --> C[Génesis limpia: CPU, RAM, red]
    C --> D[KERNEL]
    D --> E[NÚCLEO: sesión y preferencias]
    D --> F[RED_NEURAL: roles, temperaturas, prompts modulares]
    D --> G[UTIL_DECK: utilidades y Laboratorio admin]
    D --> H[HARDWARE: telemetría y registro]
    D --> I[DOSSIER: documentos en visor interno]
    F -->|guardar módulo| J[Versión y manifiesto actualizados]
    H --> K[Registro: accesos, errores, scripts, seguridad, sistema]
    C --> L{Salir}
    L -->|cancelar| C
    L -->|confirmar| M[Limpiar solo procesos hijos propios]
    M --> N[Registrar logout y cierre]
    N --> O[Cerrar SCS]
```

Lo marcado en este diagrama está validado en máquina real el 2026-12-20. La
Fase 1 (salud de la manada y SMART) sigue [DECIDIDO] en el roadmap, aún no
validada.
