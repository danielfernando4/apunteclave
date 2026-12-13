# Plan de Tareas: Generación de Material de Repaso con IA

## Phase 1: Base Infrastructure, Configuration, and Data Models

### TASK-01: Modelos SQLAlchemy del material de repaso
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-10
- **Archivo:** `src/backend/backend/generaci_n_de_material_de_repaso_con_ia/models.py`
- **Capa:** models
- **Descripción:** Definir `ReviewMaterial` (`review_materials`: id PK, owner_user_id FK users.id, subject_id FK subjects.id, kind Enum{'guia','conceptos','cuestionario','tarjetas'}, status Enum{'en_revision','guardado'} default 'en_revision', payload JSON, source_note_ids JSON, created_at, updated_at, saved_at nullable, deleted_at nullable) y `ReviewMaterialSource` (`review_material_sources`: material_id FK, note_id FK, PK compuesta) y `ReviewMaterialAnswer` (`review_material_answers`: id PK, material_id FK, question_index, answer_text, created_at). Heredar de `backend.database.Base`, tipos portables (JSON, DateTime, Integer, String), índices en owner_user_id y status.
- **Criterio de Aceptación:** `python -c "from backend.generaci_n_de_material_de_repaso_con_ia.models import ReviewMaterial, ReviewMaterialSource, ReviewMaterialAnswer"` importa sin error y las tablas aparecen en `Base.metadata.tables`.
- **Dependencias:** Ninguna

### TASK-02: Registro del módulo y utilidades de auditoría
- **Requisito Satisfecho:** REQ-09, REQ-11
- **Archivo:** `src/backend/backend/generaci_n_de_material_de_repaso_con_ia/__init__.py`
- **Capa:** utils
- **Descripción:** Crear `__init__.py` vacío que exponga el paquete. Añadir helper `sanitize_error_message(msg: str, api_key: str | None) -> str` que elimine cualquier aparición de la clave (o fragmentos de ≥6 chars) del mensaje antes de devolverlo en `detail`. No persistir la clave en ninguna tabla del módulo.
- **Criterio de Aceptación:** `sanitize_error_message("fallo con sk-abc123xyz", "sk-abc123xyz")` no contiene la subcadena de la clave.
- **Dependencias:** TASK-01

## Phase 2: Business Logic, Schemas, and API Endpoints (Backend)

### TASK-03: Esquemas Pydantic v2 del módulo
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-10
- **Archivo:** `src/backend/backend/generaci_n_de_material_de_repaso_con_ia/schemas.py`
- **Capa:** schemas
- **Descripción:** Definir `GenerateRequest` (note_ids: list[int] min_length=1, kind: Literal['guia','conceptos','cuestionario','tarjetas']), `MaterialOut` (id, kind, status, subject_id, source_note_ids, payload, created_at, saved_at), `MaterialListOut`, `SaveMaterialRequest` (material_id, subject_id, source_note_ids), `AnswerRequest` (question_index: int, answer_text: str), `AnswerOut`, `AvailableNoteOut` (id, subject_id, title, content_length). Todos con `model_config = ConfigDict(from_attributes=True)`. Nunca incluir campos de API key.
- **Criterio de Aceptación:** `GenerateRequest(note_ids=[], kind='guia')` lanza `ValidationError`; `MaterialOut` no declara ningún campo `api_key`/`key`.
- **Dependencias:** TASK-01

### TASK-04: Servicio de generación con DeepSeek (cliente inyectable)
- **Requisito Satisfecho:** REQ-02, REQ-03, REQ-04, REQ-05, REQ-09, REQ-11
- **Archivo:** `src/backend/backend/generaci_n_de_material_de_repaso_con_ia/services.py`
- **Capa:** utils
- **Descripción:** Implementar `DeepSeekClient` (httpx con timeout 30s, método `generate(kind, text, api_key) -> dict`) y `MaterialService` con: `resolve_notes(db, user, note_ids)` (valida pertenencia → 403 si ajeno, 404 si inexistente, 422 si vacío), `aggregate_text(notes)` (mínimo 200 chars → 422 `"El contenido no es suficiente..."`), `load_credential(db, user)` (409 `"No hay clave de DeepSeek configurada..."` si falta o status != 'valida'), `generate(db, user, kind, note_ids)` que descifra la clave vía `conexi_n_de_la_clave_de_deepseek.services`, llama al cliente, mapea `httpx.HTTPError`→502 `"La generación no pudo realizarse, reintente"`, `401/403` del proveedor→422 `"La clave no es aceptada por el proveedor"`, y persiste `ReviewMaterial` con status `en_revision` + `ReviewMaterialSource`. Todos los `detail` pasan por `sanitize_error_message`.
- **Criterio de Aceptación:** Con cliente fake que devuelve payload, `generate` crea fila `en_revision`; con cliente que lanza `httpx.ConnectError` devuelve 502 y no crea fila.
- **Dependencias:** TASK-02, TASK-03

