# Reglas del proyecto (generado por KOSMO)

## Stack
- Backend: FastAPI + uv (uv sync). Frontend: bun (bun install, bun run dev).
- Prefiere bun/uv sobre npm/pip salvo que el proyecto lo exija.

## DAG de módulos (specs)
- Acceso, Perfil de Estudio y Administración de Cuentas: —
- Materias y Apuntes de Estudio: ['f43e11e9-3259-46ec-905d-b1343fedd5ac']
- Conexión de la Clave de DeepSeek: ['f43e11e9-3259-46ec-905d-b1343fedd5ac']
- Generación de Material de Repaso con IA: ['7898b489-5417-42bb-8af5-b0c48f5d28d1', '9c41470f-5730-4dc9-878e-a920ea618ad3']

## Alcance por generación
Cada run implementa UNA área funcional (spec) (ver specs/6ec04378-3644-43de-9fe0-fd74faeea812/requirements.md) dentro de src/,
consumiendo directamente los modelos de sus áreas upstream en 'src/backend/backend/<upstream_slug>/models.py'. No modificar módulos ajenos.
- Arquitectura Canónica: Backend en src/backend/backend/<nombre_modulo>/ (se importa como `backend.<nombre_modulo>`).
- Frontend en src/frontend/src/views/<nombre_modulo>/ y registro en App.tsx.
- Configuración y Build: Si faltan archivos de configuración base (package.json, vite.config.ts, tsconfig.json, pyproject.toml) o dependencias para compilar y empaquetar, tienes autorización total para crearlos o ajustarlos antes de concluir.
- Persistence: SQLite via `DATABASE_URL` (local and Render). Use portable SQLAlchemy types (NEVER `sqlalchemy.dialects.postgresql`) and never use `Base.metadata.create_all` in production.
- Migrations: do not write migrations manually or run temporary `alembic revision/upgrade/downgrade`; KOSMO runs `alembic` with `render_as_batch=True` at the end.
- SQLite concurrency: do not rely solely on `.with_for_update()` (no-op in SQLite); enforce uniqueness with `UniqueConstraint`/`Index(..., unique=True)` + `try/except IntegrityError -> 409`.
- In `src/backend/tests/conftest.py`, read `TEST_DATABASE_URL` or `DATABASE_URL` from env via `os.environ.get(...)` (falling back to a `tempfile` SQLite file only if unset), create schema in a session fixture, and clean between tests with `DELETE` in reverse `Base.metadata.sorted_tables` order (never `TRUNCATE ... CASCADE`).

## Verificación incremental por capas (sin levantar servidores sueltos)
Valida al terminar CADA capa (no esperes al final con todos los archivos sin probar):
- Capa 1 (models + schemas): `uv run python -c "import backend.<slug>.models, backend.<slug>.schemas"` + `python3 .kosmo/check.py --stage schemas`
- Capa 2 (backend + tests): `uv run python -m compileall backend` + `uv run python -c "from backend.main import app"` + `uv run ruff check .` + **solo los tests de esta spec** (`uv run pytest <archivos_test_del_modulo> -q`, y tests de otro módulo únicamente si modificaste su código) + `python3 .kosmo/check.py --stage backend`. NO corras toda la suite histórica acumulada dentro de OpenCode: KOSMO la ejecuta completa en Fase 4.
- Capa 3 (frontend + build): usa alias prefijados al importar páginas en `App.tsx`, y valida con `bunx tsc --noEmit` + `bunx eslint .` (si existe config) + `bunx vitest run src/views/<modulo_slug>/` (o `bun run test` si es la spec inicial) + `bun run build` + `python3 .kosmo/check.py --stage frontend`
- Cierre final: verifica `.kosmo/e2e/manifest.json` (BD vacía `/setup`, `@example.com`/`@empresa.com`, `expect_url` tras login/setup antes de `goto`) y ejecuta `python3 .kosmo/check.py --stage all` antes de emitir el resumen (sin ejecutar `--stage smoke`: lo corre SandboxVerifier).
- Si el contrato técnico incluye UI, los tests de componentes son obligatorios; si incluye E2E, usa los flujos reales del manifiesto y prepara sus propios datos. Los flujos de solo lectura declaran `read_only: true`; el resto debe producir una mutación real. Nunca simules éxito ni conviertas 409/403/422 en éxito.
- No agregues fallbacks caseros de JWT/hash/EmailStr para compensar un intérprete equivocado; corrige el entorno con uv.
- PROHIBIDO levantar servidores manuales en segundo plano (`uvicorn &`, `vite dev`) ni correr `--stage smoke` o scripts ad-hoc de Playwright/Chromium/Alembic en bash: usa TestClient en pytest; KOSMO ejecuta migraciones, smoke y E2E real tras tu turno.

