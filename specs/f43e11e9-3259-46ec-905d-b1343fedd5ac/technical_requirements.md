# Contrato técnico: acceso_perfil_de_estudio_y_administraci_n_de_cuentas

## REQ-01: Registrar al administrador principal en el primer arranque para habilitar el gobierno de cuentas.
### Criterios de aceptación (obligatorios)
- Sin administrador registrado, el asistente de configuración inicial es el único camino disponible.
- Con datos válidos, se crea la cuenta del administrador marcada como aprobada y activa.
- Si ya existe un administrador, se impide el acceso al asistente e informa configuración completada.
- Campos obligatorios vacíos se rechazan indicando los campos faltantes.
- Sin administrador registrado, se impide el registro de estudiantes y el inicio de sesión.
- Solo puede existir un administrador inicial creado por el asistente.
### Cobertura UI obligatoria
- Vista (/setup): formulario de configuración inicial con nombre, email y contraseña; botón 'Crear administrador' consume POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup
- Vista (/setup): mensaje de error 'La configuración inicial ya fue completada' cuando GET /setup-status devuelve completed=true
- Vista (/setup): lista de campos faltantes bajo el formulario cuando POST /setup responde 422
### API
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup-status -> {completed: bool} 200
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup -> crea admin aprobado/activo, 201
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup -> 409 si ya existe administrador
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup -> 422 si faltan campos obligatorios
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/register -> 409 si no existe administrador
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/login -> 409 si no existe administrador
### Datos
- users.id PK autoincremental.
- users.email único, no nulo, normalizado a minúsculas.
- users.password_hash no nulo (hash seguro).
- users.role en {'admin','student'}, no nulo.
- users.status en {'pending','approved','cancelled','deleted'}, no nulo, default 'pending'.
- users.created_at default now, no nulo.
- Índice único parcial: solo un users.role='admin'.
### Seguridad
- Contraseña mínima 8 caracteres, almacenada con hash seguro.
- Setup solo permitido cuando no existe ningún admin.
- Autorización validada en backend por sesión/token firmado.
- Nunca confiar en roles enviados por cliente.
### Estados
- none -> setup válido -> admin approved/active
- none -> setup con admin existente -> rechazado 409
### Tests obligatorios
- test_req_01_ac1_setup_available_when_no_admin
- test_req_01_ac2_setup_creates_approved_admin
- test_req_01_ac3_setup_blocked_when_admin_exists
- test_req_01_ac4_setup_missing_fields_422
- test_req_01_ac5_register_and_login_blocked_without_admin
- test_req_01_ac6_single_admin_invariant
- test_req_01_weak_password_422
- test_ui_req_01_setup_flow
### Casos de error
- Setup con admin ya existente: 409, sin mutación
- Setup con campos vacíos: 422 con lista de campos faltantes
- Registro de estudiante sin admin: 409, sin crear cuenta
- Login sin admin registrado: 409, sin sesión
- Contraseña menor a 8 caracteres: 422, sin crear admin