### TASK-05: Router FastAPI con endpoints de generación y tarjetas
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-09, REQ-11
- **Archivo:** `src/backend/backend/generaci_n_de_material_de_repaso_con_ia/routes.py`
- **Capa:** routes
- **Descripción:** `APIRouter(prefix="/api/generaci_n_de_material_de_repaso_con_ia", tags=["repaso-ia"])` con dependencia `get_current_user` + guard `require_approved` (403 si status != 'aprobada'). Endpoints: `GET /apuntes-disponibles` (200, solo apuntes propios), `POST /generar` (201, body `GenerateRequest`, delega a `MaterialService.generate`), `POST /tarjetas` (201, atajo kind='tarjetas'), `GET /tarjetas` (200, lista material kind='tarjetas' propio). Códigos: 401 sin sesión, 403 cuenta no aprobada / apunte ajeno, 404 apunte inexistente, 409 sin clave, 422 validación/texto insuficiente/clave inválida, 502 fallo proveedor.
- **Criterio de Aceptación:** `POST /generar` con `note_ids=[]` → 422; con apunte ajeno → 403; con clave ausente → 409; con cliente fake OK → 201 con `payload`.
- **Dependencias:** TASK-04

### TASK-06: Router — revisión, guardado, listado y eliminación
- **Requisito Satisfecho:** REQ-06, REQ-07, REQ-08, REQ-10
- **Archivo:** `src/backend/backend/generaci_n_de_material_de_repaso_con_ia/routes.py`
- **Capa:** routes
- **Descripción:** Añadir al mismo router: `GET /material/{id}` (200 propio, 403 ajeno antes de 404, 404 inexistente), `DELETE /material/{id}` (204 descarta en_revision o elimina guardado con `deleted_at`, 403/404), `POST /material/{id}/guardar` (200, status→'guardado', `saved_at=now`, 409 si ya guardado), `GET /material` (200 lista guardado propio), `GET /materiales` (200 lista propio), `GET /materiales/{id}` (200/403), `POST /materiales` (201 guarda material revisado vinculado a subject_id y source_note_ids), `DELETE /materiales/{id}` (204/403), `POST /materiales/{id}/respuestas` (201 registra `ReviewMaterialAnswer` sin calificar, 403 material ajeno). Filtro `owner_user_id == user.id` en todas las consultas.
- **Criterio de Aceptación:** `POST /material/{id}/guardar` sobre material ajeno → 403; sobre propio en_revision → 200 con `status='guardado'`; segundo guardado → 409.
- **Dependencias:** TASK-05

### TASK-07: Registro del router en main.py
- **Requisito Satisfecho:** REQ-10
- **Archivo:** `src/backend/backend/main.py`
- **Capa:** routes
- **Descripción:** Importar `router` del módulo y `app.include_router(router)` exactamente una vez. Preservar `GET /health` y `CORSMiddleware`. No duplicar prefijos ni crear wrappers.
- **Criterio de Aceptación:** `GET /api/generaci_n_de_material_de_repaso_con_ia/apuntes-disponibles` sin sesión → 401; `GET /health` → 200.
- **Dependencias:** TASK-06

## Phase 3: User Interface and Frontend Components (React)

### TASK-08: Cliente API tipado del módulo
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10, REQ-11
- **Archivo:** `src/frontend/src/views/generaci_n_de_material_de_repaso_con_ia/moduleApi.ts`
- **Capa:** ui
- **Descripción:** Funciones tipadas usando `apiRequest` de `@/api/client`: `listAvailableNotes()`, `generateMaterial(kind, noteIds)`, `generateCards(noteIds)`, `listCards()`, `getMaterial(id)`, `saveMaterial(id)`, `listSavedMaterials()`, `deleteMaterial(id)`, `submitAnswers(id, answers)`. Tipos `Material`, `MaterialKind`, `GenerationError` con `detail`. Prohibido `http://localhost` o puertos hardcodeados.
- **Criterio de Aceptación:** `tsc --noEmit` pasa; ninguna cadena `localhost` en el archivo.
- **Dependencias:** TASK-07

