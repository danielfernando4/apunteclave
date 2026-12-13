# Plan de Tareas: Conexión de la Clave de DeepSeek

## Phase 1: Base Infrastructure, Configuration, and Data Models

### TASK-01: Modelos SQLAlchemy de credenciales, validaciones y consumo
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-05, REQ-06
- **Archivo:** `src/backend/backend/conexi_n_de_la_clave_de_deepseek/models.py`
- **Capa:** models
- **Descripción:** Definir `DeepSeekCredential` (`id` PK, `user_id` FK `users.id` UNIQUE NOT NULL, `encrypted_key` Text NOT NULL, `key_fingerprint` String(8) NOT NULL, `status` String(24) NOT NULL default `'pendiente_validacion'` con CHECK en `{'pendiente_validacion','activa','invalida'}`, `last_validated_at` DateTime nullable, `created_at`/`updated_at` NOT NULL, `revoked_at` nullable), `DeepSeekValidationLog` (`id` PK, `credential_id` FK NOT NULL, `result` String(24) CHECK en `{'valida','invalida','error_comunicacion'}`, `created_at` NOT NULL) y `DeepSeekConsumption` (`id` PK, `owner_user_id` FK NOT NULL, `tokens_used` Integer default 0, `cost_usd` Numeric(12,6) default 0, `period` String(16) NOT NULL, `created_at` NOT NULL). Heredar de `backend.database.Base`; tipos portables; sin `create_all`.
- **Criterio de Aceptación:** `python -c "from backend.conexi_n_de_la_clave_de_deepseek.models import DeepSeekCredential, DeepSeekValidationLog, DeepSeekConsumption"` importa sin error y las tablas exponen las columnas/constraints declaradas.
- **Dependencias:** Ninguna

### TASK-02: Cifrado de clave y cliente DeepSeek con timeout
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-06
- **Archivo:** `src/backend/backend/conexi_n_de_la_clave_de_deepseek/services.py`
- **Capa:** utils
- **Descripción:** Implementar `encrypt_key(plain)->str` / `decrypt_key(cipher)->str` (Fernet con `DEEPSEEK_ENCRYPTION_KEY` de env), `fingerprint(plain)->str` (últimos 4), `validate_key_with_provider(plain)->Literal['valida','invalida','error_comunicacion']` y `fetch_consumption(plain)->dict` usando `httpx` con `timeout=10` y manejo de `httpx.TimeoutException/HTTPError`; inyectar cliente vía parámetro `client=None` para tests con dobles. Nunca loggear la clave.
- **Criterio de Aceptación:** `encrypt_key`/`decrypt_key` son inversos; `fingerprint('sk-abc1234')=='1234'`; con doble que lanza timeout, `validate_key_with_provider` retorna `'error_comunicacion'` sin excepción.
- **Dependencias:** TASK-01

## Phase 2: Business Logic, Schemas, and API Endpoints (Backend)

### TASK-03: Esquemas Pydantic v2 del módulo
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06
- **Archivo:** `src/backend/backend/conexi_n_de_la_clave_de_deepseek/schemas.py`
- **Capa:** schemas
- **Descripción:** `KeyPayload` (`api_key: str` con `min_length=1` y validador que recorta y rechaza vacío → 422), `KeyRegisteredResponse` (`status`, `key_fingerprint`, `message`), `ConnectionStatusResponse` (`status: Literal['activa','invalida','pendiente_validacion','no_configurada']`, `key_fingerprint: str|None`, `last_validated_at: datetime|None`, `guidance: str`), `ValidationResponse` (`status`, `message`), `ConsumptionResponse` (`tokens_used:int`, `cost_usd:float`, `period:str`, `key_fingerprint:str`). Ningún esquema expone `encrypted_key` ni la clave completa.
- **Criterio de Aceptación:** `KeyPayload(api_key='   ')` lanza `ValidationError`; `ConnectionStatusResponse` serializa sin campo de clave completa.
- **Dependencias:** TASK-01