## REQ-02: Permitir que el estudiante solicite acceso creando su cuenta en estado pendiente.
### Criterios de aceptación (obligatorios)
- Registro con datos válidos crea cuenta en estado pendiente y confirma recepción.
- Email ya existente se rechaza informando identificador en uso.
- Campos obligatorios vacíos se rechazan indicando los faltantes.
- Cuenta pendiente no accede al espacio personal de estudio.
- Cada cuenta tiene un único identificador de acceso y estado consultable.
### Cobertura UI obligatoria
- Vista (/register): formulario con nombre, email, contraseña, nivel educativo y materias; botón 'Registrarme' consume POST /auth/register
- Vista (/register): mensaje de éxito 'Solicitud recibida, pendiente de aprobación'
- Vista (/register): error 'El identificador ya está en uso' ante 409
- Vista (/register): lista de campos faltantes ante 422
### API
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/register -> crea student pending, 201
- POST /auth/register -> 409 si email duplicado
- POST /auth/register -> 422 si faltan campos o contraseña débil
- POST /auth/register -> 409 si no existe administrador
### Datos
- users.email único, no nulo.
- users.status default 'pending' al registrar estudiante.
- users.role='student' al registrar.
- profiles.user_id FK única a users.id.
- profiles.education_level nullable.
- profiles.interests nullable (texto JSON).
### Seguridad
- Contraseña mínima 8 caracteres con hash seguro.
- Email validado con EmailStr.
- Registro bloqueado si no existe admin.
- Cuenta pendiente no obtiene sesión válida.
### Estados
- none -> register válido -> student pending
- none -> register email duplicado -> rechazado 409
### Tests obligatorios
- test_req_02_ac1_register_creates_pending
- test_req_02_ac2_duplicate_email_409
- test_req_02_ac3_missing_fields_422
- test_req_02_ac4_pending_cannot_access_space
- test_req_02_ac5_unique_identifier_and_status
- test_req_02_weak_password_422
- test_ui_req_02_register_flow
### Casos de error
- Email duplicado: 409, sin crear cuenta
- Campos obligatorios vacíos: 422 con campos faltantes
- Contraseña menor a 8 caracteres: 422, sin crear cuenta
- Registro sin administrador: 409, sin crear cuenta
- Acceso a espacio con cuenta pendiente: 403, sin contenido

## REQ-03: Autenticar usuarios según estado de cuenta para habilitar el acceso correcto.
### Criterios de aceptación (obligatorios)
- Cuenta aprobada con credenciales correctas accede a su espacio personal.
- Credenciales incorrectas se rechazan sin revelar cuál dato falla.
- Cuenta pendiente se rechaza informando que no ha sido aprobada.
- Cuenta cancelada se rechaza informando que no está habilitada.
- Cuenta eliminada se rechaza informando que no está habilitada.
- Administrador con credenciales correctas accede a funciones de gobierno.
- Credenciales se validan contra la cuenta registrada antes de conceder acceso.
### Cobertura UI obligatoria
- Vista (/login): formulario email y contraseña; botón 'Iniciar sesión' consume POST /auth/login
- Vista (/login): redirección a /estudio si rol student aprobado
- Vista (/login): redirección a /admin/cuentas si rol admin
- Vista (/login): mensajes de error 'Credenciales no válidas', 'Cuenta pendiente de aprobación', 'Cuenta no habilitada'
### API
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/login -> 200 con token/sesión si aprobado
- POST /auth/login -> 401 credenciales inválidas
- POST /auth/login -> 403 cuenta pendiente
- POST /auth/login -> 403 cuenta cancelada o eliminada
- POST /auth/login -> 200 admin con rol admin
- POST /auth/login -> 409 si no existe administrador
### Datos
- users.password_hash verificado con función segura.
- users.status determina admisión en login.
- Sesión/token firmado con expiración.
- users.last_login_at nullable actualizado en login exitoso.
### Seguridad
- Mensaje genérico para credenciales inválidas.
- Autorización por rol validada en backend.
- No confiar en localStorage ni cabeceras de rol.
- Token firmado con secreto de entorno.
### Estados
- approved -> login válido -> sesión activa
- pending -> login -> rechazado 403
- cancelled -> login -> rechazado 403
- deleted -> login -> rechazado 403
### Tests obligatorios
- test_req_03_ac1_approved_login_success
- test_req_03_ac2_invalid_credentials_401
- test_req_03_ac3_pending_login_403
- test_req_03_ac4_cancelled_login_403
- test_req_03_ac4_deleted_login_403
- test_req_03_ac5_admin_login_success
- test_req_03_ac6_credentials_validated_before_access
- test_req_03_header_escalation_403
- test_ui_req_03_login_flow
### Casos de error
- Credenciales incorrectas: 401 mensaje genérico, sin sesión
- Cuenta pendiente: 403, sin sesión
- Cuenta cancelada: 403, sin sesión
- Cuenta eliminada: 403, sin sesión
- Login sin administrador: 409, sin sesión
- Cabecera X-Actor-Rol falsificada: 403, sin escalada