### TASK-09: Vista de generación y revisión de material
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-09, REQ-11
- **Archivo:** `src/frontend/src/views/generaci_n_de_material_de_repaso_con_ia/GenerarMaterialView.tsx`
- **Capa:** ui
- **Descripción:** Selector de materia (`GET /materias`) y apuntes (`GET /materias/{id}/apuntes`) con checkboxes `data-testid="apunte-checkbox-{id}"`. Botones `btn-generar-guia`, `btn-extraer-conceptos`, `btn-generar-cuestionario`, `btn-generar-tarjetas` (todos `data-testid`). Panel `material-preview`/`tarjetas-preview` con contenido generado. Panel `aviso-generacion` muestra `detail` del backend y enlace a `/perfil/clave-deepseek` cuando 409/422 de clave. Botones `btn-guardar` (POST guardar) y `btn-descartar` (DELETE). Mensaje `material-guardado-ok`. Sin apuntes seleccionados → mensaje visible "Debe seleccionar al menos un apunte". Nunca renderizar la API key.
- **Criterio de Aceptación:** Seleccionar apuntes y pulsar `btn-generar-guia` muestra `material-preview`; sin selección muestra aviso; error 409 muestra `aviso-generacion` con enlace a clave.
- **Dependencias:** TASK-08

### TASK-10: Vista de listado y detalle de material guardado
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-07, REQ-08, REQ-10
- **Archivo:** `src/frontend/src/views/generaci_n_de_material_de_repaso_con_ia/MaterialRepasoView.tsx`
- **Capa:** ui
- **Descripción:** Listado `material-list`/`material-guardado-list`/`tarjetas-list` (GET `/materiales`, `/material`, `/tarjetas`) con solo material propio. Botón `btn-eliminar` por fila (DELETE) y mensaje `material-eliminado-ok`. Vista detalle `material-detalle`/`material-contenido` (GET `/materiales/{id}`) con formulario de respuestas para cuestionarios (`POST /materiales/{id}/respuestas`, sin calificación). Confirmación `confirmacion-generacion` sin clave visible.
- **Criterio de Aceptación:** Listado muestra solo material del usuario; eliminar actualiza lista y muestra `material-eliminado-ok`; detalle de cuestionario permite enviar respuestas.
- **Dependencias:** TASK-08

### TASK-11: Rutas y navegación en App.tsx
- **Requisito Satisfecho:** REQ-10
- **Archivo:** `src/frontend/src/App.tsx`
- **Capa:** ui
- **Descripción:** Registrar rutas protegidas `/material-repaso` (MaterialRepasoView), `/material-repaso/generar` (GenerarMaterialView), `/material-repaso/:materialId` (detalle) dentro de `ProtectedLayout`. Añadir enlace "Material de repaso" en la navegación compartida. No duplicar rutas existentes.
- **Criterio de Aceptación:** Navegar a `/material-repaso/generar` autenticado renderiza el selector; sin sesión redirige a `/login`.
- **Dependencias:** TASK-09, TASK-10

## Phase 4: Integration, Verification, and Automated Tests

