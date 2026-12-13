# Contrato técnico: conexi_n_de_la_clave_de_deepseek

## REQ-01: Permitir al estudiante registrar su API key de DeepSeek de forma protegida y asociada a su cuenta.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado y aprobado envía API key y el sistema la asocia a su cuenta.
- AC-2: El sistema confirma que la clave quedó registrada.
- AC-3: La clave se almacena protegida y nunca se muestra completa en pantalla.
- AC-4: Campo vacío rechaza el registro indicando que la clave es obligatoria.
- AC-5: Usuario no autenticado no puede registrar API key.
- AC-6: Cuenta pendiente no puede registrar API key.
- AC-7: Cuenta cancelada no puede registrar API key.
- AC-8: Cuenta eliminada no puede registrar API key.
- AC-9: Estudiante no puede registrar API key sobre la cuenta de otro estudiante.
- AC-10: Si ya existe una clave registrada, se impide un segundo registro directo.
- AC-11: Cada API key registrada se asocia a una única cuenta de estudiante aprobado.
### Cobertura UI obligatoria
- Vista (/perfil/deepseek): formulario 'Registrar API key' con input password y botón 'Registrar clave'.
- Vista (/perfil/deepseek): mensaje de éxito 'Clave registrada correctamente' sin mostrar la clave.
- Vista (/perfil/deepseek): botón 'Reemplazar clave' visible cuando ya existe clave.
- Vista (/perfil/deepseek): llama POST /api/conexi_n_de_la_clave_de_deepseek/clave y GET /api/conexi_n_de_la_clave_de_deepseek/estado.
### API
- POST /api/conexi_n_de_la_clave_de_deepseek/clave -> registra clave propia, 201 con estado pendiente_validacion.
- POST /api/conexi_n_de_la_clave_de_deepseek/clave -> 422 si clave vacía.
- POST /api/conexi_n_de_la_clave_de_deepseek/clave -> 401 sin sesión válida.
- POST /api/conexi_n_de_la_clave_de_deepseek/clave -> 403 si cuenta no aprobada.
- POST /api/conexi_n_de_la_clave_de_deepseek/clave -> 409 si ya existe clave registrada.
- POST /api/conexi_n_de_la_clave_de_deepseek/clave -> 403 si intenta registrar para otro user_id.
### Datos
- deepseek_credentials.id PK autoincremental.
- deepseek_credentials.user_id FK users.id único, no nulo.
- deepseek_credentials.encrypted_key no nulo, cifrado en reposo.
- deepseek_credentials.key_fingerprint no nulo, últimos 4 caracteres visibles.
- deepseek_credentials.status en {'pendiente_validacion','activa','invalida'}, default 'pendiente_validacion'.
- deepseek_credentials.created_at, updated_at no nulos.
- deepseek_credentials.revoked_at nullable.
### Seguridad
- Requiere sesión válida y cuenta aprobada/activa.
- Solo el titular puede registrar su clave; user_id se toma de la sesión.
- Clave cifrada en backend; nunca se devuelve completa en respuestas.
- Prohibido aceptar user_id del cliente para autorización.
### Estados
- no_configurada -> registrar_clave -> pendiente_validacion
- pendiente_validacion -> registrar_clave -> 409
### Tests obligatorios
- test_req_01_ac1_register_key_positive
- test_req_01_ac3_key_not_returned_plain
- test_req_01_ac4_empty_key_422
- test_req_01_ac5_unauthenticated_401
- test_req_01_ac6_pending_account_403
- test_req_01_ac7_cancelled_account_403
- test_req_01_ac8_deleted_account_403
- test_req_01_ac9_foreign_user_403
- test_req_01_ac10_duplicate_register_409
- test_req_01_ac11_unique_user_key_invariant
- test_ui_req_01_register_flow
### Casos de error
- clave vacía: 422 con detalle 'La clave es obligatoria'
- sin sesión: 401
- cuenta pendiente/cancelada/eliminada: 403
- clave ya registrada: 409 con detalle 'Ya existe una clave registrada; use el reemplazo'
- intento sobre otra cuenta: 403 sin mutación

