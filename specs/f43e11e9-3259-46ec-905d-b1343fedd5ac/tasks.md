# Plan de Tareas: Acceso, Perfil de Estudio y Administración de Cuentas

## Phase 1: Base Infrastructure, Configuration, and Data Models

### TASK-01: Modelos SQLAlchemy de identidad, sesiones, perfiles y auditoría
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/backend/backend/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/models.py`
- **Capa:** models
- **Descripción:** Definir `User` (id PK, email único lowercase, password_hash, role `admin|student`, status `pending|approved|cancelled|deleted` default pending, created_at, updated_at, last_login_at, deleted_at), `Session` (id, token_hash único, user_id FK, expires_at, revoked_at), `UserProfile` (user_id PK/FK, full_name, education_level, subjects JSON, updated_at), `AccountStatusHistory` (id, user_id FK, previous_status, new_status, changed_at), `StudySpace` (id, user_id FK único, created_at), `StudySpaceItem` (id, study_space_id FK, owner_user_id FK, title, created_at). Tipos portables SQLAlchemy 2.0 (`String`, `DateTime`, `JSON`, `Integer`). Índice único parcial para garantizar un solo `role='admin'` (usar `Index(..., unique=True, sqlite_where=..., postgresql_where=...)`). Heredar de `backend.database.Base`.
- **Criterio de Aceptación:** Importar el módulo sin errores; `Base.metadata.tables` contiene las 6 tablas con FKs y el índice único parcial de admin.
- **Dependencias:** Ninguna

### TASK-02: Utilidades de seguridad (hash, tokens, dependencias de auth)
- **Requisito Satisfecho:** REQ-03, REQ-04, REQ-05
- **Archivo:** `src/backend/backend/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/security.py`
- **Capa:** utils
- **Descripción:** Implementar `hash_password`/`verify_password` (bcrypt o passlib), `create_session_token` (secreto `SECRET_KEY` de entorno, expiración configurable), `hash_token` (sha256), y dependencias FastAPI `get_current_session` (lee `Authorization: Bearer`, valida token_hash no revocado y no expirado, 401 si falla), `require_approved_student`, `require_admin` (403 si rol incorrecto). Nunca leer roles de cabeceras `X-Actor-*` ni del body.
- **Criterio de Aceptación:** Funciones importables; `require_admin` devuelve 403 con sesión de estudiante y 401 sin sesión.
- **Dependencias:** TASK-01

## Phase 2: Business Logic, Schemas, and API Endpoints (Backend)

### TASK-03: Esquemas Pydantic v2 y router de setup + auth
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04
- **Archivo:** `src/backend/backend/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/schemas.py` y `src/backend/backend/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/routes.py`
- **Capa:** schemas, routes
- **Descripción:** `schemas.py`: `SetupRequest` (full_name, email: EmailStr, password min 8), `RegisterRequest` (full_name, email, password min 8, education_level, subjects list), `LoginRequest`, `UserOut`, `ProfileOut/ProfileUpdate`, `AccountOut`, `StatusHistoryOut`, `SpaceOut`. `routes.py` (APIRouter): `GET /setup-status` → `{completed: bool}`; `POST /setup` → 201 crea admin approved/active, 409 si ya existe admin, 422 si faltan campos; `POST /auth/register` → 201 student pending, 409 email duplicado o sin admin, 422 campos/contraseña débil; `POST /auth/login` → 200 con token (admin o student approved), 401 credenciales inválidas (mensaje genérico), 403 pendiente/cancelada/eliminada, 409 sin admin; `POST /auth/logout` → 204 revoca sesión (401 sin sesión); `GET /me` → 200/401.
- **Criterio de Aceptación:** Endpoints responden con los códigos declarados; login de cuenta pendiente devuelve 403 con `detail` en español.
- **Dependencias:** TASK-02

### TASK-04: Endpoints de perfil, espacio de estudio y administración de cuentas
- **Requisito Satisfecho:** REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/backend/backend/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/routes.py`
- **Capa:** routes
- **Descripción:** Añadir al router: `GET /perfil` (200/401/403), `PUT /perfil` (200, 422 campos faltantes, 401/403), `PUT /perfil/{user_id}` (403 si no titular); `GET /espacio` (200 propio, 401/403), `GET /espacio/{user_id}` (403 si ajeno, antes de 404); `GET /admin/cuentas` (200 lista ordenada created_at desc, 401/403), `GET /admin/cuentas/{id}` (200/404/403/401), `POST /admin/cuentas/{id}/aprobar` (200, 409 no pendiente, 404 inexistente, 403 no admin), `POST /admin/cuentas/{id}/cancelar` (200, 409 no cancelable, 404, 403), `DELETE /admin/cuentas/{id}` (200 estado deleted + retira contenido, 409 ya eliminada, 404, 403). Cada cambio de estado inserta `AccountStatusHistory` y actualiza `updated_at`/`deleted_at`. Mensajes `detail` en español.
- **Criterio de Aceptación:** Todas las rutas responden con códigos y `detail` esperados; aprobar habilita login; cancelar/eliminar bloquean login y espacio.
- **Dependencias:** TASK-03