## REQ-04: Cerrar sesión de forma segura revocando el acceso al contenido académico.
### Criterios de aceptación (obligatorios)
- Cierre de sesión finaliza la sesión activa y revoca acceso al espacio.
- Tras cerrar sesión no se accede al contenido hasta reautenticarse.
- Función protegida tras logout se rechaza exigiendo nueva autenticación.
- Sesión cerrada no puede reutilizarse para acceder al contenido.
### Cobertura UI obligatoria
- Vista (/estudio y /admin/cuentas): botón 'Cerrar sesión' consume POST /auth/logout
- Vista (/login): redirección tras logout con mensaje 'Sesión cerrada'
- Vista (/estudio): acceso protegido redirige a /login si no hay sesión
### API
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout -> 204 invalida sesión
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/me -> 401 tras logout
- GET /me -> 200 con sesión válida
### Datos
- sessions.id PK, token_hash único no nulo.
- sessions.user_id FK a users.id no nulo.
- sessions.revoked_at nullable; no nulo tras logout.
- sessions.expires_at no nulo.
### Seguridad
- Logout requiere sesión válida; 401 si no autenticado.
- Token revocado no reutilizable.
- Validación de sesión en cada request protegido.
### Estados
- active -> logout -> revoked
- revoked -> request protegido -> 401
### Tests obligatorios
- test_req_04_ac1_logout_revokes_session
- test_req_04_ac2_no_access_after_logout
- test_req_04_ac3_protected_requires_reauth
- test_req_04_ac4_token_reuse_401
- test_req_04_logout_without_session_401
- test_ui_req_04_logout_flow
### Casos de error
- Logout sin sesión: 401, sin mutación
- Reutilizar token tras logout: 401, sin acceso
- Acceso a /me tras logout: 401, sin contenido

## REQ-05: Garantizar que el espacio personal de estudio solo sea accesible para la cuenta autenticada y aprobada de su titular.
### Criterios de aceptación (obligatorios)
- Usuario no autenticado no accede a ningún espacio personal de estudio.
- Cuenta pendiente no accede a su espacio personal de estudio.
- Cuenta cancelada no accede a su espacio personal de estudio.
- Cuenta eliminada no accede a su espacio personal de estudio.
- Estudiante aprobado ve únicamente contenido de su propia cuenta.
- Estudiante autenticado no accede al espacio de otra cuenta.
- Sistema verifica autenticación y estado aprobado antes de conceder acceso.
### Cobertura UI obligatoria
- Vista EspacioEstudio (/espacio): panel con data-testid=espacio-panel consume GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/espacio
- Vista EspacioEstudio: mensaje data-testid=espacio-bloqueado al recibir 401/403
- Vista EspacioEstudio: lista data-testid=espacio-contenido-list muestra solo contenido propio
### API
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/espacio -> 200 contenido propio; 401 sin sesión; 403 cuenta no aprobada
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/espacio/{user_id} -> 200 solo si user_id es el titular; 403 si es otra cuenta
### Datos
- study_spaces.id PK autoincremental
- study_spaces.user_id FK users.id NOT NULL UNIQUE
- study_spaces.created_at NOT NULL default now
- study_space_items.study_space_id FK study_spaces.id NOT NULL
- study_space_items.owner_user_id FK users.id NOT NULL
### Seguridad
- Sesión firmada validada en backend por request
- Estado aprobada obligatorio para acceder al espacio
- Nunca confiar en X-Actor-Id ni localStorage para identidad
- 403 antes de 404 al consultar espacio ajeno
### Estados
- sin_sesion -> GET /espacio -> 401
- pendiente -> GET /espacio -> 403
- cancelada -> GET /espacio -> 403
- eliminada -> GET /espacio -> 403
- aprobada -> GET /espacio -> 200 contenido propio
### Tests obligatorios
- test_req_05_ac1_unauthenticated_denied
- test_req_05_ac2_pending_denied
- test_req_05_ac3_cancelled_denied
- test_req_05_ac4_deleted_denied
- test_req_05_ac5_approved_sees_own_content_only
- test_req_05_ac6_foreign_space_forbidden
- test_req_05_ac7_auth_and_status_checked_before_access
- test_ui_req_05_flow_approved_access
- test_ui_req_05_flow_blocked_message
### Casos de error
- Sin token de sesión: 401 con detail en español
- Cuenta pendiente solicita espacio: 403 sin datos de contenido
- Cuenta cancelada solicita espacio: 403 sin datos de contenido
- Cuenta eliminada solicita espacio: 403 sin datos de contenido
- Estudiante aprobado consulta espacio de otro user_id: 403 sin revelar existencia