## REQ-02: Permitir al estudiante validar su API key contra DeepSeek y reflejar el resultado en el estado de la conexión.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado solicita validar su clave y el sistema verifica contra DeepSeek.
- AC-2: Validación exitosa marca conexión activa y confirma que la clave está lista.
- AC-3: Validación fallida marca conexión inválida e informa que el proveedor no acepta la clave.
- AC-4: Sin clave registrada informa 'no hay clave configurada' y orienta a registrarla.
- AC-5: Error de comunicación con el proveedor informa que no pudo validarse y conserva estado anterior.
- AC-6: Cuenta pendiente no puede validar su clave.
- AC-7: Cuenta cancelada no puede validar su clave.
- AC-8: Cuenta eliminada no puede validar su clave.
- AC-9: El sistema registra el resultado de cada validación en el estado de la conexión.
### Cobertura UI obligatoria
- Vista (/perfil/deepseek): botón 'Validar clave' visible cuando hay clave registrada.
- Vista (/perfil/deepseek): badge de estado 'Activa'/'Inválida'/'Pendiente de validación'.
- Vista (/perfil/deepseek): mensaje de resultado de validación.
- Vista (/perfil/deepseek): llama POST /api/conexi_n_de_la_clave_de_deepseek/validar y GET /api/conexi_n_de_la_clave_de_deepseek/estado.
### API
- POST /api/conexi_n_de_la_clave_de_deepseek/validar -> valida clave propia, 200 con estado resultante.
- POST /api/conexi_n_de_la_clave_de_deepseek/validar -> 404 si no hay clave registrada.
- POST /api/conexi_n_de_la_clave_de_deepseek/validar -> 401 sin sesión válida.
- POST /api/conexi_n_de_la_clave_de_deepseek/validar -> 403 si cuenta no aprobada.
- POST /api/conexi_n_de_la_clave_de_deepseek/validar -> 502 si falla comunicación con proveedor, estado previo conservado.
### Datos
- deepseek_credentials.status actualizado a 'activa' o 'invalida' según resultado.
- deepseek_credentials.last_validated_at no nulo tras validación.
- deepseek_validation_logs.id PK autoincremental.
- deepseek_validation_logs.credential_id FK deepseek_credentials.id no nulo.
- deepseek_validation_logs.result en {'valida','invalida','error_comunicacion'} no nulo.
- deepseek_validation_logs.created_at no nulo.
### Seguridad
- Requiere sesión válida y cuenta aprobada/activa.
- Solo el titular valida su propia clave.
- Clave nunca se expone en logs ni respuestas.
- Llamada al proveedor con timeout y manejo de errores.
### Estados
- pendiente_validacion -> validar_exitosa -> activa
- pendiente_validacion -> validar_fallida -> invalida
- activa -> validar_fallida -> invalida
- invalida -> validar_exitosa -> activa
- cualquiera -> error_comunicacion -> mismo estado
### Tests obligatorios
- test_req_02_ac1_validate_positive
- test_req_02_ac2_success_marks_active
- test_req_02_ac3_invalid_marks_invalid
- test_req_02_ac4_no_key_404
- test_req_02_ac5_provider_error_preserves_state
- test_req_02_ac6_pending_account_403
- test_req_02_ac7_cancelled_account_403
- test_req_02_ac8_deleted_account_403
- test_req_02_ac9_validation_log_persisted
- test_ui_req_02_validate_flow
### Casos de error
- sin clave registrada: 404 con detalle 'No hay clave configurada'
- sin sesión: 401
- cuenta pendiente/cancelada/eliminada: 403
- fallo de comunicación con proveedor: 502 y estado previo conservado

