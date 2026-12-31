# Términos y condiciones de uso — SCS_App

**BigShadow Labs · Core System (SCS_App)**
Versión del documento: borrador 0.1 · Fecha: 2026-12-20
Estado: **borrador profesional, revisión legal pendiente.** Este texto
no sustituye asesoría legal. La licencia de código y contenidos del
repositorio se rige por el archivo de licencia incluido en el propio
repositorio; en caso de conflicto sobre derechos de uso del código,
prevalece esa licencia.

---

## 1. Qué es SCS_App

SCS_App es un aplicativo de escritorio de seguridad defensiva y
asistencia técnica, organizado en torno a TrinityOX (PrimeNodeX,
XentinelX y CypherX). Incluye monitoreo local, herramientas de sistema
y un laboratorio de estudio para personas con máximos permisos. Se
ofrece en fase alfa/beta según la versión instalada, con funciones que
pueden cambiar entre versiones.

## 2. Aceptación

Al instalar o usar SCS_App, la persona usuaria acepta estos términos y
la Política de privacidad (`docs/privacidad.md`). Si no está de acuerdo,
debe dejar de usar el aplicativo y puede desinstalarlo en cualquier
momento.

## 3. Uso responsable y autorizado

- SCS_App está pensado para **defensa, aprendizaje y administración de
  sistemas propios**.
- Las herramientas de laboratorio y cualquier función de análisis de
  red o seguridad solo pueden usarse sobre equipos, cuentas y redes
  **propios o con autorización expresa y verificable** de su titular.
- Queda prohibido usar SCS_App para acceder sin autorización a sistemas
  o cuentas de terceros, espiar, interceptar comunicaciones ajenas,
  dañar infraestructura, distribuir malware o cometer cualquier acto
  ilícito. Que una función exista en el aplicativo no la hace lícita
  contra terceros.
- Las IA pueden negarse a ayudar en solicitudes que impliquen daño,
  espionaje o acceso indebido, y redirigir hacia alternativas
  defensivas. Esa negativa es parte del diseño, no un fallo.
- La persona usuaria es responsable de la legalidad del uso que haga
  en su jurisdicción.

## 4. Cuentas, roles y secretos

- Cada instalación es administrada por su persona usuaria. En la beta actual,
  quien inicia sesión es administrador de su instalación; en versiones
  con roles, los máximos permisos deben reservarse a personas de
  confianza.
- Las claves de API y demás secretos se guardan solo en el `.env`
  local. Compartirlos, subirlos a un repositorio o pegarlos en chats
  es responsabilidad exclusiva de quien lo haga.
- Acciones que requieren privilegios del sistema (por ejemplo, vía
  `pkexec`) piden confirmación expresa; SCS_App no conoce ni almacena
  la contraseña del sistema operativo.

## 5. Servicios de terceros

Algunas funciones dependen de servicios de terceros configurados por la
persona usuaria (proveedor de IA en la nube, repositorio de versiones,
web oficial). Su disponibilidad y tratamiento de datos se rigen por los
términos de cada proveedor. BigShadow Labs no garantiza la continuidad
de servicios de terceros ni responde por sus cambios.

## 6. Actualizaciones

Las actualizaciones se comprueban de forma manual desde KERNEL >
General, por canal estable o beta. Nada se descarga ni instala sin
decisión expresa de la persona usuaria. Las versiones beta pueden
contener errores; se recomienda copia de seguridad o punto de retorno
del sistema antes de actualizar.

## 7. Sin garantías

SCS_App se ofrece «tal cual» y «según disponibilidad», especialmente en
fases alfa y beta. No se garantiza que sea ininterrumpido, libre de
errores o adecuado para un fin particular, ni que detecte o detenga
toda amenaza. Las respuestas de las IA pueden contener errores y no
sustituyen el criterio profesional en decisiones de seguridad, legales
o médicas. Los datos que el aplicativo no puede validar se declaran
como NO VALIDADO en pantalla.

## 8. Limitación de responsabilidad

En la medida permitida por la ley aplicable, BigShadow Labs y quienes
colaboran en el proyecto no responden por daños indirectos, pérdida de
datos o lucro cesante derivados del uso o imposibilidad de uso de
SCS_App, ni por el uso indebido que terceros hagan del aplicativo en
contra de estos términos.

## 9. Propiedad intelectual

El nombre BigShadow Labs, la identidad TrinityOX, textos, imágenes y
demás contenidos del proyecto pertenecen a sus titulares. El código y
los contenidos se usan conforme a la licencia incluida en el
repositorio. Nada en estos términos concede derechos adicionales sobre
marcas o identidad visual.

## 10. Contacto y cambios

El canal oficial del proyecto es su web pública:
https://bigshadowlabs.pages.dev/ — Estos términos pueden actualizarse
con nuevas versiones; la versión vigente es la incluida en `docs/` de
la versión instalada, con su fecha y número de versión del documento.

---

*Documento borrador 0.1 — revisión legal pendiente antes de su adopción
formal.*