## REQ-06: Permitir al estudiante aprobado mantener actualizados su nombre, nivel educativo y materias de interés.
### Criterios de aceptación (obligatorios)
- Estudiante aprobado actualiza nombre, nivel y materias válidos y se confirma.
- Campos obligatorios vacíos rechazan actualización indicando faltantes.
- Estudiante no modifica perfil de otra cuenta.
- Cuenta pendiente no actualiza su perfil.
- Cuenta cancelada no actualiza su perfil.
- Cuenta eliminada no actualiza su perfil.
- Sistema conserva perfil y preferencias asociados a la cuenta autenticada.
### Cobertura UI obligatoria
- Vista Perfil (/perfil): formulario data-testid=perfil-form consume PUT /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/perfil
- Vista Perfil: campos name, education_level, subjects con data-testid
- Vista Perfil: mensaje data-testid=perfil-success al guardar
- Vista Perfil: errores data-testid=perfil-error por campo faltante
### API
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/perfil -> 200 perfil propio; 401 sin sesión; 403 no aprobada
- PUT /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/perfil -> 200 actualizado; 422 campos faltantes; 401 sin sesión; 403 no aprobada
- PUT /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/perfil/{user_id} -> 403 si user_id no es titular
### Datos
- user_profiles.user_id FK users.id PK NOT NULL
- user_profiles.full_name VARCHAR NOT NULL min 1
- user_profiles.education_level VARCHAR NOT NULL min 1
- user_profiles.subjects JSON NOT NULL default []
- user_profiles.updated_at NOT NULL default now
### Seguridad
- Solo titular autenticado y aprobado modifica su perfil
- Validación de campos obligatorios en backend
- Identidad derivada de sesión, no del body
### Estados
- aprobada -> PUT /perfil válido -> 200 perfil actualizado
- pendiente -> PUT /perfil -> 403 sin mutación
- cancelada -> PUT /perfil -> 403 sin mutación
- eliminada -> PUT /perfil -> 403 sin mutación
### Tests obligatorios
- test_req_06_ac1_update_valid_profile
- test_req_06_ac2_missing_required_fields_422
- test_req_06_ac3_foreign_profile_forbidden
- test_req_06_ac4_pending_cannot_update
- test_req_06_ac5_cancelled_cannot_update
- test_req_06_ac6_deleted_cannot_update
- test_req_06_ac7_profile_persisted_per_account
- test_ui_req_06_flow_update_profile
- test_ui_req_06_flow_validation_errors
### Casos de error
- full_name vacío: 422 con detalle de campo faltante
- education_level vacío: 422 con detalle de campo faltante
- subjects ausente: 422 con detalle de campo faltante
- Sin sesión: 401 sin mutación
- Cuenta pendiente: 403 sin mutación
- Cuenta cancelada: 403 sin mutación
- Cuenta eliminada: 403 sin mutación
- Intento modificar perfil ajeno: 403 sin mutación