## REQ-03: Permitir al estudiante consultar el estado de su conexión con DeepSeek y recibir orientación para corregirla.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado consulta y ve estado activa, inválida o no configurada.
- AC-2: Estado inválida muestra orientación para reemplazar o validar nuevamente la clave.
- AC-3: Estado no configurada muestra orientación para registrar una API key.
- AC-4: Usuario no autenticado no puede consultar el estado.
- AC-5: Estudiante no puede consultar el estado de otra cuenta.
- AC-6: La consulta refleja el estado más reciente de la conexión del titular.
### Cobertura UI obligatoria
- Vista (/perfil/deepseek): panel 'Estado de la conexión' con badge y texto de orientación.
- Vista (/perfil/deepseek): llama GET /api/conexi_n_de_la_clave_de_deepseek/estado.
- Vista (/perfil/deepseek): muestra fingerprint de la clave (últimos 4) sin revelar la completa.
### API
- GET /api/conexi_n_de_la_clave_de_deepseek/estado -> estado propio, 200 con status y orientación.
- GET /api/conexi_n_de_la_clave_de_deepseek/estado -> 401 sin sesión válida.
- GET /api/conexi_n_de_la_clave_de_deepseek/estado -> 403 si intenta consultar otro user_id.
### Datos
- Respuesta incluye status, key_fingerprint, last_validated_at y mensaje de orientación.
- Estado 'no_configurada' cuando no existe fila para el usuario.
- Nunca incluir clave cifrada ni completa en la respuesta.
### Seguridad
- Requiere sesión válida.
- Solo el titular consulta su estado; user_id de la sesión.
- Prohibido aceptar user_id del cliente para autorización.
### Estados
- no_configurada -> consultar -> no_configurada
- pendiente_validacion -> consultar -> pendiente_validacion
- activa -> consultar -> activa
- invalida -> consultar -> invalida
### Tests obligatorios
- test_req_03_ac1_get_status_positive
- test_req_03_ac2_invalid_shows_guidance
- test_req_03_ac3_not_configured_shows_guidance
- test_req_03_ac4_unauthenticated_401
- test_req_03_ac5_foreign_user_403
- test_req_03_ac6_latest_state_reflected
- test_ui_req_03_status_panel_flow
### Casos de error
- sin sesión: 401
- consulta de otra cuenta: 403 sin revelar existencia

## REQ-04: Permitir al estudiante reemplazar su API key de DeepSeek manteniendo una única clave vigente por cuenta.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado envía nueva clave y el sistema sustituye la anterior.
- AC-2: El sistema confirma el reemplazo.
- AC-3: La nueva clave se almacena protegida y no se muestra completa.
- AC-4: Tras el reemplazo la conexión queda pendiente de validación.
- AC-5: Campo vacío rechaza el reemplazo indicando que la clave es obligatoria.
- AC-6: Sin clave registrada informa 'no hay clave configurada' y orienta a registrarla.
- AC-7: Estudiante no puede reemplazar la clave de otra cuenta.
- AC-8: Cuenta pendiente no puede reemplazar su clave.
- AC-9: Cuenta cancelada no puede reemplazar su clave.
- AC-10: Cuenta eliminada no puede reemplazar su clave.
- AC-11: Se conserva una única clave vigente por cuenta tras cada reemplazo.
### Cobertura UI obligatoria
- Vista (/perfil/deepseek): formulario 'Reemplazar API key' con input password y botón 'Reemplazar clave'.
- Vista (/perfil/deepseek): mensaje de éxito 'Clave reemplazada; valide la nueva clave'.
- Vista (/perfil/deepseek): llama PUT /api/conexi_n_de_la_clave_de_deepseek/clave y GET /api/conexi_n_de_la_clave_de_deepseek/estado.
### API
- PUT /api/conexi_n_de_la_clave_de_deepseek/clave -> reemplaza clave propia, 200 con estado pendiente_validacion.
- PUT /api/conexi_n_de_la_clave_de_deepseek/clave -> 422 si clave vacía.
- PUT /api/conexi_n_de_la_clave_de_deepseek/clave -> 404 si no hay clave registrada.
- PUT /api/conexi_n_de_la_clave_de_deepseek/clave -> 401 sin sesión válida.
- PUT /api/conexi_n_de_la_clave_de_deepseek/clave -> 403 si cuenta no aprobada.
- PUT /api/conexi_n_de_la_clave_de_deepseek/clave -> 403 si intenta reemplazar para otro user_id.
### Datos
- Reemplazo actualiza encrypted_key, key_fingerprint y updated_at.
- Reemplazo reinicia status a 'pendiente_validacion' y limpia last_validated_at.
- Se mantiene una sola fila por user_id (unique constraint).
### Seguridad
- Requiere sesión válida y cuenta aprobada/activa.
- Solo el titular reemplaza su clave; user_id de la sesión.
- Clave cifrada en backend; nunca se devuelve completa.
### Estados
- activa -> reemplazar -> pendiente_validacion
- invalida -> reemplazar -> pendiente_validacion
- pendiente_validacion -> reemplazar -> pendiente_validacion
- no_configurada -> reemplazar -> 404
### Tests obligatorios
- test_req_04_ac1_replace_positive
- test_req_04_ac3_key_not_returned_plain
- test_req_04_ac4_status_pending_after_replace
- test_req_04_ac5_empty_key_422
- test_req_04_ac6_no_key_404
- test_req_04_ac7_foreign_user_403
- test_req_04_ac8_pending_account_403
- test_req_04_ac9_cancelled_account_403
- test_req_04_ac10_deleted_account_403
- test_req_04_ac11_single_key_invariant
- test_ui_req_04_replace_flow
### Casos de error
- clave vacía: 422 con detalle 'La clave es obligatoria'
- sin clave registrada: 404 con detalle 'No hay clave configurada'
- sin sesión: 401
- cuenta pendiente/cancelada/eliminada: 403
- intento sobre otra cuenta: 403 sin mutación

