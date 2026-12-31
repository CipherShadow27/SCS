# db/ — Base de datos local de SCS

Esta carpeta guarda la base de datos **local** de SCS: usuarios, roles
(FIXER, RUNNER, VIGÍA, GHOST) y permisos por acción.

## Qué vive aquí

- `scs.db` — base SQLite creada en tu equipo al primer arranque.
  **Nunca se sube al repositorio**: está en `.gitignore`, junto con
  sus archivos `-journal` y respaldos `.migrado`.
- Este README, para que la carpeta exista al clonar el proyecto.

## Al clonar SCS

No necesitas crear nada a mano. Al ejecutar SCS por primera vez, la
aplicación crea la base y te pide registrar el primer usuario FIXER.
Cada instalación tiene sus propios usuarios y contraseñas; ninguna
credencial viaja en el código.

## Seguridad

- No compartas `scs.db`: contiene los hashes de contraseña de tu
  instalación.
- Si borras la base, SCS vuelve a estado inicial y pierdes usuarios y
  roles configurados. Haz respaldo local antes de tocarla.
- La clave de servicios externos (por ejemplo Groq) no vive aquí:
  va en tu `.env` local, tampoco versionado.

---

BigShadow Labs