## REQ-07: Permitir al administrador inicial revisar y aprobar cuentas pendientes para habilitar el acceso estudiantil.
### Criterios de aceptación (obligatorios)
- Administrador consulta cuentas con estado actual visible.
- Aprobación de cuenta pendiente cambia estado a aprobada y habilita acceso.
- Aprobación de cuenta no pendiente se rechaza informando estado no aprobable.
- Cuenta pendiente mantiene bloqueado el acceso a su espacio.
- Sistema registra el cambio de estado al aprobar.
### Cobertura UI obligatoria
- Vista AdminCuentas (/admin/cuentas): tabla data-testid=cuentas-table consume GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas
- Vista AdminCuentas: botón data-testid=btn-aprobar-{id} consume POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id}/aprobar
- Vista AdminCuentas: badge data-testid=estado-{id} muestra estado actual
- Vista AdminCuentas: mensaje data-testid=aprobar-error en 409
### API
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas -> 200 lista con estados; 401 sin sesión; 403 no admin
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id}/aprobar -> 200 aprobada; 409 estado no aprobable; 404 cuenta inexistente; 403 no admin
### Datos
- users.status ENUM pendiente|aprobada|cancelada|eliminada NOT NULL default pendiente
- account_status_history.id PK autoincremental
- account_status_history.user_id FK users.id NOT NULL
- account_status_history.previous_status NOT NULL
- account_status_history.new_status NOT NULL
- account_status_history.changed_at NOT NULL default now
### Seguridad
- Solo rol administrador inicial aprueba cuentas
- Autorización en backend por sesión y rol
- Registro de auditoría obligatorio en cada cambio de estado
### Estados
- pendiente -> aprobar -> aprobada
- aprobada -> aprobar -> 409
- cancelada -> aprobar -> 409
- eliminada -> aprobar -> 409
### Tests obligatorios
- test_req_07_ac1_admin_lists_accounts_with_status
- test_req_07_ac2_approve_pending_enables_access
- test_req_07_ac3_approve_non_pending_409
- test_req_07_ac4_pending_remains_blocked
- test_req_07_ac5_status_change_audited
- test_req_07_approve_nonexistent_404
- test_req_07_student_forbidden_403
- test_ui_req_07_flow_approve_pending
- test_ui_req_07_flow_approve_conflict_error
### Casos de error
- Aprobar cuenta ya aprobada: 409 sin mutación
- Aprobar cuenta cancelada: 409 sin mutación
- Aprobar cuenta eliminada: 409 sin mutación
- Aprobar cuenta inexistente: 404 sin mutación
- Estudiante intenta aprobar: 403 sin mutación
- Sin sesión: 401 sin mutación