## REQ-05: Permitir al estudiante revocar su API key de DeepSeek para dejar de usarla de inmediato.
### Criterios de aceptación (obligatorios)
- Estudiante aprobado revoca su clave y el sistema la elimina.
- Tras revocar, la conexión queda en estado no configurada.
- El sistema confirma al estudiante que la clave fue revocada.
- Revocar sin clave registrada informa que no hay clave configurada.
- Estudiante no puede revocar la clave de otra cuenta.
- Cuenta pendiente no puede revocar su clave.
- Cuenta cancelada no puede revocar su clave.
- Cuenta eliminada no puede revocar su clave.
- Tras la revocación ninguna función de IA usa la clave revocada.
### Cobertura UI obligatoria
- Vista (/perfil): botón 'Revocar clave' con data-testid=revoke-key-button consume DELETE /api/conexi_n_de_la_clave_de_deepseek/clave
- Vista (/perfil): mensaje de confirmación data-testid=revoke-success tras 204
- Vista (/perfil): estado no configurada data-testid=key-status muestra 'No configurada' tras revocar
- Vista (/perfil): error data-testid=revoke-error cuando 404/403/401
### API
- DELETE /api/conexi_n_de_la_clave_de_deepseek/clave -> elimina clave del titular, 204 sin body
- DELETE /api/conexi_n_de_la_clave_de_deepseek/clave -> 404 si no hay clave configurada
- DELETE /api/conexi_n_de_la_clave_de_deepseek/clave -> 403 si cuenta no aprobada
- DELETE /api/conexi_n_de_la_clave_de_deepseek/clave -> 401 sin sesión válida
- GET /api/conexi_n_de_la_clave_de_deepseek/clave -> 200 estado {configured:false} tras revocar
### Datos
- deepseek_keys.id PK autoincremental.
- deepseek_keys.owner_user_id FK users.id único no nulo.
- deepseek_keys.encrypted_key no nulo, cifrado en reposo.
- deepseek_keys.key_fingerprint no nulo, últimos 4 caracteres.
- deepseek_keys.status en {'active','invalid'} no nulo.
- deepseek_keys.revoked_at nullable; set al revocar.
- Revocación elimina fila o marca revoked_at; IA ignora claves revocadas.
### Seguridad
- Sesión válida obligatoria; 401 antes de lookup.
- Solo titular revoca su clave; 403 antes de 404.
- Cuenta debe estar aprobada y activa; 403 si pendiente/cancelada/eliminada.
- Clave nunca se devuelve completa en respuestas ni logs.
- Autorización en backend; nunca confiar en headers o localStorage.
### Estados
- configured -> DELETE clave -> not_configured
- not_configured -> DELETE clave -> 404 sin cambio
- pending/cancelled/deleted -> DELETE clave -> 403 sin cambio
### Tests obligatorios
- test_req_05_ac1_revoke_own_key_204
- test_req_05_ac2_status_not_configured_after_revoke
- test_req_05_ac3_confirmation_message
- test_req_05_ac4_revoke_without_key_404
- test_req_05_ac5_revoke_foreign_key_403
- test_req_05_ac6_pending_account_revoke_403
- test_req_05_ac7_cancelled_account_revoke_403
- test_req_05_ac8_deleted_account_revoke_403
- test_req_05_ac9_ai_ignores_revoked_key
- test_req_05_unauthorized_401_no_mutation
- test_ui_req_05_revoke_flow
### Casos de error
- Sin sesión válida: 401 sin mutación
- Cuenta pendiente: 403 sin mutación
- Cuenta cancelada: 403 sin mutación
- Cuenta eliminada: 403 sin mutación
- Intento revocar clave de otra cuenta: 403 sin mutación
- Sin clave configurada: 404 sin mutación