### TASK-12: Tests backend de generación y avisos (REQ-01..05, REQ-09, REQ-11)
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-09, REQ-11
- **Archivo:** `src/backend/tests/test_repaso_generacion.py`
- **Capa:** tests
- **Descripción:** Con `TestClient` y SQLite aislado + fixtures de usuario aprobado/pendiente/cancelado/eliminado, materia y apuntes propios/ajenos, y `DeepSeekClient` fake inyectado. Implementar exactamente: `test_req_01_ac1_seleccion_valida_crea_material`, `test_req_01_ac2_solo_apuntes_propios`, `test_req_01_ac3_apunte_ajeno_403`, `test_req_01_ac4_apunte_inexistente_404`, `test_req_01_ac5_sin_apuntes_422`, `test_req_01_ac6_cuenta_pendiente_403`, `test_req_01_ac7_cuenta_cancelada_403`, `test_req_01_ac8_cuenta_eliminada_403`, `test_req_02_ac1_genera_guia_estructurada`, `test_req_02_ac2_revision_antes_guardar`, `test_req_02_ac3_texto_insuficiente_422`, `test_req_02_ac4_clave_invalida_409`, `test_req_02_ac5_fallo_proveedor_502`, `test_req_02_ac6_cuenta_pendiente_403`, `test_req_02_ac7_cuenta_cancelada_403`, `test_req_02_ac8_cuenta_eliminada_403`, `test_req_02_ac9_solo_apuntes_propios`, `test_req_03_ac1_extrae_conceptos_clave`, `test_req_03_ac2_revision_antes_guardar`, `test_req_03_ac3_texto_insuficiente_422`, `test_req_03_ac4_clave_invalida_409`, `test_req_03_ac5_fallo_proveedor_502`, `test_req_03_ac6_cuenta_pendiente_403`, `test_req_03_ac7_cuenta_cancelada_403`, `test_req_03_ac8_cuenta_eliminada_403`, `test_req_03_ac9_solo_apuntes_propios`, `test_req_04_ac1_genera_cuestionario`, `test_req_04_ac2_revision_antes_guardar`, `test_req_04_ac3_responde_sin_calificar`, `test_req_04_ac4_texto_insuficiente_422`, `test_req_04_ac5_clave_invalida_409`, `test_req_04_ac6_fallo_proveedor_502`, `test_req_04_ac7_cuenta_pendiente_403`, `test_req_04_ac8_cuenta_cancelada_403`, `test_req_04_ac9_cuenta_eliminada_403`, `test_req_04_ac10_solo_apuntes_propios`, `test_req_04_respuestas_material_ajeno_403`, `test_req_05_ac1_positive_generate_cards`, `test_req_05_ac2_preview_before_save`, `test_req_05_ac3_list_cards`, `test_req_05_ac4_insufficient_text_422`, `test_req_05_ac5_invalid_key_409`, `test_req_05_ac6_provider_failure_502`, `test_req_05_ac7_pending_account_403`, `test_req_05_ac8_cancelled_account_403`, `test_req_05_ac9_deleted_account_403`, `test_req_05_ac10_foreign_notes_rejected`, `test_req_09_ac1_sin_clave_409_sin_material`, `test_req_09_ac2_clave_invalida_422_sin_material`, `test_req_09_ac3_fallo_proveedor_502_sin_material`, `test_req_09_ac4_texto_insuficiente_422_sin_material`, `test_req_09_ac5_aviso_no_expone_clave`, `test_req_09_ac6_fallo_no_completa_generacion`, `test_req_09_401_sin_sesion`, `test_req_09_403_cuenta_pendiente`, `test_req_11_ac1_generacion_usa_clave_sin_exponerla`, `test_req_11_ac2_confirmacion_sin_clave`, `test_req_11_ac2_material_sin_clave`, `test_req_11_ac3_aviso_clave_invalida_sin_clave`, `test_req_11_ac3_aviso_sin_clave_configurada_sin_clave`, `test_req_11_ac4_respuestas_y_logs_sin_clave`. Cada positivo verifica status + body + fila persistida; cada negativo verifica código + ausencia de fila.
- **Criterio de Aceptación:** `pytest src/backend/tests/test_repaso_generacion.py` pasa en verde.
- **Dependencias:** TASK-07