## REQ-08: Permitir al administrador inicial cancelar cuentas de estudiante revocando su acceso de inmediato.
### Criterios de aceptación (obligatorios)
- Cancelación cambia estado a cancelada y revoca acceso de inmediato.
- Estudiante cancelado no inicia sesión ni accede a funciones protegidas.
- Cancelar cuenta ya cancelada o eliminada se rechaza informando estado no cancelable.
- Cuenta cancelada mantiene bloqueado el acceso a su espacio.
- Estado cancelada se conserva como historial consultable.
### Cobertura UI obligatoria
- Vista AdminCuentas (/admin/cuentas): botón data-testid=btn-cancelar-{id} consume POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id}/cancelar
- Vista AdminCuentas: mensaje data-testid=cancelar-error en 409
- Vista Login (/login): mensaje data-testid=login-error al rechazar cuenta cancelada
### API
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id}/cancelar -> 200 cancelada; 409 estado no cancelable; 404 inexistente; 403 no admin
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/login -> 401 credenciales inválidas; 403 cuenta no habilitada
### Datos
- users.status cancelada persistido NOT NULL
- account_status_history conserva transiciones previas
- account_status_history.new_status cancelada registrado
### Seguridad
- Solo administrador inicial cancela cuentas
- Revocación efectiva en siguiente request
- Login rechaza cuentas canceladas con 403
### Estados
- pendiente -> cancelar -> cancelada
- aprobada -> cancelar -> cancelada
- cancelada -> cancelar -> 409
- eliminada -> cancelar -> 409
### Tests obligatorios
- test_req_08_ac1_cancel_revokes_access
- test_req_08_ac2_cancelled_login_forbidden
- test_req_08_ac3_cancel_non_cancellable_409
- test_req_08_ac4_cancelled_space_blocked
- test_req_08_ac5_cancelled_status_in_history
- test_req_08_cancel_nonexistent_404
- test_req_08_student_forbidden_403
- test_ui_req_08_flow_cancel_account
- test_ui_req_08_flow_cancelled_login_error
### Casos de error
- Cancelar cuenta ya cancelada: 409 sin mutación
- Cancelar cuenta eliminada: 409 sin mutación
- Cancelar cuenta inexistente: 404 sin mutación
- Estudiante intenta cancelar: 403 sin mutación
- Login de cuenta cancelada: 403 cuenta no habilitada
- Acceso a espacio tras cancelación: 403 sin contenido

## REQ-09: Permitir al administrador inicial eliminar cuentas de estudiante revocando acceso y retirando contenido asociado.
### Criterios de aceptación (obligatorios)
- AC-1: Al eliminar una cuenta de estudiante, su estado cambia a eliminada.
- AC-2: La eliminación revoca de inmediato el acceso del estudiante.
- AC-3: La eliminación retira el contenido asociado a la cuenta.
- AC-4: Estudiante eliminado no puede iniciar sesión; se informa cuenta no habilitada.
- AC-5: Estudiante eliminado no puede acceder a funciones protegidas.
- AC-6: Eliminar una cuenta ya eliminada se rechaza informando que ya fue eliminada.
- AC-7: Mientras esté eliminada, el acceso al espacio personal permanece bloqueado.
- AC-8: El estado eliminada se conserva como historial consultable.
### Cobertura UI obligatoria
- Vista (/admin/cuentas): tabla de cuentas con botón 'Eliminar' por fila que llama DELETE /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id}
- Vista (/admin/cuentas): diálogo de confirmación con data-testid 'confirmar-eliminar' que consume DELETE /admin/cuentas/{id}
- Vista (/admin/cuentas): mensaje de éxito data-testid 'mensaje-eliminada' tras 200
- Vista (/admin/cuentas): mensaje de error data-testid 'error-eliminar' ante 409
### API
- DELETE /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id} -> 200 estado eliminada, contenido retirado
- DELETE /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id} -> 409 si ya eliminada
- DELETE /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id} -> 404 si no existe
- DELETE /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id} -> 403 si no es administrador inicial
- POST /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/login -> 403 cuenta eliminada con detail 'La cuenta no está habilitada'
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/perfil -> 403 cuenta eliminada
### Datos
- cuentas.estado enum: pendiente|aprobada|cancelada|eliminada, not null, default pendiente
- cuentas.eliminada_en timestamp nullable, se setea al eliminar
- cuentas.email unique not null
- contenido_asociado.eliminado_en timestamp nullable, cascade lógico al eliminar cuenta
- cuentas.estado eliminada nunca se borra físicamente (historial)
### Seguridad
- Solo rol administrador_inicial puede DELETE /admin/cuentas/{id}
- Sesión firmada validada en backend por request; 401 sin sesión, 403 rol incorrecto
- Cuenta eliminada: login y endpoints protegidos devuelven 403
- No confiar en headers X-Actor-* ni localStorage para autorización
### Estados
- pendiente -> DELETE admin -> eliminada
- aprobada -> DELETE admin -> eliminada
- cancelada -> DELETE admin -> eliminada
- eliminada -> DELETE admin -> 409 sin cambio
- eliminada -> login -> 403 bloqueado
### Tests obligatorios
- test_req_09_ac1_delete_sets_eliminada
- test_req_09_ac2_delete_revokes_access
- test_req_09_ac3_delete_removes_content
- test_req_09_ac4_login_eliminada_forbidden
- test_req_09_ac5_protected_endpoint_eliminada_forbidden
- test_req_09_ac6_delete_already_eliminada_conflict
- test_req_09_ac7_espacio_bloqueado_eliminada
- test_req_09_ac8_estado_eliminada_persistido
- test_req_09_delete_not_found_404
- test_req_09_delete_forbidden_non_admin_403
- test_req_09_delete_unauthenticated_401
- test_ui_req_09_delete_flow
- test_ui_req_09_delete_conflict_message
### Casos de error
- Cuenta ya eliminada: 409 detail 'La cuenta ya fue eliminada'
- Cuenta inexistente: 404 detail 'La cuenta no fue encontrada'
- Solicitante no administrador inicial: 403 detail 'No autorizado'
- Sin sesión: 401 detail 'No autenticado'
- Login de cuenta eliminada: 403 detail 'La cuenta no está habilitada'
- Acceso a perfil de cuenta eliminada: 403 detail 'La cuenta no está habilitada'

