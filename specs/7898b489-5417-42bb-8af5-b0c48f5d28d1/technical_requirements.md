# Contrato técnico: materias_y_apuntes_de_estudio

## REQ-01: Permitir al estudiante crear materias propias para agrupar sus apuntes por asignatura.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado crea materia con nombre válido y queda asociada solo a su cuenta.
- AC-2: Nombre vacío o solo espacios rechaza creación con mensaje de nombre obligatorio.
- AC-3: Nombre duplicado en el mismo espacio rechaza creación con mensaje de materia existente.
- AC-4: Cuenta pendiente no puede crear materias.
- AC-5: Cuenta cancelada no puede crear materias.
- AC-6: Cuenta eliminada no puede crear materias.
- AC-7: Cada materia creada permanece en el espacio del estudiante que la registró.
### Cobertura UI obligatoria
- Vista (/espacio): formulario 'Nueva materia' con input #materia-nombre y botón #btn-crear-materia consume POST /api/materias_y_apuntes_de_estudio/materias
- Vista (/espacio): lista [data-testid=materias-list] muestra materias propias vía GET /api/materias_y_apuntes_de_estudio/materias
- Vista (/espacio): mensaje de error [data-testid=materia-error] para 422/409
### API
- POST /api/materias_y_apuntes_de_estudio/materias -> crea materia propia, 201 con body
- POST /api/materias_y_apuntes_de_estudio/materias -> 422 si nombre vacío
- POST /api/materias_y_apuntes_de_estudio/materias -> 409 si nombre duplicado en espacio
- POST /api/materias_y_apuntes_de_estudio/materias -> 403 si cuenta no aprobada
- POST /api/materias_y_apuntes_de_estudio/materias -> 401 sin sesión válida
- GET /api/materias_y_apuntes_de_estudio/materias -> lista solo materias del titular, 200
### Datos
- subjects.id PK autoincremental.
- subjects.owner_user_id FK users.id no nulo.
- subjects.name no nulo, recortado, no vacío.
- subjects.created_at no nulo con default now.
- subjects.updated_at no nulo con default now.
- UNIQUE(owner_user_id, name) por espacio del estudiante.
- subjects.deleted_at nullable para borrado lógico.
### Seguridad
- Requiere sesión válida; 401 sin token.
- Requiere cuenta status='approved'; 403 en pendiente/cancelada/eliminada.
- owner_user_id se toma del servidor, nunca del cliente.
- Listado filtra por owner_user_id de la sesión.
### Estados
- approved -> crear materia -> materia persistida
- pending -> crear materia -> 403 sin persistencia
- cancelled -> crear materia -> 403 sin persistencia
- deleted -> crear materia -> 403 sin persistencia
### Tests obligatorios
- test_req_01_ac1_create_subject_positive
- test_req_01_ac2_empty_name_rejected
- test_req_01_ac3_duplicate_name_rejected
- test_req_01_ac4_pending_account_forbidden
- test_req_01_ac5_cancelled_account_forbidden
- test_req_01_ac6_deleted_account_forbidden
- test_req_01_ac7_subject_isolated_by_owner
- test_req_01_unauthorized_401
- test_ui_req_01_create_subject_flow
### Casos de error
- Sin sesión: 401 sin crear materia
- Cuenta pendiente: 403 sin crear materia
- Cuenta cancelada: 403 sin crear materia
- Cuenta eliminada: 403 sin crear materia
- Nombre vacío o espacios: 422 con detalle de nombre obligatorio
- Nombre duplicado en mismo espacio: 409 con detalle de materia existente

