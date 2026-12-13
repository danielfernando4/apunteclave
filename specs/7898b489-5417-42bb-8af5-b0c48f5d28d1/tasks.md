# Plan de Tareas: Materias y Apuntes de Estudio

## Fase 1: Infraestructura Base, Configuración y Modelos de Datos

### TASK-01: Modelos SQLAlchemy de Materias y Apuntes
- **Requisito Satisfecho:** REQ-01, REQ-04, REQ-08
- **Archivo:** `src/backend/backend/materias_y_apuntes_de_estudio/models.py`
- **Capa:** models
- **Descripción:** Crear `Subject` (`subjects`: id PK, owner_user_id FK `users.id` ON DELETE CASCADE, name no nulo recortado, created_at, updated_at, deleted_at nullable; `UniqueConstraint(owner_user_id, name)`) y `Note` (`notes`: id PK, subject_id FK `subjects.id` ON DELETE CASCADE, owner_user_id FK `users.id` ON DELETE CASCADE, title, content, note_date Date, created_at, updated_at, deleted_at nullable; índice en `(owner_user_id, subject_id)`). Heredar de `backend.database.Base`, tipos portables (`String`, `Text`, `Date`, `DateTime`). Crear `__init__.py` del paquete.
- **Criterio de Aceptación:** `Base.metadata` registra ambas tablas con FKs y constraint único; importables sin error.
- **Dependencias:** Ninguna

### TASK-02: Esquemas Pydantic v2 y Servicio de Autorización
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-04, REQ-05, REQ-07, REQ-08
- **Archivo:** `src/backend/backend/materias_y_apuntes_de_estudio/schemas.py` y `src/backend/backend/materias_y_apuntes_de_estudio/services.py`
- **Capa:** schemas
- **Descripción:** `schemas.py`: `SubjectCreate`/`SubjectUpdate` (name con `min_length=1` tras strip), `SubjectRead`, `NoteCreate`/`NoteUpdate` (title, content no vacíos, note_date), `NoteRead`, `NoteListResponse{items,total}`, `SubjectNotesCount{count}`. `services.py`: helpers `require_approved(user)` (403 si status≠approved), `get_owned_subject(db, user, subject_id)` (403 si existe ajena, 404 si no existe), `get_owned_note(...)` con misma semántica 403-antes-de-404, y `audit_log(action, user_id, entity, entity_id)`.
- **Criterio de Aceptación:** Esquemas validan vacíos con 422; helpers lanzan `HTTPException` con códigos correctos.
- **Dependencias:** TASK-01

## Fase 2: Lógica de Negocio, Esquemas y Endpoints API (Backend)

### TASK-03: Endpoints de Materias (CRUD + conteo)
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-08
- **Archivo:** `src/backend/backend/materias_y_apuntes_de_estudio/routes.py`
- **Capa:** routes
- **Descripción:** Router `APIRouter(prefix="/api/materias_y_apuntes_de_estudio", tags=["materias"])` con dependencia `get_current_user`. `POST /materias` (201, 409 duplicado por owner, 422 vacío, 403 no aprobado, 401 sin sesión); `GET /materias` (200, filtra `owner_user_id` y `deleted_at IS NULL`); `GET /materias/{id}` (403 ajena, 404 inexistente); `PATCH /materias/{id}` (200, 409/422/403/404, actualiza `updated_at`); `DELETE /materias/{id}` (204, borrado lógico de materia y de sus apuntes, 403/404); `GET /materias/{id}/apuntes/count` (200 `{count}`). Mensajes de error en español.
- **Criterio de Aceptación:** Todos los códigos HTTP del contrato REQ-01/02/03/08 responden correctamente vía TestClient.
- **Dependencias:** TASK-02

### TASK-04: Endpoints de Apuntes (CRUD + búsqueda)
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-06, REQ-07, REQ-08
- **Archivo:** `src/backend/backend/materias_y_apuntes_de_estudio/routes.py`
- **Capa:** routes
- **Descripción:** `POST /materias/{id}/apuntes` (201, 422 vacíos, 403 materia ajena, 404 inexistente); `GET /materias/{id}/apuntes` (200 lista); `GET /apuntes` con query `q` y `materia_id` opcionales (búsqueda `ilike` sobre title/content, filtro por owner, 403 si materia_id ajena, `items=[]`/`total=0` sin coincidencias); `GET /apuntes/{id}` (403/404); `PUT /apuntes/{id}` (200, 422, 403, 404, `subject_id` inmutable, actualiza `updated_at`); `DELETE /apuntes/{id}` (204 borrado lógico). Registrar router en `main.py` una sola vez; preservar `/health` y CORS.
- **Criterio de Aceptación:** Contratos REQ-04..07 verificados; `main.py` monta el router con prefijo único.
- **Dependencias:** TASK-03

