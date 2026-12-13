# ApunteClave

Proyecto generado por KOSMO (Spec-Driven Development).

## Verificar sin levantar servidores

**Backend:**
```bash
uv sync
uv run python -m compileall backend
uv run python -c "from backend.main import app"   # importa la app (valida cableado, sin HTTP)
uv run ruff check .
uv run pytest                           # tests con TestClient/httpx (sin servidores)
```

**Frontend:**
```bash
bun install
bunx tsc --noEmit                        # typecheck estricto
bunx eslint .
bun run test                            # tests de componentes (Vitest + Testing Library)
bun run build                           # build de producción (sin dev server)
```

## Aplicar migraciones

```bash
alembic -c backend/alembic.ini upgrade head
```

## Ejecutar (manual, cuando quieras)

```bash
uv run uvicorn backend.main:app --reload --port 8000
bun run dev
```

## Despliegue (Render)

El repo incluye `render.yaml` (Blueprint) y `Dockerfile` escritos por KOSMO.
NO los modifiques: se re-escriben canónicamente y se validan antes de cada push.
Render los usa tal cual: API en `/health`, CORS por `BACKEND_CORS_ORIGINS`, frontend
estático en `dist/` con proxy same-origin `/api/*` -> `https://{slug}-api.onrender.com/api/*`
(para cookies HttpOnly seguras sin bloqueo cross-site), rewrite SPA `/*` -> `index.html` y `VITE_API_URL=/api`.
El nombre del Blueprint en Render es libre (solo es una etiqueta); los nombres de
los servicios y sus URLs los define este `render.yaml`.
El Blueprint configura `DATABASE_URL=sqlite:///./app.db` automáticamente en el API
(con `uvicorn --workers 1` y `alembic upgrade head` al arrancar).
Nota: el almacenamiento del plan gratuito de Render es efímero entre redeploys o reinicios.