## REQ-02: Permitir al estudiante renombrar sus materias sin perder los apuntes asociados.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado renombra materia propia con nombre válido y se confirma.
- AC-2: Nombre vacío o solo espacios rechaza renombrado con mensaje de nombre obligatorio.
- AC-3: Nombre que coincide con otra materia propia rechaza renombrado con mensaje de materia existente.
- AC-4: Renombrar materia de otra cuenta se rechaza con 403.
- AC-5: Cuenta pendiente no puede renombrar materias.
- AC-6: Cuenta cancelada no puede renombrar materias.
- AC-7: Cuenta eliminada no puede renombrar materias.
- AC-8: Apuntes asociados se conservan tras el renombrado.
### Cobertura UI obligatoria
- Vista (/espacio): botón [data-testid=btn-renombrar-materia] abre input inline y consume PATCH /api/materias_y_apuntes_de_estudio/materias/{id}
- Vista (/espacio): lista [data-testid=materias-list] refleja nuevo nombre tras éxito
- Vista (/espacio): error [data-testid=materia-error] para 422/409/403
### API
- PATCH /api/materias_y_apuntes_de_estudio/materias/{id} -> renombra materia propia, 200 con body
- PATCH /api/materias_y_apuntes_de_estudio/materias/{id} -> 422 si nombre vacío
- PATCH /api/materias_y_apuntes_de_estudio/materias/{id} -> 409 si nombre duplicado en espacio
- PATCH /api/materias_y_apuntes_de_estudio/materias/{id} -> 403 si materia de otra cuenta
- PATCH /api/materias_y_apuntes_de_estudio/materias/{id} -> 403 si cuenta no aprobada
- PATCH /api/materias_y_apuntes_de_estudio/materias/{id} -> 404 si materia inexistente propia
- PATCH /api/materias_y_apuntes_de_estudio/materias/{id} -> 401 sin sesión válida
### Datos
- subjects.name no nulo, recortado, no vacío.
- UNIQUE(owner_user_id, name) aplica también en PATCH.
- subjects.updated_at se actualiza al renombrar.
- notes.subject_id FK subjects.id intacto tras renombrar.
### Seguridad
- Requiere sesión válida; 401 sin token.
- Requiere cuenta status='approved'; 403 en pendiente/cancelada/eliminada.
- Verificación de propiedad antes de existencia: 403 si materia ajena.
- owner_user_id nunca se acepta del cliente.
### Estados
- approved -> renombrar materia propia -> nombre actualizado
- pending -> renombrar -> 403 sin persistencia
- cancelled -> renombrar -> 403 sin persistencia
- deleted -> renombrar -> 403 sin persistencia
### Tests obligatorios
- test_req_02_ac1_rename_subject_positive
- test_req_02_ac2_empty_name_rejected
- test_req_02_ac3_duplicate_name_rejected
- test_req_02_ac4_foreign_subject_forbidden
- test_req_02_ac5_pending_account_forbidden
- test_req_02_ac6_cancelled_account_forbidden
- test_req_02_ac7_deleted_account_forbidden
- test_req_02_ac8_notes_preserved_after_rename
- test_req_02_not_found_404
- test_req_02_unauthorized_401
- test_ui_req_02_rename_subject_flow
### Casos de error
- Sin sesión: 401 sin mutación
- Cuenta pendiente: 403 sin mutación
- Cuenta cancelada: 403 sin mutación
- Cuenta eliminada: 403 sin mutación
- Nombre vacío: 422 con detalle de nombre obligatorio
- Nombre duplicado en mismo espacio: 409 con detalle de materia existente
- Materia de otra cuenta: 403 antes de verificar existencia
- Materia propia inexistente: 404 con detalle de materia no encontrada

