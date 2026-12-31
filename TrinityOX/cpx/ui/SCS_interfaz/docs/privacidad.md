# Política de privacidad — SCS_App

**BigShadow Labs · Core System (SCS_App)**
Versión del documento: borrador 0.1 · Fecha: 2026-12-20
Estado: **borrador profesional, revisión legal pendiente.** Este texto
describe el comportamiento técnico del aplicativo; no sustituye asesoría
legal ni crea obligaciones distintas de las que imponga la ley aplicable.

---

## 1. Principio general

SCS_App es un aplicativo de escritorio que se ejecuta en el equipo de la
persona usuaria. Su diseño es **local primero**: la información de uso,
configuración y registro permanece en ese equipo salvo en los casos
expresos de esta política. BigShadow Labs no opera un servidor que
reciba datos de las instalaciones de SCS_App ni vende o comparte datos
personales de quienes lo usan.

## 2. Datos que permanecen en el equipo

En la instalación local pueden existir, entre otros:

- **Cuenta y sesión local**: nombre de usuario de SCS y datos de
  autenticación almacenados localmente en forma protegida (hash), nunca
  en texto claro dentro del repositorio público.
- **Configuración**: preferencias de la pantalla KERNEL (sonido, idioma
  y formato regional, arranque y sesión, canal de actualizaciones) y
  configuración de las IA (temperaturas y módulos de prompt).
- **Secretos de integración**: claves de API que la persona configure
  (por ejemplo, para el proveedor de IA en la nube) se guardan solo en
  el archivo local `.env` de su instalación. No se incluyen en el
  repositorio, no se muestran en pantalla y no se envían a BigShadow
  Labs.
- **Registros (logs)**: eventos del aplicativo con niveles
  debug/info/warn/error, guardados localmente para diagnóstico. Pueden
  contener marcas de tiempo, nombres de módulo y mensajes de error.
- **Caché y temporales propios**: archivos temporales del aplicativo,
  limpiables desde KERNEL > General.

La persona usuaria puede borrar su instalación, sus logs y su caché en
cualquier momento; al hacerlo, esos datos dejan de existir en su equipo.

## 3. Datos que pueden salir del equipo

Solo salen datos cuando la persona usa una función que por naturaleza
requiere red, y solo hacia el destino de esa función:

- **IA en la nube (PrimeNodeX y XentinelX).** Cuando se conversa con
  estas IA, el texto del mensaje se envía al proveedor de IA en la nube
  configurado (actualmente Groq, modelo `openai/gpt-oss-120b`) para
  generar la respuesta. Antes del envío, SCS_App aplica una redacción
  automática de datos sensibles detectados en el texto. Aun así, se
  recomienda no compartir contraseñas, claves, datos bancarios ni
  información personal de terceros en el chat. El tratamiento que el
  proveedor haga de esos mensajes se rige por sus propios términos y
  política de privacidad.
- **IA local (CypherX y modelo local).** Las respuestas locales se
  generan en el propio equipo (por ejemplo, con Ollama en
  `127.0.0.1`); ese contenido no sale del equipo por esa vía.
- **Comprobación de actualizaciones.** Al pulsar «Comprobar cambios»,
  el aplicativo consulta la fuente de versiones configurada (repositorio
  público). No se descarga ni instala nada sin decisión expresa.
- **Enlaces externos.** Los botones que abren la web oficial
  (https://bigshadowlabs.pages.dev/) u otros enlaces llevan al
  navegador del sistema; desde ahí aplican las políticas de esos sitios.

## 4. Telemetría

SCS_App **no envía telemetría externa**: no hay analítica de uso, ni
reportes automáticos de fallos, ni identificadores de instalación que
se transmitan a BigShadow Labs o a terceros. La «telemetría de salud»
de KERNEL > Sistema es información interna de módulos que se muestra
localmente y no se transmite.

## 5. Red y datos de conexión

Las funciones de monitoreo muestran datos de la propia conexión (por
ejemplo, interfaz activa, estado de VPN/Tor, puertos en escucha) para
información de la persona usuaria. Por defecto, la interfaz enmascara
direcciones IP, gateway y DNS, y no muestra dirección MAC ni hostname a
roles sin máximos permisos. Esos datos no se envían a BigShadow Labs.

## 6. Menores de edad

SCS_App es una herramienta técnica de seguridad defensiva. No está
dirigida a menores de edad ni recopila datos de menores de forma
consciente.

## 7. Derechos de la persona usuaria

Como los datos residen en su equipo, la persona usuaria conserva el
control directo: puede consultarlos, corregir su configuración, exportar
o borrar logs y caché, y desinstalar el aplicativo. Para dudas sobre
esta política, el canal oficial es la web pública de BigShadow Labs:
https://bigshadowlabs.pages.dev/

## 8. Cambios a esta política

Esta política puede actualizarse con nuevas versiones del aplicativo.
La versión vigente es la incluida en la documentación (`docs/`) de la
versión instalada, con su fecha y número de versión del documento.

---

*Documento borrador 0.1 — revisión legal pendiente antes de su adopción
formal.*