### TASK-04: Router de registro, estado y reemplazo de clave
- **Requisito Satisfecho:** REQ-01, REQ-03, REQ-04
- **Archivo:** `src/backend/backend/conexi_n_de_la_clave_de_deepseek/routes.py`
- **Capa:** routes
- **Descripción:** `APIRouter(prefix='/api/conexi_n_de_la_clave_de_deepseek', tags=['deepseek'])` con dependencia `get_current_user` (401 sin sesión) y guard `require_approved` (403 si `status!='aprobada'`). `POST /clave` → 201 `pendiente_validacion`, 409 si ya existe fila, `user_id` de sesión (ignorar body). `GET /estado` → 200 con `no_configurada` si no hay fila + `guidance` según estado. `PUT /clave` → 200, actualiza `encrypted_key`/`fingerprint`/`updated_at`, resetea `status='pendiente_validacion'` y `last_validated_at=None`, 404 si no existe. Registrar auditoría en `DeepSeekValidationLog`/log de eventos.
- **Criterio de Aceptación:** `POST /clave` con sesión aprobada retorna 201 y `key_fingerprint` de 4 chars; segundo `POST` retorna 409; `PUT /clave` sin fila retorna 404; `GET /estado` sin fila retorna `status='no_configurada'`.
- **Dependencias:** TASK-02, TASK-03

### TASK-05: Endpoints de validación, revocación y consumo
- **Requisito Satisfecho:** REQ-02, REQ-05, REQ-06
- **Archivo:** `src/backend/backend/conexi_n_de_la_clave_de_deepseek/routes.py`
- **Capa:** routes
- **Descripción:** `POST /validar` → 404 sin clave; llama `validate_key_with_provider`; en `'valida'`/`'invalida'` actualiza `status` y `last_validated_at` y persiste `DeepSeekValidationLog`; en `'error_comunicacion'` retorna 502 conservando estado previo (log `error_comunicacion`). `DELETE /clave` → 204 sin body, set `revoked_at` y elimina fila (o marca revocada); 404 sin clave. `GET /consumo` → 404 sin clave; llama `fetch_consumption`; 502 si proveedor falla; 200 con `tokens_used`, `cost_usd`, `period`, `key_fingerprint`. Todas las rutas exigen sesión (401) y cuenta aprobada (403).
- **Criterio de Aceptación:** `POST /validar` con doble válido retorna 200 `status='activa'` y crea log; con doble timeout retorna 502 y `status` previo intacto; `DELETE /clave` retorna 204 y `GET /estado` pasa a `no_configurada`; `GET /consumo` sin clave retorna 404.
- **Dependencias:** TASK-04

### TASK-06: Registro del router en main.py
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06
- **Archivo:** `src/backend/backend/main.py`
- **Capa:** routes
- **Descripción:** Importar `router` del módulo y `app.include_router(router)` una sola vez con prefijo `/api/conexi_n_de_la_clave_de_deepseek`; preservar `GET /health` y `CORSMiddleware`. No duplicar prefijos ni crear routers paralelos.
- **Criterio de Aceptación:** `GET /health` responde 200; `GET /api/conexi_n_de_la_clave_de_deepseek/estado` sin sesión responde 401 (no 404).
- **Dependencias:** TASK-05

## Phase 3: User Interface and Frontend Components (React)

### TASK-07: Cliente API tipado del módulo
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06
- **Archivo:** `src/frontend/src/views/conexi_n_de_la_clave_de_deepseek/moduleApi.ts`
- **Capa:** ui
- **Descripción:** Funciones `registerKey`, `getStatus`, `validateKey`, `replaceKey`, `revokeKey`, `getConsumption` usando `apiRequest` de `@/api/client` (base `import.meta.env.VITE_API_URL`). Tipos TS alineados con `schemas.py`. Prohibido `http://localhost` o puertos fijos.
- **Criterio de Aceptación:** `tsc --noEmit` pasa; ninguna función contiene URLs hardcodeadas.
- **Dependencias:** TASK-06

### TASK-08: Vista principal de conexión DeepSeek
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06
- **Archivo:** `src/frontend/src/views/conexi_n_de_la_clave_de_deepseek/DeepSeekKeyView.tsx`
- **Capa:** ui
- **Descripción:** Panel `data-testid="key-status"` con badge `Activa`/`Inválida`/`Pendiente de validación`/`No configurada` y `guidance`. Formulario `data-testid="register-key-form"` (input `type=password` `data-testid="api-key-input"`, botón `data-testid="register-key-button"`) → `POST /clave`, éxito `data-testid="register-success"` "Clave registrada correctamente". Botón `data-testid="validate-key-button"` → `POST /validar` con mensaje de resultado. Formulario `data-testid="replace-key-form"` visible si hay clave → `PUT /clave`, éxito "Clave reemplazada; valide la nueva clave". Botón `data-testid="revoke-key-button"` → `DELETE /clave`, `data-testid="revoke-success"`, error `data-testid="revoke-error"`. Muestra `key_fingerprint` (últimos 4). Recarga `GET /estado` tras cada mutación.
- **Criterio de Aceptación:** Con estado `no_configurada` solo se muestra el formulario de registro; tras registrar aparece botón validar y formulario de reemplazo; tras revocar vuelve a `No configurada`.
- **Dependencias:** TASK-07