## REQ-03: Permitir al estudiante eliminar materias propias retirando también sus apuntes asociados.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado elimina materia propia y se retiran materia y apuntes asociados.
- AC-2: Eliminar materia con apuntes exige confirmación previa que advierte el borrado de apuntes.
- AC-3: Eliminar materia de otra cuenta se rechaza con 403.
- AC-4: Eliminar materia propia inexistente informa materia no encontrada con 404.
- AC-5: Cuenta pendiente no puede eliminar materias.
- AC-6: Cuenta cancelada no puede eliminar materias.
- AC-7: Cuenta eliminada no puede eliminar materias.
- AC-8: Eliminación no afecta materias ni apuntes de otras cuentas.
### Cobertura UI obligatoria
- Vista (/espacio): botón [data-testid=btn-eliminar-materia] abre diálogo [data-testid=confirmar-eliminar-materia] con advertencia de apuntes y consume DELETE /api/materias_y_apuntes_de_estudio/materias/{id}
- Vista (/espacio): lista [data-testid=materias-list] deja de mostrar la materia eliminada
- Vista (/espacio): error [data-testid=materia-error] para 403/404
### API
- DELETE /api/materias_y_apuntes_de_estudio/materias/{id} -> elimina materia propia y sus apuntes, 204
- DELETE /api/materias_y_apuntes_de_estudio/materias/{id} -> 403 si materia de otra cuenta
- DELETE /api/materias_y_apuntes_de_estudio/materias/{id} -> 404 si materia propia inexistente
- DELETE /api/materias_y_apuntes_de_estudio/materias/{id} -> 403 si cuenta no aprobada
- DELETE /api/materias_y_apuntes_de_estudio/materias/{id} -> 401 sin sesión válida
- GET /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes/count -> total de apuntes para advertencia, 200
### Datos
- notes.subject_id FK subjects.id con ON DELETE CASCADE.
- subjects.deleted_at marca borrado lógico de la materia.
- notes.deleted_at marca borrado lógico de apuntes asociados.
- Apuntes de otras cuentas no se modifican.
### Seguridad
- Requiere sesión válida; 401 sin token.
- Requiere cuenta status='approved'; 403 en pendiente/cancelada/eliminada.
- Verificación de propiedad antes de existencia: 403 si materia ajena.
- Confirmación de UI no sustituye validación backend.
### Estados
- approved -> eliminar materia propia -> materia y apuntes retirados
- pending -> eliminar -> 403 sin mutación
- cancelled -> eliminar -> 403 sin mutación
- deleted -> eliminar -> 403 sin mutación
### Tests obligatorios
- test_req_03_ac1_delete_subject_cascades_notes
- test_req_03_ac2_delete_with_notes_requires_confirmation
- test_req_03_ac3_foreign_subject_forbidden
- test_req_03_ac4_not_found_404
- test_req_03_ac5_pending_account_forbidden
- test_req_03_ac6_cancelled_account_forbidden
- test_req_03_ac7_deleted_account_forbidden
- test_req_03_ac8_other_accounts_unaffected
- test_req_03_unauthorized_401
- test_ui_req_03_delete_subject_flow
### Casos de error
- Sin sesión: 401 sin mutación
- Cuenta pendiente: 403 sin mutación
- Cuenta cancelada: 403 sin mutación
- Cuenta eliminada: 403 sin mutación
- Materia de otra cuenta: 403 antes de verificar existencia
- Materia propia inexistente: 404 con detalle de materia no encontrada

## REQ-04: Permitir al estudiante registrar apuntes con título, contenido y fecha dentro de una materia propia.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado registra apunte con título, contenido y fecha en materia propia y queda asociado.
- AC-2: Título vacío rechaza creación con mensaje de campo faltante.
- AC-3: Contenido vacío rechaza creación con mensaje de campo faltante.
- AC-4: Registrar apunte en materia de otra cuenta se rechaza con 403.
- AC-5: Registrar apunte en materia propia inexistente informa materia no encontrada con 404.
- AC-6: Cuenta pendiente no puede registrar apuntes.
- AC-7: Cuenta cancelada no puede registrar apuntes.
- AC-8: Cuenta eliminada no puede registrar apuntes.
- AC-9: Apunte se conserva en su materia con la fecha indicada por el estudiante.
### Cobertura UI obligatoria
- Vista (/espacio): formulario 'Nuevo apunte' con #apunte-titulo, #apunte-contenido, #apunte-fecha y #btn-crear-apunte consume POST /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes
- Vista (/espacio): lista [data-testid=apuntes-list] muestra apuntes de la materia vía GET /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes
- Vista (/espacio): error [data-testid=apunte-error] para 422/403/404
### API
- POST /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes -> crea apunte propio, 201 con body
- POST /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes -> 422 si título o contenido vacío
- POST /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes -> 403 si materia de otra cuenta
- POST /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes -> 404 si materia propia inexistente
- POST /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes -> 403 si cuenta no aprobada
- POST /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes -> 401 sin sesión válida
- GET /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes -> lista apuntes de materia propia, 200
### Datos
- notes.id PK autoincremental.
- notes.subject_id FK subjects.id no nulo.
- notes.owner_user_id FK users.id no nulo.
- notes.title no nulo, recortado, no vacío.
- notes.content no nulo, recortado, no vacío.
- notes.note_date no nulo, fecha indicada por estudiante.
- notes.created_at no nulo con default now.
- notes.deleted_at nullable para borrado lógico.
### Seguridad
- Requiere sesión válida; 401 sin token.
- Requiere cuenta status='approved'; 403 en pendiente/cancelada/eliminada.
- Verificación de propiedad de materia antes de existencia: 403 si ajena.
- owner_user_id se toma del servidor, nunca del cliente.
### Estados
- approved -> crear apunte en materia propia -> apunte persistido
- pending -> crear apunte -> 403 sin persistencia
- cancelled -> crear apunte -> 403 sin persistencia
- deleted -> crear apunte -> 403 sin persistencia
### Tests obligatorios
- test_req_04_ac1_create_note_positive
- test_req_04_ac2_empty_title_rejected
- test_req_04_ac3_empty_content_rejected
- test_req_04_ac4_foreign_subject_forbidden
- test_req_04_ac5_subject_not_found_404
- test_req_04_ac6_pending_account_forbidden
- test_req_04_ac7_cancelled_account_forbidden
- test_req_04_ac8_deleted_account_forbidden
- test_req_04_ac9_note_persisted_with_date
- test_req_04_unauthorized_401
- test_ui_req_04_create_note_flow
### Casos de error
- Sin sesión: 401 sin crear apunte
- Cuenta pendiente: 403 sin crear apunte
- Cuenta cancelada: 403 sin crear apunte
- Cuenta eliminada: 403 sin crear apunte
- Título vacío: 422 con detalle de campo faltante
- Contenido vacío: 422 con detalle de campo faltante
- Materia de otra cuenta: 403 antes de verificar existencia
- Materia propia inexistente: 404 con detalle de materia no encontrada