## Fase 3: Interfaz de Usuario y Componentes Frontend (React)

### TASK-05: Cliente API tipado y tipos del módulo
- **Requisito Satisfecho:** REQ-01, REQ-04, REQ-07, REQ-08
- **Archivo:** `src/frontend/src/views/materias_y_apuntes_de_estudio/moduleApi.ts` y `src/frontend/src/api/types.ts`
- **Capa:** ui
- **Descripción:** Añadir tipos `Subject`, `Note`, `NoteListResponse` a `types.ts`. En `moduleApi.ts` exponer funciones tipadas (`listSubjects`, `createSubject`, `renameSubject`, `deleteSubject`, `countSubjectNotes`, `listNotes`, `createNote`, `updateNote`, `deleteNote`, `searchNotes`) usando exclusivamente `apiRequest` de `@/api/client` con `import.meta.env.VITE_API_URL`. Prohibido `localhost` o puertos fijos.
- **Criterio de Aceptación:** `tsc --noEmit` pasa; ninguna URL hardcodeada.
- **Dependencias:** TASK-04

### TASK-06: Vista de Materias (`/materias`)
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-08
- **Archivo:** `src/frontend/src/views/materias_y_apuntes_de_estudio/MateriasView.tsx`
- **Capa:** ui
- **Descripción:** Formulario "Nueva materia" con `#materia-nombre` y `#btn-crear-materia`; lista `[data-testid=materias-list]`; por materia `[data-testid=btn-renombrar-materia]` (input inline + PATCH) y `[data-testid=btn-eliminar-materia]` que abre `[data-testid=confirmar-eliminar-materia]` mostrando conteo de apuntes vía `countSubjectNotes` antes de confirmar DELETE. Errores en `[data-testid=materia-error]` (422/409/403/404). Enlace a apuntes de cada materia.
- **Criterio de Aceptación:** Crear/renombrar/eliminar materia refleja cambios en la lista; errores visibles en el testid.
- **Dependencias:** TASK-05

### TASK-07: Vista de Apuntes por Materia (`/materias/:materiaId/apuntes`)
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-06
- **Archivo:** `src/frontend/src/views/materias_y_apuntes_de_estudio/ApuntesView.tsx`
- **Capa:** ui
- **Descripción:** Formulario "Nuevo apunte" con `#apunte-titulo`, `#apunte-contenido`, `#apunte-fecha`, `#btn-crear-apunte`; lista `[data-testid=apuntes-list]`. Edición inline con `[data-testid=apunte-edit-submit]` y éxito `[data-testid=apunte-edit-success]`; eliminación con `[data-testid=apunte-delete-confirm]` y éxito `[data-testid=apunte-delete-success]`. Errores en `[data-testid=apunte-error]`.
- **Criterio de Aceptación:** CRUD de apuntes funciona end-to-end contra el backend; testids presentes.
- **Dependencias:** TASK-05

### TASK-08: Vista de Búsqueda de Apuntes (`/apuntes/buscar`)
- **Requisito Satisfecho:** REQ-07, REQ-08
- **Archivo:** `src/frontend/src/views/materias_y_apuntes_de_estudio/BuscarApuntesView.tsx`
- **Capa:** ui
- **Descripción:** Campo `[data-testid=apuntes-search-input]` (debounce) y selector `[data-testid=apuntes-materia-filter]` (materias propias). Lista `[data-testid=apuntes-list]` y estado vacío `[data-testid=apuntes-empty]` cuando `total=0`. Consume `GET /apuntes?q=&materia_id=`.
- **Criterio de Aceptación:** Búsqueda por palabra clave, filtro por materia y combinación devuelven resultados correctos; estado vacío visible.
- **Dependencias:** TASK-05