### TASK-09: Panel de consumo asociado
- **Requisito Satisfecho:** REQ-06
- **Archivo:** `src/frontend/src/views/conexi_n_de_la_clave_de_deepseek/ConsumptionPanel.tsx`
- **Capa:** ui
- **Descripción:** Panel `data-testid="consumption-panel"` que llama `GET /consumo`; tabla `data-testid="consumption-table"` con tokens y costo USD; empty state `data-testid="consumption-empty"` con enlace a registrar clave cuando 404; error `data-testid="consumption-error"` cuando 502. Nunca renderiza la clave completa.
- **Criterio de Aceptación:** Con 404 muestra empty state con enlace; con 502 muestra `consumption-error`; con 200 renderiza fila con `tokens_used` y `cost_usd`.
- **Dependencias:** TASK-07

### TASK-10: Ruta y navegación en App.tsx
- **Requisito Satisfecho:** REQ-01, REQ-03, REQ-06
- **Archivo:** `src/frontend/src/App.tsx`
- **Capa:** ui
- **Descripción:** Añadir ruta `/perfil/clave-deepseek` dentro de `ProtectedLayout` renderizando `DeepSeekKeyView` + `ConsumptionPanel`. Enlazar desde `PerfilView` (o navegación compartida) con `data-testid="nav-deepseek-key"`. No crear `src/frontend/src/views/conexi_n_de_la_clave_de_deepseek/` ni `components/`.
- **Criterio de Aceptación:** Navegar a `/perfil/clave-deepseek` autenticado renderiza la vista; sin sesión redirige a login.
- **Dependencias:** TASK-08, TASK-09

## Phase 4: Integration, Verification, and Automated Tests

### TASK-11: Tests backend de registro y estado (REQ-01, REQ-03)
- **Requisito Satisfecho:** REQ-01, REQ-03
- **Archivo:** `src/backend/tests/test_deepseek_key_registration.py`
- **Capa:** tests
- **Descripción:** Con `TestClient` y persistencia real (fixtures de usuario aprobado/pendiente/cancelado/eliminado y sesión): `test_req_01_ac1_register_key_positive`, `test_req_01_ac3_key_not_returned_plain`, `test_req_01_ac4_empty_key_422`, `test_req_01_ac5_unauthenticated_401`, `test_req_01_ac6_pending_account_403`, `test_req_01_ac7_cancelled_account_403`, `test_req_01_ac8_deleted_account_403`, `test_req_01_ac9_foreign_user_403`, `test_req_01_ac10_duplicate_register_409`, `test_req_01_ac11_unique_user_key_invariant`, `test_req_03_ac1_get_status_positive`, `test_req_03_ac2_invalid_shows_guidance`, `test_req_03_ac3_not_configured_shows_guidance`, `test_req_03_ac4_unauthenticated_401`, `test_req_03_ac5_foreign_user_403`, `test_req_03_ac6_latest_state_reflected`. Asertar status + body + estado persistido.
- **Criterio de Aceptación:** `pytest src/backend/tests/test_deepseek_key_registration.py` pasa en verde.
- **Dependencias:** TASK-06

### TASK-12: Tests backend de validación y reemplazo (REQ-02, REQ-04)
- **Requisito Satisfecho:** REQ-02, REQ-04
- **Archivo:** `src/backend/tests/test_deepseek_key_validation.py`
- **Capa:** tests
- **Descripción:** Con dobles del cliente DeepSeek (monkeypatch de `validate_key_with_provider`): `test_req_02_ac1_validate_positive`, `test_req_02_ac2_success_marks_active`, `test_req_02_ac3_invalid_marks_invalid`, `test_req_02_ac4_no_key_404`, `test_req_02_ac5_provider_error_preserves_state`, `test_req_02_ac6_pending_account_403`, `test_req_02_ac7_cancelled_account_403`, `test_req_02_ac8_deleted_account_403`, `test_req_02_ac9_validation_log_persisted`, `test_req_04_ac1_replace_positive`, `test_req_04_ac3_key_not_returned_plain`, `test_req_04_ac4_status_pending_after_replace`, `test_req_04_ac5_empty_key_422`, `test_req_04_ac6_no_key_404`, `test_req_04_ac7_foreign_user_403`, `test_req_04_ac8_pending_account_403`, `test_req_04_ac9_cancelled_account_403`, `test_req_04_ac10_deleted_account_403`, `test_req_04_ac11_single_key_invariant`.
- **Criterio de Aceptación:** `pytest src/backend/tests/test_deepseek_key_validation.py` pasa; el test de error de proveedor verifica `status` previo intacto.
- **Dependencias:** TASK-06