## REQ-05: Permitir al estudiante corregir o ampliar el contenido de sus apuntes existentes.
### Criterios de aceptación (obligatorios)
- AC-1: Edición válida de apunte propio guarda título, contenido y fecha.
- AC-2: Edición con título vacío se rechaza indicando campo faltante.
- AC-3: Edición con contenido vacío se rechaza indicando campo faltante.
- AC-4: Edición de apunte de otra cuenta se rechaza.
- AC-5: Edición de apunte inexistente informa no encontrado.
- AC-6: Cuenta pendiente no puede editar apuntes.
- AC-7: Cuenta cancelada no puede editar apuntes.
- AC-8: Cuenta eliminada no puede editar apuntes.
- AC-9: El apunte editado permanece en su materia original.
### Cobertura UI obligatoria
- Vista /materias: formulario de edición de apunte consume PUT /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id}
- Vista /materias: botón 'Guardar cambios' con data-testid=apunte-edit-submit
- Vista /materias: mensaje de éxito data-testid=apunte-edit-success
### API
- PUT /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> actualiza apunte propio, 200
- PUT /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 422 si título o contenido vacíos
- PUT /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 403 si apunte de otra cuenta
- PUT /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 404 si apunte inexistente
- PUT /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 401 sin sesión
- PUT /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 403 si cuenta no aprobada
### Datos
- apuntes.id PK autoincremental.
- apuntes.materia_id FK no nulo a materias.
- apuntes.owner_user_id FK no nulo a users.
- apuntes.titulo no nulo, no vacío.
- apuntes.contenido no nulo, no vacío.
- apuntes.fecha no nula.
- apuntes.updated_at se actualiza en cada edición.
- apuntes.materia_id inmutable en edición.
### Seguridad
- Requiere sesión válida; 401 sin token.
- Requiere cuenta status='aprobada'; 403 si pendiente/cancelada/eliminada.
- Verificar owner_user_id antes de mutar; 403 antes de 404.
- Autorización solo en backend; nunca confiar en cliente.
### Estados
- apunte_existente -> PUT válido -> apunte_actualizado
- apunte_existente -> PUT inválido -> apunte_sin_cambios
- cuenta_aprobada -> edición -> permitido
- cuenta_pendiente|cancelada|eliminada -> edición -> 403
### Tests obligatorios
- test_req_05_ac1_edit_own_apunte_success
- test_req_05_ac2_empty_titulo_rejected
- test_req_05_ac3_empty_contenido_rejected
- test_req_05_ac4_edit_foreign_apunte_forbidden
- test_req_05_ac5_edit_missing_apunte_not_found
- test_req_05_ac6_pending_account_forbidden
- test_req_05_ac7_cancelled_account_forbidden
- test_req_05_ac8_deleted_account_forbidden
- test_req_05_ac9_materia_id_preserved
- test_req_05_unauthenticated_401
- test_ui_req_05_edit_flow
### Casos de error
- título vacío: 422 con detalle de campo faltante, sin mutación
- contenido vacío: 422 con detalle de campo faltante, sin mutación
- apunte de otra cuenta: 403 sin mutación
- apunte inexistente: 404 sin mutación
- sin sesión: 401
- cuenta pendiente: 403 sin mutación
- cuenta cancelada: 403 sin mutación
- cuenta eliminada: 403 sin mutación

