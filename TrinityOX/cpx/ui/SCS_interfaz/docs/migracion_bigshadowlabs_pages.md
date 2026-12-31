# Migración Shadoweb → BigShadowLabs en Cloudflare Pages

**BigShadow Labs — plan planteado, sin ejecutar todavía**
Fecha: 2026-12-17

## Objetivo

Unificar la imagen pública del proyecto usando `bigshadowlabs.pages.dev`
en lugar de `shadoweb.pages.dev`, mientras no exista un dominio propio.
La idea es que el enlace que vea un colaborador o donador diga el nombre
de la marca, no el nombre interno de la página.

## Lo que ya se validó

- En Cloudflare Pages el subdominio `*.pages.dev` sale del nombre del
  proyecto y **no se puede renombrar**: para cambiarlo hay que crear un
  proyecto nuevo con el nombre deseado.
- Si el nombre `bigshadowlabs` ya estuviera ocupado por otra cuenta,
  Cloudflare agrega caracteres aleatorios al subdominio. Si eso pasa,
  nos detenemos: no aceptamos un nombre deformado tipo
  `bigshadowlabs-abc.pages.dev`, porque pierde el sentido profesional.
- No aparece un sitio indexado en `bigshadowlabs.pages.dev`, pero la
  disponibilidad solo se confirma al crear el proyecto. No se promete
  que esté libre hasta verlo creado.
- El proyecto actual `shadoweb` no se borra al inicio. Queda vivo como
  respaldo y para quien ya tenga el enlace viejo, hasta validar el nuevo.

## Orden de trabajo propuesto

1. **Primero cerrar la documentación.** Confirmar el commit de
   documentación de SCS (README, CONTRIBUTING, requirements detallado y
   `docs/`) y que el About de GitHub quedó guardado. No mezclar la
   migración con ese commit.
2. **Crear el proyecto nuevo en Cloudflare Pages** con nombre exacto
   `bigshadowlabs`, con los mismos archivos de la página actual.
   - Si Cloudflare entrega `bigshadowlabs.pages.dev` exacto: seguir.
   - Si entrega el nombre con caracteres agregados: detener, borrar ese
     intento y decidir otra ruta. No actualizar ningún enlace.
3. **Validar el sitio nuevo antes de anunciar nada:**
   - Carga la página principal y se ven GENESIS, TRINITYOX y
     PROTOCOL-ALFA.
   - Imágenes, estilos y scripts cargan sin errores.
   - Se revisa en computadora y en el celular.
   - Ningún enlace interno apunta de regreso a `shadoweb.pages.dev`.
4. **Actualizar los enlaces públicos, en este orden:**
   - About de GitHub: Website pasa a `https://bigshadowlabs.pages.dev/`.
   - README de SCS: la línea "Sitio del proyecto" (hoy apunta a
     `shadoweb.pages.dev`).
   - Buscar en el repo cualquier otra mención antes de cerrar:
     `grep -R "shadoweb.pages.dev" .`
   - Perfiles donde ya esté publicado el enlace viejo (por ejemplo
     Patreon u otras redes), solo los que él confirme.
5. **Registrar el cambio el mismo día**, siguiendo la regla nueva:
   - `docs/changelog.md`: migración de subdominio Pages.
   - `docs/devlog.md`: por qué se hizo (unificación de marca antes de
     colaboración/donación) y que `shadoweb` queda como respaldo.
   - `docs/roadmap.md`: dominio propio sigue pendiente, sin fecha.
   - Commit sugerido:
     `Sitio oficial unificado: bigshadowlabs.pages.dev`
6. **Decidir después, sin prisa, qué hacer con `shadoweb`:**
   - Opción segura: dejarlo vivo un tiempo como respaldo.
   - Borrarlo solo cuando el nuevo lleve días validado y ya no haya
     enlaces viejos circulando. Borrar el proyecto viejo no es parte de
     esta migración.

## Qué no se hace

- No se compra dominio `.com` en este paso. Eso ya se descartó antes y
  solo se retoma si él lo decide.
- No se borra `shadoweb` el mismo día.
- No se cambia el contenido de la página en la misma migración: primero
  mismo sitio, nuevo nombre; el rediseño, si viene, va en otro commit.
  Así, si algo se rompe, se sabe exactamente dónde empezó.

## Decisión pendiente de Adamska

- Hacer la migración mañana, ya con la documentación subida, o
- Dejar `shadoweb.pages.dev` como está hasta tener dominio propio.

---

*BigShadow Labs — la manada del futuro nunca duerme: protege la red con
garras digitales.*