### TASK-09: Registro de rutas y navegación
- **Requisito Satisfecho:** REQ-01, REQ-04, REQ-07, REQ-08
- **Archivo:** `src/frontend/src/App.tsx` y `src/frontend/src/views/materias_y_apuntes_de_estudio/ProtectedLayout.tsx` (reutilizar `ProtectedLayout` existente)
- **Capa:** ui
- **Descripción:** Registrar `/materias`, `/materias/:materiaId/apuntes`, `/apuntes/buscar` dentro de `ProtectedLayout` (requiere sesión aprobada). Añadir enlaces "Materias" y "Buscar apuntes" en la navegación del layout compartido. No duplicar rutas ni crear wrappers.
- **Criterio de Aceptación:** Rutas accesibles solo autenticado; navegación visible; `tsc --noEmit` y `bun run build` pasan.
- **Dependencias:** TASK-06, TASK-07, TASK-08

## Fase 4: Integración, Verificación y Pruebas Automatizadas

### TASK-10: Tests backend de Materias
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-08
- **Archivo:** `src/backend/tests/test_materias.py`
- **Capa:** tests
- **Descripción:** Con `TestClient` y persistencia real (fixtures de usuarios aprobado/pendiente/cancelado/eliminado y segundo estudiante). Implementar exactamente: `test_req_01_ac1_create_subject_positive`, `test_req_01_ac2_empty_name_rejected`, `test_req_01_ac3_duplicate_name_rejected`, `test_req_01_ac4_pending_account_forbidden`, `test_req_01_ac5_cancelled_account_forbidden`, `test_req_01_ac6_deleted_account_forbidden`, `test_req_01_ac7_subject_isolated_by_owner`, `test_req_01_unauthorized_401`, `test_req_02_ac1_rename_subject_positive`, `test_req_02_ac2_empty_name_rejected`, `test_req_02_ac3_duplicate_name_rejected`, `test_req_02_ac4_foreign_subject_forbidden`, `test_req_02_ac5_pending_account_forbidden`, `test_req_02_ac6_cancelled_account_forbidden`, `test_req_02_ac7_deleted_account_forbidden`, `test_req_02_ac8_notes_preserved_after_rename`, `test_req_02_not_found_404`, `test_req_02_unauthorized_401`, `test_req_03_ac1_delete_subject_cascades_notes`, `test_req_03_ac2_delete_with_notes_requires_confirmation`, `test_req_03_ac3_foreign_subject_forbidden`, `test_req_03_ac4_not_found_404`, `test_req_03_ac5_pending_account_forbidden`, `test_req_03_ac6_cancelled_account_forbidden`, `test_req_03_ac7_deleted_account_forbidden`, `test_req_03_ac8_other_accounts_unaffected`, `test_req_03_unauthorized_401`, `test_req_08_ac5_list_only_own_content`, `test_req_08_ac6_read_foreign_materia_forbidden`, `test_req_08_ac7_update_foreign_content_forbidden`, `test_req_08_ac8_delete_foreign_content_forbidden`, `test_req_08_ac9_account_deletion_cascades_content`, `test_req_08_ac10_membership_checked_before_lookup`.
- **Criterio de Aceptación:** Todos los tests pasan; cada uno verifica status + estado persistido.
- **Dependencias:** TASK-04