## REQ-06: Permitir al estudiante retirar apuntes que ya no necesita manteniendo sus materias depuradas.
### Criterios de aceptación (obligatorios)
- AC-1: Eliminación de apunte propio lo retira del espacio y confirma.
- AC-2: Eliminación de apunte de otra cuenta se rechaza.
- AC-3: Eliminación de apunte inexistente informa no encontrado.
- AC-4: Cuenta pendiente no puede eliminar apuntes.
- AC-5: Cuenta cancelada no puede eliminar apuntes.
- AC-6: Cuenta eliminada no puede eliminar apuntes.
- AC-7: Eliminar un apunte no afecta otros apuntes de la materia.
- AC-8: Eliminar un apunte no afecta contenido de otras cuentas.
### Cobertura UI obligatoria
- Vista /materias: botón 'Eliminar' por apunte consume DELETE /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id}
- Vista /materias: confirmación data-testid=apunte-delete-confirm
- Vista /materias: mensaje de éxito data-testid=apunte-delete-success
### API
- DELETE /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> elimina apunte propio, 204
- DELETE /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 403 si apunte de otra cuenta
- DELETE /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 404 si apunte inexistente
- DELETE /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 401 sin sesión
- DELETE /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 403 si cuenta no aprobada
### Datos
- apuntes.deleted_at nullable para borrado lógico.
- apuntes.owner_user_id no nulo.
- Borrado lógico no altera materia_id de otros apuntes.
- Consultas excluyen apuntes con deleted_at no nulo.
### Seguridad
- Requiere sesión válida; 401 sin token.
- Requiere cuenta status='aprobada'; 403 si pendiente/cancelada/eliminada.
- Verificar owner_user_id antes de borrar; 403 antes de 404.
- Autorización solo en backend.
### Estados
- apunte_activo -> DELETE válido -> apunte_eliminado
- apunte_eliminado -> DELETE -> 404
- cuenta_aprobada -> eliminación -> permitido
- cuenta_pendiente|cancelada|eliminada -> eliminación -> 403
### Tests obligatorios
- test_req_06_ac1_delete_own_apunte_success
- test_req_06_ac2_delete_foreign_apunte_forbidden
- test_req_06_ac3_delete_missing_apunte_not_found
- test_req_06_ac4_pending_account_forbidden
- test_req_06_ac5_cancelled_account_forbidden
- test_req_06_ac6_deleted_account_forbidden
- test_req_06_ac7_other_apuntes_untouched
- test_req_06_ac8_other_accounts_untouched
- test_req_06_unauthenticated_401
- test_ui_req_06_delete_flow
### Casos de error
- apunte de otra cuenta: 403 sin mutación
- apunte inexistente: 404 sin mutación
- apunte ya eliminado: 404 sin mutación
- sin sesión: 401
- cuenta pendiente: 403 sin mutación
- cuenta cancelada: 403 sin mutación
- cuenta eliminada: 403 sin mutación