### TASK-13: Tests backend de revisión, guardado, eliminación y privacidad (REQ-06..08, REQ-10)
- **Requisito Satisfecho:** REQ-06, REQ-07, REQ-08, REQ-10
- **Archivo:** `src/backend/tests/test_repaso_material.py`
- **Capa:** tests
- **Descripción:** Implementar exactamente: `test_req_06_ac1_preview_available`, `test_req_06_ac2_review_persists_until_decision`, `test_req_06_ac3_discard_removes_material`, `test_req_06_ac4_foreign_material_403`, `test_req_06_ac5_pending_account_403`, `test_req_06_ac6_cancelled_account_403`, `test_req_06_ac7_deleted_account_403`, `test_req_06_ac8_owner_only_review`, `test_req_07_ac1_save_material_positive`, `test_req_07_ac2_save_confirmation`, `test_req_07_ac3_foreign_material_403`, `test_req_07_ac4_pending_account_403`, `test_req_07_ac5_cancelled_account_403`, `test_req_07_ac6_deleted_account_403`, `test_req_07_ac7_saved_material_listed`, `test_req_07_ac8_isolation_between_accounts`, `test_req_07_duplicate_save_409`, `test_req_08_ac1_delete_own_material_positive`, `test_req_08_ac2_foreign_material_403`, `test_req_08_ac3_missing_material_404`, `test_req_08_ac4_pending_account_403`, `test_req_08_ac5_cancelled_account_403`, `test_req_08_ac6_deleted_account_403`, `test_req_08_ac7_notes_untouched_after_delete`, `test_req_10_ac1_401_sin_sesion`, `test_req_10_ac2_403_cuenta_pendiente`, `test_req_10_ac2_403_cuenta_cancelada`, `test_req_10_ac2_403_cuenta_eliminada`, `test_req_10_ac3_lista_solo_propio`, `test_req_10_ac4_403_material_ajeno_get`, `test_req_10_ac4_403_material_ajeno_delete`, `test_req_10_ac4_403_guardar_apuntes_ajenos`, `test_req_10_ac5_vinculo_materia_apuntes`, `test_req_10_ac6_404_material_propio_inexistente`. Verificar 403 antes de 404 y que apuntes de origen permanecen intactos tras eliminar material.
- **Criterio de Aceptación:** `pytest src/backend/tests/test_repaso_material.py` pasa en verde.
- **Dependencias:** TASK-07

### TASK-14: Tests frontend de generación, revisión y avisos
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-09, REQ-11
- **Archivo:** `src/frontend/src/views/generaci_n_de_material_de_repaso_con_ia/__tests__/generacion.test.tsx`
- **Capa:** tests
- **Descripción:** Vitest + Testing Library con `apiRequest` mockeado. Implementar: `test_ui_req_01_seleccion_flow`, `test_ui_req_02_guia_flow`, `test_ui_req_03_conceptos_flow`, `test_ui_req_04_cuestionario_flow`, `test_ui_req_05_generate_cards_flow`, `test_ui_req_06_review_discard_flow`, `test_ui_req_09_aviso_sin_clave`, `test_ui_req_09_aviso_clave_invalida`, `test_ui_req_09_aviso_fallo_proveedor`, `test_ui_req_09_aviso_texto_insuficiente`, `test_ui_req_11_confirmacion_sin_clave`, `test_ui_req_11_material_sin_clave`, `test_ui_req_11_aviso_sin_clave`. Usar `data-testid` estables; verificar que ningún texto renderizado contiene la clave.
- **Criterio de Aceptación:** `bun run test` pasa en verde para este archivo.
- **Dependencias:** TASK-09, TASK-11

### TASK-15: Tests frontend de listado, guardado y eliminación
- **Requisito Satisfecho:** REQ-07, REQ-08, REQ-10
- **Archivo:** `src/frontend/src/views/generaci_n_de_material_de_repaso_con_ia/__tests__/material.test.tsx`
- **Capa:** tests
- **Descripción:** Implementar: `test_ui_req_07_save_material_flow`, `test_ui_req_08_delete_material_flow`, `test_ui_req_10_lista_solo_propio`, `test_ui_req_10_guardar_y_eliminar`. Verificar que el listado solo muestra material del usuario, que guardar muestra `material-guardado-ok` y eliminar muestra `material-eliminado-ok`.
- **Criterio de Aceptación:** `bun run test` pasa en verde para este archivo.
- **Dependencias:** TASK-10, TASK-11

### TASK-16: Verificación de build y tipos
- **Requisito Satisfecho:** REQ-10
- **Archivo:** `src/frontend/package.json`
- **Capa:** tests
- **Descripción:** Ejecutar `tsc --noEmit` y `bun run build` en `src/frontend`; corregir errores de tipos. Confirmar que no existen cadenas `localhost` ni puertos hardcodeados en `src/frontend/src/views/generaci_n_de_material_de_repaso_con_ia/`. No iniciar servidores en background.
- **Criterio de Aceptación:** `tsc --noEmit` y `bun run build` terminan con código 0.
- **Dependencias:** TASK-14, TASK-15