## REQ-10: Permitir al administrador inicial consultar el estado actual de las cuentas de estudiante registradas.
### Criterios de aceptación (obligatorios)
- AC-1: La consulta muestra cada cuenta con su estado actual.
- AC-2: Estados posibles mostrados: pendiente, aprobada, cancelada, eliminada.
- AC-3: Consultar una cuenta inexistente informa que no fue encontrada.
- AC-4: Usuario no autenticado como administrador inicial no puede consultar estados.
- AC-5: La consulta refleja el estado más reciente de cada cuenta.
### Cobertura UI obligatoria
- Vista (/admin/cuentas): tabla data-testid 'cuentas-list' con columnas email, nombre, estado, fecha
- Vista (/admin/cuentas): badge de estado data-testid 'estado-{id}' que consume GET /admin/cuentas
- Vista (/admin/cuentas): detalle data-testid 'cuenta-detalle' que consume GET /admin/cuentas/{id}
- Vista (/admin/cuentas): mensaje data-testid 'error-cuenta-no-encontrada' ante 404
### API
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas -> 200 lista con estado actual
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id} -> 200 detalle con estado
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/{id} -> 404 si no existe
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas -> 403 si no es administrador inicial
- GET /api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas -> 401 sin sesión
### Datos
- cuentas.estado enum not null default pendiente
- cuentas.actualizada_en timestamp not null, se actualiza en cada cambio de estado
- cuentas.email unique not null
- Listado ordenado por creada_en desc
### Seguridad
- Solo rol administrador_inicial puede GET /admin/cuentas y /admin/cuentas/{id}
- Sesión firmada validada en backend; 401 sin sesión, 403 rol incorrecto
- 403 antes de 404 para usuario no autorizado consultando ID ajeno
- No confiar en headers X-Actor-* ni localStorage
### Estados
- pendiente -> aprobada -> cancelada -> eliminada reflejados en consulta
- consulta -> estado más reciente -> sin caché obsoleta
### Tests obligatorios
- test_req_10_ac1_list_shows_estado
- test_req_10_ac2_list_all_estados
- test_req_10_ac3_get_not_found_404
- test_req_10_ac4_list_forbidden_non_admin_403
- test_req_10_ac4_list_unauthenticated_401
- test_req_10_ac5_list_reflects_latest_estado
- test_req_10_forbidden_before_not_found
- test_ui_req_10_list_flow
- test_ui_req_10_not_found_message
### Casos de error
- Cuenta inexistente: 404 detail 'La cuenta no fue encontrada'
- Solicitante no administrador inicial: 403 detail 'No autorizado'
- Sin sesión: 401 detail 'No autenticado'
- Usuario no autorizado consulta ID ajeno: 403 antes de verificar existencia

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
- E2E: sí (setup-admin, registro-pendiente-y-aprobacion, login-y-perfil, cancelacion-y-bloqueo)