### TASK-05: Registro del router en main.py y CORS
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/backend/backend/main.py`
- **Capa:** routes
- **Descripción:** Incluir el router exactamente una vez con `prefix="/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas"`. Preservar `GET /health` y `CORSMiddleware`. No duplicar prefijos ni crear routers paralelos.
- **Criterio de Aceptación:** `GET /health` responde 200; `GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup-status` responde 200.
- **Dependencias:** TASK-04

## Phase 3: User Interface and Frontend Components (React)

### TASK-06: Cliente API tipado y tipos compartidos
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/frontend/src/api/client.ts` y `src/frontend/src/api/types.ts`
- **Capa:** ui
- **Descripción:** `apiRequest<T>(path, options)` usando `import.meta.env.VITE_API_URL`, adjunta `Authorization: Bearer` desde token en memoria (no localStorage como autoridad), parsea `detail` de errores. `types.ts` con `User`, `Profile`, `Account`, `Space`, `SetupStatus`. Prohibido `http://localhost` o puertos fijos.
- **Criterio de Aceptación:** `tsc --noEmit` pasa; `apiRequest` propaga status y `detail`.
- **Dependencias:** TASK-05

### TASK-07: Vistas Setup, Login y Registro
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04
- **Archivo:** `src/frontend/src/views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/SetupView.tsx`, `LoginView.tsx`, `RegisterView.tsx`
- **Capa:** ui
- **Descripción:** `SetupView` (`/setup`): consulta `GET /setup-status`; si `completed=true` muestra "La configuración inicial ya fue completada"; formulario nombre/email/contraseña con botón "Crear administrador" → `POST /setup`; lista campos faltantes ante 422. `LoginView` (`/login`): email/contraseña, botón "Iniciar sesión" → `POST /auth/login`; redirige a `/estudio` (student) o `/admin/cuentas` (admin); mensajes "Credenciales no válidas", "Cuenta pendiente de aprobación", "Cuenta no habilitada"; mensaje "Sesión cerrada" tras logout. `RegisterView` (`/registro`): nombre/email/contraseña/nivel/materias, botón "Registrarme" → `POST /auth/register`; éxito "Solicitud recibida, pendiente de aprobación"; error "El identificador ya está en uso" ante 409; lista campos faltantes ante 422. `data-testid` estables (`setup-form`, `login-form`, `register-form`, `login-error`, etc.).
- **Criterio de Aceptación:** Formularios renderizan y consumen los endpoints vía `apiRequest`; mensajes de error/éxito visibles por `data-testid`.
- **Dependencias:** TASK-06