## REQ-06: Permitir al estudiante consultar el consumo de su API key para controlar su gasto directo.
### Criterios de aceptación (obligatorios)
- Estudiante aprobado consulta consumo de su propia clave.
- Sin clave configurada informa que no hay consumo y orienta a registrar.
- Usuario no autenticado no puede consultar consumo.
- Estudiante no puede consultar consumo de otra cuenta.
- Fallo de comunicación con proveedor informa que no pudo consultarse.
- Consumo se muestra solo al titular sin exponer la clave completa.
### Cobertura UI obligatoria
- Vista (/perfil): panel data-testid=consumption-panel consume GET /api/conexi_n_de_la_clave_de_deepseek/consumo
- Vista (/perfil): tabla data-testid=consumption-table muestra tokens y costo
- Vista (/perfil): empty state data-testid=consumption-empty con enlace a registrar clave
- Vista (/perfil): error data-testid=consumption-error cuando 502 proveedor
### API
- GET /api/conexi_n_de_la_clave_de_deepseek/consumo -> 200 {tokens_used, cost_usd, period, key_fingerprint}
- GET /api/conexi_n_de_la_clave_de_deepseek/consumo -> 404 si no hay clave configurada
- GET /api/conexi_n_de_la_clave_de_deepseek/consumo -> 401 sin sesión válida
- GET /api/conexi_n_de_la_clave_de_deepseek/consumo -> 403 si cuenta no aprobada o clave ajena
- GET /api/conexi_n_de_la_clave_de_deepseek/consumo -> 502 si proveedor no responde
### Datos
- deepseek_consumption.id PK autoincremental.
- deepseek_consumption.owner_user_id FK users.id no nulo.
- deepseek_consumption.tokens_used entero no nulo default 0.
- deepseek_consumption.cost_usd numérico no nulo default 0.
- deepseek_consumption.period texto no nulo.
- Respuesta incluye solo key_fingerprint, nunca clave completa.
### Seguridad
- Sesión válida obligatoria; 401 antes de lookup.
- Solo titular consulta su consumo; 403 antes de 404.
- Cuenta debe estar aprobada y activa; 403 si pendiente/cancelada/eliminada.
- Clave completa nunca se expone en respuesta ni logs.
- API key del proveedor solo en backend env; nunca en frontend.
### Estados
- configured -> GET consumo -> 200 con datos
- not_configured -> GET consumo -> 404 orientación
- provider_error -> GET consumo -> 502 sin mutación
### Tests obligatorios
- test_req_06_ac1_own_consumption_200
- test_req_06_ac2_no_key_404_guidance
- test_req_06_ac3_unauthenticated_401
- test_req_06_ac4_foreign_consumption_403
- test_req_06_ac5_provider_failure_502
- test_req_06_ac6_no_full_key_exposed
- test_req_06_pending_account_403
- test_req_06_cancelled_account_403
- test_req_06_deleted_account_403
- test_ui_req_06_consumption_flow
- test_ui_req_06_empty_state_flow
### Casos de error
- Sin sesión válida: 401 sin datos
- Cuenta pendiente: 403 sin datos
- Cuenta cancelada: 403 sin datos
- Cuenta eliminada: 403 sin datos
- Consulta consumo de otra cuenta: 403 sin datos
- Sin clave configurada: 404 con orientación
- Proveedor no responde: 502 mensaje de error