## REQ-07: Permitir al estudiante localizar apuntes por materia o palabra clave en segundos.
### Criterios de aceptación (obligatorios)
- AC-1: Búsqueda por palabra clave devuelve apuntes propios con coincidencia en título o contenido.
- AC-2: Filtro por materia propia devuelve solo apuntes de esa materia.
- AC-3: Filtro por materia más palabra clave devuelve solo coincidencias de esa materia.
- AC-4: Sin coincidencias informa que no se encontraron apuntes.
- AC-5: Filtro por materia ajena se rechaza.
- AC-6: Cuenta pendiente no puede buscar ni filtrar.
- AC-7: Cuenta cancelada no puede buscar ni filtrar.
- AC-8: Cuenta eliminada no puede buscar ni filtrar.
- AC-9: Resultados limitados al espacio personal del estudiante autenticado.
### Cobertura UI obligatoria
- Vista /materias: campo de búsqueda data-testid=apuntes-search-input consume GET /api/materias_y_apuntes_de_estudio/apuntes?q=
- Vista /materias: selector de materia data-testid=apuntes-materia-filter consume GET /api/materias_y_apuntes_de_estudio/apuntes?materia_id=
- Vista /materias: lista data-testid=apuntes-list y estado vacío data-testid=apuntes-empty
### API
- GET /api/materias_y_apuntes_de_estudio/apuntes?q= -> apuntes propios con coincidencia, 200
- GET /api/materias_y_apuntes_de_estudio/apuntes?materia_id= -> apuntes de materia propia, 200
- GET /api/materias_y_apuntes_de_estudio/apuntes?materia_id=&q= -> intersección, 200
- GET /api/materias_y_apuntes_de_estudio/apuntes?materia_id=ajena -> 403
- GET /api/materias_y_apuntes_de_estudio/apuntes -> 401 sin sesión
- GET /api/materias_y_apuntes_de_estudio/apuntes -> 403 si cuenta no aprobada
### Datos
- Búsqueda case-insensitive sobre titulo y contenido.
- Resultados filtrados por owner_user_id del solicitante.
- Resultados excluyen apuntes con deleted_at no nulo.
- Lista vacía devuelve items=[] y total=0.
### Seguridad
- Requiere sesión válida; 401 sin token.
- Requiere cuenta status='aprobada'; 403 si pendiente/cancelada/eliminada.
- Validar pertenencia de materia_id antes de filtrar; 403 si ajena.
- Nunca exponer apuntes de otras cuentas.
### Estados
- cuenta_aprobada -> búsqueda -> resultados_propios
- cuenta_pendiente|cancelada|eliminada -> búsqueda -> 403
### Tests obligatorios
- test_req_07_ac1_search_by_keyword
- test_req_07_ac2_filter_by_own_materia
- test_req_07_ac3_combined_filter_and_keyword
- test_req_07_ac4_no_results_empty
- test_req_07_ac5_foreign_materia_forbidden
- test_req_07_ac6_pending_account_forbidden
- test_req_07_ac7_cancelled_account_forbidden
- test_req_07_ac8_deleted_account_forbidden
- test_req_07_ac9_results_scoped_to_owner
- test_req_07_unauthenticated_401
- test_ui_req_07_search_flow
### Casos de error
- materia ajena: 403 sin datos
- sin coincidencias: 200 con items=[] y total=0
- sin sesión: 401
- cuenta pendiente: 403
- cuenta cancelada: 403
- cuenta eliminada: 403

## REQ-08: Garantizar que materias y apuntes pertenezcan exclusivamente a la cuenta de su titular.
### Criterios de aceptación (obligatorios)
- AC-1: Usuario no autenticado no accede a materias ni apuntes.
- AC-2: Cuenta pendiente no accede a sus materias ni apuntes.
- AC-3: Cuenta cancelada no accede a sus materias ni apuntes.
- AC-4: Cuenta eliminada no accede a sus materias ni apuntes.
- AC-5: Consulta de materias y apuntes muestra solo contenido propio.
- AC-6: Consultar materia de otra cuenta se rechaza.
- AC-7: Modificar materia o apunte de otra cuenta se rechaza.
- AC-8: Eliminar materia o apunte de otra cuenta se rechaza.
- AC-9: Eliminar cuenta retira sus materias y apuntes asociados.
- AC-10: Toda operación verifica autenticación, estado aprobado y pertenencia.
### Cobertura UI obligatoria
- Vista /materias: listado data-testid=materias-list consume GET /api/materias_y_apuntes_de_estudio/materias
- Vista /materias: listado data-testid=apuntes-list consume GET /api/materias_y_apuntes_de_estudio/apuntes
- Vista /materias: acciones editar/eliminar consumen PUT/DELETE de materia y apunte
### API
- GET /api/materias_y_apuntes_de_estudio/materias -> solo materias propias, 200
- GET /api/materias_y_apuntes_de_estudio/materias/{materia_id} -> 403 si ajena
- PUT /api/materias_y_apuntes_de_estudio/materias/{materia_id} -> 403 si ajena
- DELETE /api/materias_y_apuntes_de_estudio/materias/{materia_id} -> 403 si ajena
- GET /api/materias_y_apuntes_de_estudio/apuntes/{apunte_id} -> 403 si ajeno
- Cualquier endpoint -> 401 sin sesión
- Cualquier endpoint -> 403 si cuenta no aprobada
### Datos
- materias.owner_user_id FK no nulo a users.
- apuntes.owner_user_id FK no nulo a users.
- materias y apuntes con ON DELETE CASCADE al eliminar cuenta.
- Consultas siempre filtran por owner_user_id.
### Seguridad
- Requiere sesión válida; 401 sin token.
- Requiere cuenta status='aprobada'; 403 si pendiente/cancelada/eliminada.
- Verificar pertenencia antes de leer/mutar; 403 antes de 404.
- Autorización solo en backend; nunca confiar en cliente.
### Estados
- cuenta_aprobada -> consulta propia -> 200
- cuenta_aprobada -> acceso ajeno -> 403
- cuenta_eliminada -> materias y apuntes retirados
### Tests obligatorios
- test_req_08_ac1_unauthenticated_forbidden
- test_req_08_ac2_pending_account_forbidden
- test_req_08_ac3_cancelled_account_forbidden
- test_req_08_ac4_deleted_account_forbidden
- test_req_08_ac5_list_only_own_content
- test_req_08_ac6_read_foreign_materia_forbidden
- test_req_08_ac7_update_foreign_content_forbidden
- test_req_08_ac8_delete_foreign_content_forbidden
- test_req_08_ac9_account_deletion_cascades_content
- test_req_08_ac10_membership_checked_before_lookup
- test_ui_req_08_privacy_flow
### Casos de error
- sin sesión: 401
- cuenta pendiente: 403
- cuenta cancelada: 403
- cuenta eliminada: 403
- materia ajena: 403 sin datos
- apunte ajeno: 403 sin datos
- modificar materia ajena: 403 sin mutación
- eliminar apunte ajeno: 403 sin mutación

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
- E2E: sí (setup-and-login, materias-crud, apuntes-crud-y-busqueda, errores-y-privacidad)