## Skills disponibles (invócalas con la herramienta 'skill')
- kosmo-self-review: protocolo obligatorio por micro-ciclos (schemas -> backend -> frontend -> all) con .kosmo/check.py.
- frontend-design: directiva de diseño profesional adaptada al dominio con Tailwind CSS y Lucide Icons (evita monocromos y AI-slop).
- test-driven-development: úsala para bugs y cambios pequeños; para el primer scaffold aplica tests contractuales positivos/negativos sin borrar código ya implementado.
- backend-security: úsala si el contrato técnico tiene quality.has_auth=true; la autoridad debe ser el backend, nunca cabeceras X-Actor-* ni localStorage.
- Portabilidad: usa rutas relativas y APIs multiplataforma; nada de `/tmp` fijo ni `NODE_ENV=...` en scripts.
- verification-before-completion: muestra evidencia real (N passed, 0 errores) antes de declarar terminado.
- systematic-debugging: úsala ante cualquier bug o test rojo.

## Despliegue (Render)
DEPLOYMENT RULES (Render-deployable code):
1. backend/database.py: read DATABASE_URL from env (default embedded SQLite `sqlite:///./app.db` with `PRAGMA foreign_keys=ON` and WAL mode). SQLite is the persistence and verification engine. All SQLAlchemy models MUST inherit from backend.database.Base using portable SQLAlchemy types (`Uuid(as_uuid=True)`, `JSON`, `DateTime(timezone=True)`, `String(N)` — NEVER `sqlalchemy.dialects.postgresql`).
2. backend/main.py: CORSMiddleware is MANDATORY. Keep allow_origins from BACKEND_CORS_ORIGINS and allow_credentials=True (never use wildcard allow_origin_regex such as https://.*\.onrender\.com with allow_credentials=True). NEVER remove or comment out CORS middleware when registering routers.
3. backend/main.py: GET /health endpoint returning {"status": "ok"} (Render health check).
4. frontend: STRICTLY FORBIDDEN to use 'http://localhost' or 'http://127.0.0.1' in components, hooks, or pages. In production (Render) the frontend runs in the user's browser and cannot reach localhost.
5. frontend/src/api/client.ts: EVERY backend request MUST import and use `apiRequest` from `src/api/client.ts` (or `@/api/client`). apiRequest normalizes URLs, handles VITE_API_URL, and absorbs Render cold-start retries.
6. backend: Register every functional module router in main.py with prefix `/api/{module}`.
7. Backend Python package MUST be importable as `backend.main` (src/backend/backend/ with __init__.py and main.py) — the canonical Dockerfile runs migrations and `uvicorn backend.main:app`. Do NOT use other package names.
8. Frontend build MUST output dist/ via `bun run build` (matches staticPublishPath).
9. All frontend navigation uses react-router Link/useNavigate: FORBIDDEN <a href> or window.location.
10. SECRET_KEY (if backend signs tokens/encrypts): read from env SECRET_KEY; no weak hardcoded default in production.
11. Visible app title/brand MUST use the PROJECT NAME (not the spec domain).
12. FORBIDDEN to modify render.yaml or Dockerfile (managed by KOSMO and validated before push).
13. FORBIDDEN to use Base.metadata.create_all as a production strategy. Schema is created and evolved via versioned Alembic migrations.
14. Generated project includes `src/backend/alembic.ini` and `src/backend/migrations/`. Do not delete them or edit prior migrations; KOSMO runs `alembic revision --autogenerate` after the agent.
15. Target DB engine is SQLite via `DATABASE_URL` (`sqlite:///./app.db` on Render). Use standard SQLAlchemy compatible with SQLite and Alembic `render_as_batch=True`.
16. Do not run temporary migrations or leave `.db` files in the repo as verification artifacts; KOSMO validates Alembic and real E2E against an isolated ephemeral SQLite DB.


## Convenciones (steering)