## Contrato de calidad
- Perfil: high
- UI: sí
- API: sí
- Base de datos: sí
- Autenticación/autorización: sí
- Auditoría: sí
- TypeScript estricto: sí
- Tests de componentes: sí
- Tests de integración backend: sí
- Seguridad backend: sí (autoridad: backend)
- E2E: sí (setup-and-login, register-and-validate-deepseek-key, replace-and-revoke-deepseek-key)

## Interfaz y flujos E2E
- Rutas UI: /perfil/clave-deepseek
- Flujo `setup-and-login` (REQ-01):
  - goto (path=/setup)
  - fill (label=Correo electrónico, value=admin@example.com)
  - fill (label=Contraseña, value=Admin12345)
  - fill (label=Nombre completo, value=Administrador Principal)
  - click (role=button, name=Crear administrador)
  - expect_url (value=/admin/cuentas)
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout, method=POST)
  - goto (path=/registro)
  - fill (label=Correo electrónico, value=estudiante@example.com)
  - fill (label=Contraseña, value=Estudiante12345)
  - fill (label=Nombre completo, value=Estudiante de Prueba)
  - click (role=button, name=Solicitar acceso)
  - expect_text (value=pendiente)
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/login, method=POST, body={"email": "admin@example.com", "password": "Admin12345"})
  - goto (path=/admin/cuentas)
  - click (role=button, name=Aprobar)
  - expect_text (value=aprobada)
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout, method=POST)
  - goto (path=/login)
  - fill (label=Correo electrónico, value=estudiante@example.com)
  - fill (label=Contraseña, value=Estudiante12345)
  - click (role=button, name=Iniciar sesión)
  - expect_url (value=/espacio)
- Flujo `register-and-validate-deepseek-key` (REQ-01):
  - goto (path=/perfil/clave-deepseek)
  - expect_text (value=No configurada)
  - fill (label=API key de DeepSeek, value=sk-deepseek-e2e-1234567890abcdef)
  - click (role=button, name=Registrar clave)
  - expect_text (value=registrada)
  - expect_text (value=••••)
  - click (role=button, name=Validar clave)
  - expect_text (value=activa)
  - click (role=button, name=Consultar consumo)
  - expect_visible (testId=consumo-panel)
- Flujo `replace-and-revoke-deepseek-key` (REQ-04):
  - goto (path=/perfil/clave-deepseek)
  - fill (label=Nueva API key de DeepSeek, value=sk-deepseek-e2e-abcdef0987654321)
  - click (role=button, name=Reemplazar clave)
  - expect_text (value=pendiente de validación)
  - click (role=button, name=Validar clave)
  - expect_text (value=activa)
  - click (role=button, name=Revocar clave)
  - expect_text (value=revocada)
  - expect_text (value=No configurada)

## Reglas transversales
- Sesión firmada validada en backend; nunca autorización en cliente
- Toda operación de clave exige cuenta autenticada y aprobada
- Clave almacenada cifrada; nunca se devuelve completa
- Una única clave vigente por cuenta de estudiante
- Registro de auditoría de registro, validación, reemplazo y revocación
- Persistencia PostgreSQL con migraciones Alembic