### TASK-08: Vistas Perfil, Espacio de Estudio y Admin Cuentas
- **Requisito Satisfecho:** REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/frontend/src/views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/PerfilView.tsx`, `EspacioEstudioView.tsx`, `AdminCuentasView.tsx`
- **Capa:** ui
- **Descripción:** `PerfilView` (`/perfil`): `data-testid=perfil-form` con campos name/education_level/subjects → `PUT /perfil`; `perfil-success` y `perfil-error` por campo. `EspacioEstudioView` (`/espacio`): `data-testid=espacio-panel` → `GET /espacio`; `espacio-bloqueado` en 401/403; `espacio-contenido-list` solo contenido propio. `AdminCuentasView` (`/admin/cuentas`): `cuentas-table`/`cuentas-list` → `GET /admin/cuentas`; badges `estado-{id}`; botones `btn-aprobar-{id}`, `btn-cancelar-{id}`, `btn-eliminar-{id}` con diálogo `confirmar-eliminar`; mensajes `aprobar-error`, `cancelar-error`, `error-eliminar`, `mensaje-eliminada`, `error-cuenta-no-encontrada`; detalle `cuenta-detalle` → `GET /admin/cuentas/{id}`; botón "Cerrar sesión" → `POST /auth/logout`.
- **Criterio de Aceptación:** Cada vista consume su endpoint vía `apiRequest` y muestra estados/mensajes por `data-testid`.
- **Dependencias:** TASK-07

### TASK-09: Rutas en App.tsx y guardas de navegación
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/frontend/src/App.tsx`
- **Capa:** ui
- **Descripción:** Registrar rutas `/setup`, `/login`, `/registro`, `/perfil`, `/espacio`, `/admin/cuentas`. Guarda de sesión: sin token redirige a `/login`; student approved → `/espacio`/`/perfil`; admin → `/admin/cuentas`. Tras logout redirige a `/login` con mensaje "Sesión cerrada". Navegación compartida con botón "Cerrar sesión" en vistas protegidas.
- **Criterio de Aceptación:** Rutas accesibles; acceso sin sesión a `/espacio` redirige a `/login`.
- **Dependencias:** TASK-08

## Phase 4: Integration, Verification, and Automated Tests

### TASK-10: Tests backend de setup, registro y login
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03
- **Archivo:** `src/backend/tests/test_auth_setup.py`
- **Capa:** tests
- **Descripción:** Con `TestClient` y BD de prueba real (SQLite aislada vía fixture, sin `create_all` en producción): `test_req_01_ac1_setup_available_when_no_admin`, `test_req_01_ac2_setup_creates_approved_admin`, `test_req_01_ac3_setup_blocked_when_admin_exists`, `test_req_01_ac4_setup_missing_fields_422`, `test_req_01_ac5_register_and_login_blocked_without_admin`, `test_req_01_ac6_single_admin_invariant`, `test_req_01_weak_password_422`, `test_req_02_ac1_register_creates_pending`, `test_req_02_ac2_duplicate_email_409`, `test_req_02_ac3_missing_fields_422`, `test_req_02_ac4_pending_cannot_access_space`, `test_req_02_ac5_unique_identifier_and_status`, `test_req_02_weak_password_422`, `test_req_03_ac1_approved_login_success`, `test_req_03_ac2_invalid_credentials_401`, `test_req_03_ac3_pending_login_403`, `test_req_03_ac4_cancelled_login_403`, `test_req_03_ac4_deleted_login_403`, `test_req_03_ac5_admin_login_success`, `test_req_03_ac6_credentials_validated_before_access`, `test_req_03_header_escalation_403`.
- **Criterio de Aceptación:** Todos los tests pasan; negativos verifican ausencia de efecto persistente.
- **Dependencias:** TASK-05

### TASK-11: Tests backend de sesión, espacio y perfil
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-06
- **Archivo:** `src/backend/tests/test_session_space_profile.py`
- **Capa:** tests
- **Descripción:** `test_req_04_ac1_logout_revokes_session`, `test_req_04_ac2_no_access_after_logout`, `test_req_04_ac3_protected_requires_reauth`, `test_req_04_ac4_token_reuse_401`, `test_req_04_logout_without_session_401`, `test_req_05_ac1_unauthenticated_denied`, `test_req_05_ac2_pending_denied`, `test_req_05_ac3_cancelled_denied`, `test_req_05_ac4_deleted_denied`, `test_req_05_ac5_approved_sees_own_content_only`, `test_req_05_ac6_foreign_space_forbidden`, `test_req_05_ac7_auth_and_status_checked_before_access`, `test_req_06_ac1_update_valid_profile`, `test_req_06_ac2_missing_required_fields_422`, `test_req_06_ac3_foreign_profile_forbidden`, `test_req_06_ac4_pending_cannot_update`, `test_req_06_ac5_cancelled_cannot_update`, `test_req_06_ac6_deleted_cannot_update`, `test_req_06_ac7_profile_persisted_per_account`.
- **Criterio de Aceptación:** Todos pasan; 403 antes de 404 en espacio ajeno; perfil persiste por cuenta.
- **Dependencias:** TASK-10