## Interfaz y flujos E2E
- Rutas UI: /materias, /materias/:materiaId/apuntes, /apuntes/buscar
- Flujo `setup-and-login` (REQ-01):
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup, method=POST, body={"email": "admin@example.com", "password": "Admin1234", "full_name": "Administrador Principal"})
  - goto (path=/login)
  - fill (label=Correo electrónico, value=admin@example.com)
  - fill (label=Contraseña, value=Admin1234)
  - click (role=button, name=Iniciar sesión)
  - expect_url (value=/admin/cuentas)
  - expect_visible (testId=admin-cuentas-title)
- Flujo `materias-crud` (REQ-01):
  - goto (path=/materias)
  - expect_visible (testId=materias-title)
  - click (role=button, name=Nueva materia)
  - fill (label=Nombre de la materia, value=Matemáticas)
  - click (role=button, name=Guardar materia)
  - expect_text (value=Matemáticas)
  - click (role=button, name=Renombrar)
  - fill (label=Nombre de la materia, value=Matemáticas Avanzadas)
  - click (role=button, name=Guardar cambios)
  - expect_text (value=Matemáticas Avanzadas)
- Flujo `apuntes-crud-y-busqueda` (REQ-04):
  - goto (path=/materias)
  - click (role=link, name=Matemáticas Avanzadas)
  - expect_visible (testId=apuntes-title)
  - click (role=button, name=Nuevo apunte)
  - fill (label=Título del apunte, value=Derivadas parciales)
  - fill (label=Contenido, value=Regla de la cadena y derivadas parciales de segundo orden.)
  - fill (label=Fecha, value=2024-05-10)
  - click (role=button, name=Guardar apunte)
  - expect_text (value=Derivadas parciales)
  - click (role=button, name=Editar)
  - fill (label=Contenido, value=Regla de la cadena, derivadas parciales y gradiente.)
  - click (role=button, name=Guardar cambios)
  - expect_text (value=gradiente)
  - goto (path=/apuntes/buscar)
  - fill (label=Palabra clave, value=gradiente)
  - click (role=button, name=Buscar)
  - expect_text (value=Derivadas parciales)
- Flujo `errores-y-privacidad` (REQ-08):
  - goto (path=/materias)
  - click (role=button, name=Nueva materia)
  - fill (label=Nombre de la materia)
  - click (role=button, name=Guardar materia)
  - expect_text (value=El nombre de la materia es obligatorio)
  - fill (label=Nombre de la materia, value=Matemáticas Avanzadas)
  - click (role=button, name=Guardar materia)
  - expect_text (value=Ya existe una materia con esa denominación)
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout, method=POST)
  - goto (path=/materias)
  - expect_url (value=/login)

## Reglas transversales
- Autenticación obligatoria y cuenta aprobada para toda operación
- Aislamiento estricto por propietario en materias y apuntes
- Validación de campos obligatorios y unicidad de nombre por usuario
- Persistencia PostgreSQL con migraciones Alembic
- Auditoría de creación, edición y eliminación de contenido
- Errores HTTP con mensajes en español