### TASK-11: Tests backend de Apuntes y Búsqueda
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-06, REQ-07, REQ-08
- **Archivo:** `src/backend/tests/test_apuntes.py`
- **Capa:** tests
- **Descripción:** Implementar exactamente: `test_req_04_ac1_create_note_positive`, `test_req_04_ac2_empty_title_rejected`, `test_req_04_ac3_empty_content_rejected`, `test_req_04_ac4_foreign_subject_forbidden`, `test_req_04_ac5_subject_not_found_404`, `test_req_04_ac6_pending_account_forbidden`, `test_req_04_ac7_cancelled_account_forbidden`, `test_req_04_ac8_deleted_account_forbidden`, `test_req_04_ac9_note_persisted_with_date`, `test_req_04_unauthorized_401`, `test_req_05_ac1_edit_own_apunte_success`, `test_req_05_ac2_empty_titulo_rejected`, `test_req_05_ac3_empty_contenido_rejected`, `test_req_05_ac4_edit_foreign_apunte_forbidden`, `test_req_05_ac5_edit_missing_apunte_not_found`, `test_req_05_ac6_pending_account_forbidden`, `test_req_05_ac7_cancelled_account_forbidden`, `test_req_05_ac8_deleted_account_forbidden`, `test_req_05_ac9_materia_id_preserved`, `test_req_05_unauthenticated_401`, `test_req_06_ac1_delete_own_apunte_success`, `test_req_06_ac2_delete_foreign_apunte_forbidden`, `test_req_06_ac3_delete_missing_apunte_not_found`, `test_req_06_ac4_pending_account_forbidden`, `test_req_06_ac5_cancelled_account_forbidden`, `test_req_06_ac6_deleted_account_forbidden`, `test_req_06_ac7_other_apuntes_untouched`, `test_req_06_ac8_other_accounts_untouched`, `test_req_06_unauthenticated_401`, `test_req_07_ac1_search_by_keyword`, `test_req_07_ac2_filter_by_own_materia`, `test_req_07_ac3_combined_filter_and_keyword`, `test_req_07_ac4_no_results_empty`, `test_req_07_ac5_foreign_materia_forbidden`, `test_req_07_ac6_pending_account_forbidden`, `test_req_07_ac7_cancelled_account_forbidden`, `test_req_07_ac8_deleted_account_forbidden`, `test_req_07_ac9_results_scoped_to_owner`, `test_req_07_unauthenticated_401`, `test_req_08_ac1_unauthenticated_forbidden`, `test_req_08_ac2_pending_account_forbidden`, `test_req_08_ac3_cancelled_account_forbidden`, `test_req_08_ac4_deleted_account_forbidden`.
- **Criterio de Aceptación:** Todos pasan; negativos verifican ausencia de efecto persistido.
- **Dependencias:** TASK-04

### TASK-12: Tests frontend de Materias y Apuntes
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06
- **Archivo:** `src/frontend/src/views/materias_y_apuntes_de_estudio/__tests__/materias.test.tsx` y `src/frontend/src/views/materias_y_apuntes_de_estudio/__tests__/apuntes.test.tsx`
- **Capa:** tests
- **Descripción:** Vitest + Testing Library con `apiRequest` mockeado. Implementar `test_ui_req_01_create_subject_flow`, `test_ui_req_02_rename_subject_flow`, `test_ui_req_03_delete_subject_flow` (verifica diálogo de confirmación con conteo), `test_ui_req_04_create_note_flow`, `test_ui_req_05_edit_flow`, `test_ui_req_06_delete_flow`. Usar `fill`/`select`/`check` y testids estables.
- **Criterio de Aceptación:** Tests pasan; flujos cubren éxito y error visible.
- **Dependencias:** TASK-06, TASK-07

### TASK-13: Tests frontend de Búsqueda y Privacidad
- **Requisito Satisfecho:** REQ-07, REQ-08
- **Archivo:** `src/frontend/src/views/materias_y_apuntes_de_estudio/__tests__/busqueda.test.tsx`
- **Capa:** tests
- **Descripción:** Implementar `test_ui_req_07_search_flow` (búsqueda por keyword, filtro por materia, combinación, estado vacío `apuntes-empty`) y `test_ui_req_08_privacy_flow` (usuario no autenticado redirigido a login; cuenta no aprobada ve `AccessDenied`). Mockear `apiRequest`; no usar `localhost`.
- **Criterio de Aceptación:** Tests pasan; guardas de privacidad verificadas.
- **Dependencias:** TASK-08, TASK-09

### TASK-14: Verificación de build y contrato E2E
- **Requisito Satisfecho:** REQ-01, REQ-04, REQ-07, REQ-08
- **Archivo:** `src/frontend/package.json` (scripts) y `.kosmo/e2e/manifest.json` (referencia, no crear en `src/frontend/`)
- **Capa:** tests
- **Descripción:** Ejecutar `tsc --noEmit` y `bun run build`; verificar que los flujos E2E declarados (`setup-and-login`, `materias-crud`, `apuntes-crud-y-busqueda`, `errores-y-privacidad`) tienen testids estables y producen mutaciones reales (excepto `setup-and-login` que puede marcar `read_only` en pasos de consulta). No iniciar servidores en background.
- **Criterio de Aceptación:** Build limpio; testids presentes en todas las vistas; sin procesos en background.
- **Dependencias:** TASK-12, TASK-13