## Interfaz y flujos E2E
- Rutas UI: /setup, /login, /registro, /perfil, /admin/cuentas
- Flujo `setup-admin` (REQ-01):
  - goto (path=/setup)
  - expect_visible (testId=setup-form)
  - fill (label=Nombre, value=Administrador Principal)
  - fill (label=Correo electrónico, value=admin@example.com)
  - fill (label=Contraseña, value=AdminSegura2024)
  - fill (label=Confirmar contraseña, value=AdminSegura2024)
  - click (role=button, name=Crear administrador)
  - expect_url (value=/admin/cuentas)
  - expect_visible (testId=admin-accounts-page)
- Flujo `registro-pendiente-y-aprobacion` (REQ-02):
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout, method=POST)
  - goto (path=/registro)
  - expect_visible (testId=register-form)
  - fill (label=Nombre, value=Estudiante Uno)
  - fill (label=Correo electrónico, value=estudiante1@example.com)
  - fill (label=Contraseña, value=Estudio2024)
  - fill (label=Confirmar contraseña, value=Estudio2024)
  - fill (label=Nivel educativo, value=Secundaria)
  - fill (label=Materias de interés, value=Matemáticas, Historia)
  - click (role=button, name=Solicitar cuenta)
  - expect_text (value=Solicitud recibida)
  - goto (path=/login)
  - fill (label=Correo electrónico, value=admin@example.com)
  - fill (label=Contraseña, value=AdminSegura2024)
  - click (role=button, name=Iniciar sesión)
  - expect_url (value=/admin/cuentas)
  - expect_visible (testId=account-row-estudiante1@example.com)
  - expect_text (value=Pendiente)
  - click (testId=approve-estudiante1@example.com)
  - expect_text (value=Aprobada)
- Flujo `login-y-perfil` (REQ-06):
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout, method=POST)
  - goto (path=/login)
  - fill (label=Correo electrónico, value=estudiante1@example.com)
  - fill (label=Contraseña, value=Estudio2024)
  - click (role=button, name=Iniciar sesión)
  - expect_url (value=/perfil)
  - expect_visible (testId=profile-form)
  - fill (label=Nombre, value=Estudiante Uno Actualizado)
  - fill (label=Nivel educativo, value=Universidad)
  - fill (label=Materias de interés, value=Física, Química)
  - click (role=button, name=Guardar cambios)
  - expect_text (value=Perfil actualizado)
- Flujo `cancelacion-y-bloqueo` (REQ-08):
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout, method=POST)
  - goto (path=/login)
  - fill (label=Correo electrónico, value=admin@example.com)
  - fill (label=Contraseña, value=AdminSegura2024)
  - click (role=button, name=Iniciar sesión)
  - expect_url (value=/admin/cuentas)
  - click (testId=cancel-estudiante1@example.com)
  - expect_text (value=Cancelada)
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout, method=POST)
  - goto (path=/login)
  - fill (label=Correo electrónico, value=estudiante1@example.com)
  - fill (label=Contraseña, value=Estudio2024)
  - click (role=button, name=Iniciar sesión)
  - expect_text (value=Tu cuenta no está habilitada)

## Reglas transversales
- Sesión firmada en backend; nunca autorizar desde el cliente
- Contraseñas con hash seguro; no almacenar en claro
- Estado de cuenta validado en cada petición protegida
- Auditoría de aprobaciones, cancelaciones y eliminaciones
- Migraciones Alembic; PostgreSQL en producción
- Errores HTTP con detail en español
