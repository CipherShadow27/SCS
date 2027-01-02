# CerberOX en SCS — Beta 2.5

## Función

CerberOX es el subsistema visual y de arbitraje de Cerberus dentro de
TrinityOX. Valida en segundo plano que el ecosistema SCS se ejecute de
forma correcta y comunica por canal visual: tarjetas de alerta y cambio
de apariencia/estado del núcleo. No tiene comunicación directa con el
usuario, para reducir el ataque por canal humano (inyecciones e
ingeniería social).

Ninguna IA está por encima de CypherWolf, el operador humano.

## Integración actual (Beta 2.5)

- Login, carga, transición, acceso y generador de claves viven en
  `TrinityOX/cerberox/`, con imports `TrinityOX.cerberox...`.
- Panel con terminal y ojo en Génesis, en lugar de la gráfica y los
  mensajes anteriores: CerberOX notifica desde ahí.
- Interfaz nueva de 4 secciones en uso; cada IA en su carpeta
  `TrinityOX/pnx/`, `TrinityOX/xnx/`, `TrinityOX/cpx/`; vista común en
  `TrinityOX/shared/ui/agent_workspace.py`; KERNEL común en
  `TrinityOX/shared/kernel/ui/`.
- La interfaz nueva todavía no conserva todas las funciones de la
  anterior. Beta 2.5 es punto de regreso registrado, no versión sin
  fallos.

## Diagrama de flujo — arranque y Génesis

```mermaid
flowchart TD
    A[main.py] --> B[Login CerberOX<br/>TrinityOX/cerberox]
    B -->|credenciales válidas| C[Carga / transición CerberOX]
    C --> D[Génesis Citadel]
    D --> E[Panel CerberOX<br/>terminal + ojo]
    D --> F[Tarjetas PNX / XNX / CPX]
    D --> G[Dock: PNX · XNX · CPX · KERNEL · Salir]
    F -->|clic| H[Tarjeta marcada<br/>permanece en Génesis]
    H --> I[CerberOX: cargando]
    I -->|éxito| J[Reposo PNX → regresa a guardia]
    I -->|fallo| K[Permanece en PNX<br/>Asistencia PNX]
```

## Diagrama de flujo — tarjeta de Génesis

```mermaid
flowchart TD
    A[Clic en tarjeta IA] --> B{Permiso modules.run}
    B -->|no| C[No ejecuta]
    B -->|sí| D[Script completo de la IA]
    D --> E[Criterio de resultado]
    E -->|éxito| F[CerberOX reposo PNX<br/>después guardia]
    E -->|fallo| G[Asistencia PNX<br/>solo Génesis y KERNEL]
```

Scripts de tarjeta: PNX `scs_pnx_analyze_system.sh`,
XNX `scs_xnx_check_intrusions.sh`, CPX `scs_cpx_guard.sh`.

Nota de contrato: en PNX el código 10 es hallazgo para Plan Guiado y
20–25 no son error de ejecución; el criterio de fallo de tarjeta debe
alinearse con ese contrato.

## Comportamiento visual

- Paleta predominante rojo + azul/cian; solo el centro/anillos cambian
  según guardia y canal, para no perder identidad.
- Neutro por guardia: dos anillos centrales en color de la IA en
  guardia, sinapsis roja, estructura azul tenue.
- VPN: amarillo + azul. Tor: rojo claro + azul. Tor+VPN:
  amarillo + rojo + azul. El azul neón es el estado por defecto.
- Estados: reposo, escaneo, alerta, cuarentena, carga, glitch,
  desconexión, canales Tor/VPN.
- El núcleo se dibuja por coordenadas en código
  (`Cerberus_core.py`, clase `CerberOXCore`, prueba `CerberOXFrame`);
  no necesita imagen ni SVG guardado. Texturas/3D real quedan para
  después si se decide.

## Arbitraje (contrato, en implementación)

CerberOX escucha a PNX, XNX y CPX y da el veredicto final sin que
ninguna IA sobrepase los contratos. Tiempos:

1. **Contener no es condenar:** CPX/XNX contienen primero y su tarjeta
   va primero en datos sensibles; condenar o degradar exige evidencia
   completa.
2. **Investigar por campo:** PNX aporta hardware/SMART/manuales sin
   invadir y preguntando primero; XNX aporta contexto social; CPX
   aporta defensa local.
3. **Veredicto con evidencia:** tarjeta compartida con datos redactados
   entre las tres; lo crudo se queda local en la carpeta de su IA
   dueña y nunca sale a la nube. CerberOX confirma a CypherWolf que
   nada quedó fuera de vista.

La degradación a GHOST por inyección/fuerza bruta/ingeniería social
sigue apagada hasta decisión expresa, porque tensiona con «solo la
acción» + Revisar/Apelar de Fase 2.

## Futura implementación — CerberOX fuera de conexión

Si CerberOX se desconecta o falla, SCS entra en **modo autónomo**:

```mermaid
flowchart TD
    A[CerberOX conectado] --> B{¿Desconexión o falla?}
    B -->|no| C[Arbitraje y veredictos normales]
    B -->|sí| D[SCS en modo autónomo]
    D --> E[Sigue protegiendo:<br/>sensores, tarjetas, registro]
    D --> F[Sin veredictos finales:<br/>no decide cerrar o no puertos]
    F --> G[Decisiones finales IA bloqueadas]
    G --> H[CerberOX desplegado y reintegrado]
    H --> C
```

- El resto del sistema sigue operando y protegiendo: sensores,
  alertas por tarjeta y registro continúan.
- No se toman veredictos de cerrar o no puertos ni decisiones finales
  de las IA hasta tener el sistema completo con CerberOX reintegrado.
- Un ataque o contaminación de CerberOX se queda contenido en su
  carpeta dentro de TrinityOX; no sale a la raíz ni arrastra al demás
  sistema.

## Regla de código en la transición

Código modular siempre que el script lo permita, para evitar scripts
con muchas líneas. Cuando dividirlo no se permita sin romperlo, se
insertan comentarios entre secciones para futuras actualizaciones de
optimización del código de SCS.

## Pendientes Beta 2.5

- Conectar terminal, Plan Guiado y botones de PNX/XNX/CPX con scripts;
  PNX completo primero, funcionando junto con CerberOX.
- Funciones KERNEL en Centro de Control, usuarios y permisos.
- Modo en línea (alertas CerberOX) y modo local (tarjetas/registro).
- Arbitraje/delegación con apelación y decisión humana.
- Resolver `core.kernel_config` y `catalogo`; corregir ruta vieja
  `/bsl-sctx/...` de `cpx_ghost.sh`; terminar de ordenar la raíz.
- Revisión estética hasta que todo se vea visualmente correcto.

Se pasa a la siguiente beta cuando PNX funcione con todos sus scripts
junto con CerberOX y se cumplan estética y modularidad de arriba.

<!-- docs-beta25-2027-01-01 -->
## Validación registrada 2027-01-01
- [x] A1 login → carga → Génesis, CerberOX montado, sin ventana extra
- [x] Canales VPN amarillo+azul, Tor rojo claro+azul, Tor+VPN
      amarillo/rojo/azul; ojo, dock y terminal coinciden
- [x] Simulador: permitir PNX, inyección frenada, contener CPX,
      escalera N3 congelada, estrés 10x; RAM e hilos estables
- [x] PNX y XNX conectados y definidos en la interfaz nueva
- [ ] CPX conectado a la par
- [ ] Contrato completo con tres bases: veredicto, contención
      primero sin condenar, tarjeta compartida redactada,
      confirmación de nada fuera de vista y modo autónomo