### TASK-12: Tests backend de administración de cuentas
- **Requisito Satisfecho:** REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/backend/tests/test_admin_accounts.py`
- **Capa:** tests
- **Descripción:** `test_req_07_ac1_admin_lists_accounts_with_status`, `test_req_07_ac2_approve_pending_enables_access`, `test_req_07_ac3_approve_non_pending_409`, `test_req_07_ac4_pending_remains_blocked`, `test_req_07_ac5_status_change_audited`, `test_req_07_approve_nonexistent_404`, `test_req_07_student_forbidden_403`, `test_req_08_ac1_cancel_revokes_access`, `test_req_08_ac2_cancelled_login_forbidden`, `test_req_08_ac3_cancel_non_cancellable_409`, `test_req_08_ac4_cancelled_space_blocked`, `test_req_08_ac5_cancelled_status_in_history`, `test_req_08_cancel_nonexistent_404`, `test_req_08_student_forbidden_403`, `test_req_09_ac1_delete_sets_eliminada`, `test_req_09_ac2_delete_revokes_access`, `test_req_09_ac3_delete_removes_content`, `test_req_09_ac4_login_eliminada_forbidden`, `test_req_09_ac5_protected_endpoint_eliminada_forbidden`, `test_req_09_ac6_delete_already_eliminada_conflict`, `test_req_09_ac7_espacio_bloqueado_eliminada`, `test_req_09_ac8_estado_eliminada_persistido`, `test_req_09_delete_not_found_404`, `test_req_09_delete_forbidden_non_admin_403`, `test_req_09_delete_unauthenticated_401`, `test_req_10_ac1_list_shows_estado`, `test_req_10_ac2_list_all_estados`, `test_req_10_ac3_get_not_found_404`, `test_req_10_ac4_list_forbidden_non_admin_403`, `test_req_10_ac4_list_unauthenticated_401`, `test_req_10_ac5_list_reflects_latest_estado`, `test_req_10_forbidden_before_not_found`.
- **Criterio de Aceptación:** Todos pasan; auditoría registra cada transición; eliminación retira contenido.
- **Dependencias:** TASK-11

### TASK-13: Tests frontend Vitest de Setup, Login y Registro
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04
- **Archivo:** `src/frontend/src/views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/__tests__/auth.test.tsx`
- **Capa:** tests
- **Descripción:** Con Vitest + Testing Library y `apiRequest` mockeado: `test_ui_req_01_setup_flow` (formulario crea admin, mensaje completed, 422 lista campos), `test_ui_req_02_register_flow` (éxito pendiente, 409 duplicado, 422 campos), `test_ui_req_03_login_flow` (redirección por rol, mensajes de error), `test_ui_req_04_logout_flow` (logout redirige a `/login` con "Sesión cerrada").
- **Criterio de Aceptación:** Tests pasan; selectores `data-testid` usados.
- **Dependencias:** TASK-09

### TASK-14: Tests frontend Vitest de Perfil, Espacio y Admin Cuentas
- **Requisito Satisfecho:** REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/frontend/src/views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/__tests__/admin.test.tsx`
- **Capa:** tests
- **Descripción:** `test_ui_req_05_flow_approved_access`, `test_ui_req_05_flow_blocked_message`, `test_ui_req_06_flow_update_profile`, `test_ui_req_06_flow_validation_errors`, `test_ui_req_07_flow_approve_pending`, `test_ui_req_07_flow_approve_conflict_error`, `test_ui_req_08_flow_cancel_account`, `test_ui_req_08_flow_cancelled_login_error`, `test_ui_req_09_delete_flow`, `test_ui_req_09_delete_conflict_message`, `test_ui_req_10_list_flow`, `test_ui_req_10_not_found_message`.
- **Criterio de Aceptación:** Tests pasan; mensajes de error/éxito por `data-testid`.
- **Dependencias:** TASK-13

### TASK-15: Verificación de build y typecheck
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/frontend/package.json` (scripts) y verificación global
- **Capa:** tests
- **Descripción:** Ejecutar `tsc --noEmit` y `bun run build` en `src/frontend`; `pytest` en `src/backend`. Sin servidores en background. Confirmar que no existen rutas de compatibilidad prohibidas ni `http://localhost` en el frontend.
- **Criterio de Aceptación:** Typecheck, build y pytest pasan sin errores; grep de `localhost` en `src/frontend/src` vacío.
- **Dependencias:** TASK-12, TASK-14