### TASK-13: Tests backend de revocación y consumo (REQ-05, REQ-06)
- **Requisito Satisfecho:** REQ-05, REQ-06
- **Archivo:** `src/backend/tests/test_deepseek_key_revocation_consumption.py`
- **Capa:** tests
- **Descripción:** `test_req_05_ac1_revoke_own_key_204`, `test_req_05_ac2_status_not_configured_after_revoke`, `test_req_05_ac3_confirmation_message`, `test_req_05_ac4_revoke_without_key_404`, `test_req_05_ac5_revoke_foreign_key_403`, `test_req_05_ac6_pending_account_revoke_403`, `test_req_05_ac7_cancelled_account_revoke_403`, `test_req_05_ac8_deleted_account_revoke_403`, `test_req_05_ac9_ai_ignores_revoked_key`, `test_req_05_unauthorized_401_no_mutation`, `test_req_06_ac1_own_consumption_200`, `test_req_06_ac2_no_key_404_guidance`, `test_req_06_ac3_unauthenticated_401`, `test_req_06_ac4_foreign_consumption_403`, `test_req_06_ac5_provider_failure_502`, `test_req_06_ac6_no_full_key_exposed`, `test_req_06_pending_account_403`, `test_req_06_cancelled_account_403`, `test_req_06_deleted_account_403`. Dobles de `fetch_consumption`.
- **Criterio de Aceptación:** `pytest src/backend/tests/test_deepseek_key_revocation_consumption.py` pasa; `test_req_05_unauthorized_401_no_mutation` verifica fila intacta.
- **Dependencias:** TASK-06

### TASK-14: Tests frontend de registro, validación y estado
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03
- **Archivo:** `src/frontend/src/views/conexi_n_de_la_clave_de_deepseek/__tests__/deepseek-key.test.tsx`
- **Capa:** tests
- **Descripción:** Vitest + Testing Library con `moduleApi` mockeado: `test_ui_req_01_register_flow` (llenar `api-key-input`, click `register-key-button`, ver `register-success`), `test_ui_req_02_validate_flow` (click `validate-key-button`, ver badge `Activa`), `test_ui_req_03_status_panel_flow` (estado `invalida` muestra guidance y fingerprint).
- **Criterio de Aceptación:** `bun run test` pasa los 3 tests; usan `data-testid` estables.
- **Dependencias:** TASK-08

### TASK-15: Tests frontend de reemplazo, revocación y consumo
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-06
- **Archivo:** `src/frontend/src/views/conexi_n_de_la_clave_de_deepseek/__tests__/deepseek-consumption.test.tsx`
- **Capa:** tests
- **Descripción:** `test_ui_req_04_replace_flow` (form reemplazo → mensaje "Clave reemplazada; valide la nueva clave"), `test_ui_req_05_revoke_flow` (click `revoke-key-button` → `revoke-success` y `key-status` = "No configurada"), `test_ui_req_06_consumption_flow` (tabla con tokens/costo), `test_ui_req_06_empty_state_flow` (404 → `consumption-empty` con enlace).
- **Criterio de Aceptación:** `bun run test` pasa los 4 tests.
- **Dependencias:** TASK-08, TASK-09

### TASK-16: Verificación de build y typecheck
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06
- **Archivo:** `src/frontend/package.json`
- **Capa:** tests
- **Descripción:** Confirmar scripts `typecheck` (`tsc --noEmit`) y `build` (`vite build`); ejecutar `bun run typecheck && bun run build` y `pytest src/backend/tests/` sin servidores en background. No añadir `NODE_ENV=` en scripts.
- **Criterio de Aceptación:** `tsc --noEmit` sin errores, `bun run build` genera `dist/`, y la suite pytest completa pasa.
- **Dependencias:** TASK-11, TASK-12, TASK-13, TASK-14, TASK-15