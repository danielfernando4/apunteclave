# Contrato técnico: generaci_n_de_material_de_repaso_con_ia

## REQ-01: Permitir al estudiante seleccionar apuntes propios como fuente de texto para la generación de material de repaso.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado selecciona apuntes propios y el sistema registra la selección como fuente.
- AC-2: El sistema muestra únicamente apuntes de la cuenta del estudiante.
- AC-3: Seleccionar apunte de otra cuenta se rechaza con 403.
- AC-4: Seleccionar apunte inexistente informa no encontrado con 404.
- AC-5: Sin apuntes seleccionados la generación se rechaza con 422.
- AC-6: Cuenta pendiente impide selección con 403.
- AC-7: Cuenta cancelada impide selección con 403.
- AC-8: Cuenta eliminada impide selección con 403.
- AC-9: Selección limitada al espacio personal del estudiante aprobado.
### Cobertura UI obligatoria
- Vista (/repaso): selector de apuntes por materia consumiendo GET /api/materias_y_apuntes_de_estudio/materias y GET /api/materias_y_apuntes_de_estudio/materias/{id}/apuntes
- Botón 'Generar material' consume POST /api/generaci_n_de_material_de_repaso_con_ia/generar con note_ids
- Mensaje de error visible cuando no hay apuntes seleccionados
### API
- GET /api/generaci_n_de_material_de_repaso_con_ia/apuntes-disponibles -> lista apuntes propios, 200
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> valida selección y genera, 201
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 422 si note_ids vacío
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 403 si apunte de otra cuenta
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 404 si apunte inexistente
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 401 sin sesión válida
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 403 si cuenta no aprobada
### Datos
- review_materials.id PK autoincremental.
- review_materials.owner_user_id FK users.id no nulo.
- review_materials.subject_id FK subjects.id no nulo.
- review_materials.kind en {'guia','conceptos','cuestionario','tarjetas'} no nulo.
- review_materials.content JSON no nulo.
- review_materials.created_at default now.
- review_material_sources: material_id FK, note_id FK, PK compuesta.
- note_ids debe ser lista no vacía y única.
### Seguridad
- Requiere sesión válida (401).
- Requiere cuenta status='aprobada' (403).
- Solo apuntes con owner_user_id == usuario autenticado.
- 403 antes de 404 para apuntes ajenos.
### Estados
- none -> seleccionar apuntes -> seleccion_valida
- seleccion_valida -> generar -> material_generado
- seleccion_vacia -> generar -> rechazado_422
### Tests obligatorios
- test_req_01_ac1_seleccion_valida_crea_material
- test_req_01_ac2_solo_apuntes_propios
- test_req_01_ac3_apunte_ajeno_403
- test_req_01_ac4_apunte_inexistente_404
- test_req_01_ac5_sin_apuntes_422
- test_req_01_ac6_cuenta_pendiente_403
- test_req_01_ac7_cuenta_cancelada_403
- test_req_01_ac8_cuenta_eliminada_403
- test_ui_req_01_seleccion_flow
### Casos de error
- note_ids vacío: 422 con detail en español
- apunte de otra cuenta: 403 sin mutación
- apunte inexistente: 404 sin mutación
- sin sesión: 401
- cuenta pendiente/cancelada/eliminada: 403

## REQ-02: Generar guías de estudio estructuradas a partir de apuntes propios usando la clave DeepSeek del estudiante.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado genera guía estructurada con su clave DeepSeek.
- AC-2: La guía generada se presenta para revisión antes de conservarla.
- AC-3: Texto insuficiente informa contenido insuficiente con 422.
- AC-4: Clave inválida o no configurada emite aviso y no completa con 409.
- AC-5: Fallo de comunicación con DeepSeek informa reintentar con 502.
- AC-6: Cuenta pendiente impide generación con 403.
- AC-7: Cuenta cancelada impide generación con 403.
- AC-8: Cuenta eliminada impide generación con 403.
- AC-9: Guía generada solo desde apuntes del estudiante aprobado.
### Cobertura UI obligatoria
- Vista (/repaso): botón 'Generar guía' consume POST /api/generaci_n_de_material_de_repaso_con_ia/generar con kind='guia'
- Panel de revisión muestra guía generada antes de guardar
- Botón 'Guardar' consume POST /api/generaci_n_de_material_de_repaso_con_ia/materiales
- Mensajes de error para clave inválida, texto insuficiente y fallo de proveedor
### API
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> kind='guia', 201 con contenido
- POST /api/generaci_n_de_material_de_repaso_con_ia/materiales -> guarda material revisado, 201
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 422 si texto insuficiente
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 409 si clave inválida o no configurada
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 502 si fallo proveedor
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 403 si cuenta no aprobada
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 401 sin sesión válida
### Datos
- review_materials.kind='guia' para guías.
- review_materials.content JSON con secciones estructuradas.
- review_materials.status en {'generado','guardado'} default 'generado'.
- review_material_sources vincula apuntes de origen.
- Texto mínimo agregado >= 200 caracteres.
### Seguridad
- Requiere sesión válida (401).
- Requiere cuenta aprobada (403).
- Clave DeepSeek nunca expuesta en respuesta.
- Solo apuntes propios como fuente.
### Estados
- seleccion_valida -> generar_guia -> generado
- generado -> guardar -> guardado
- generado -> descartar -> eliminado
### Tests obligatorios
- test_req_02_ac1_genera_guia_estructurada
- test_req_02_ac2_revision_antes_guardar
- test_req_02_ac3_texto_insuficiente_422
- test_req_02_ac4_clave_invalida_409
- test_req_02_ac5_fallo_proveedor_502
- test_req_02_ac6_cuenta_pendiente_403
- test_req_02_ac7_cuenta_cancelada_403
- test_req_02_ac8_cuenta_eliminada_403
- test_req_02_ac9_solo_apuntes_propios
- test_ui_req_02_guia_flow
### Casos de error
- texto insuficiente: 422 con orientación en español
- clave inválida o ausente: 409 sin material persistido
- fallo proveedor DeepSeek: 502 sin material persistido
- cuenta no aprobada: 403
- sin sesión: 401

## REQ-03: Extraer conceptos clave de apuntes propios para priorizar el estudio en lo esencial.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado extrae conceptos clave con su clave DeepSeek.
- AC-2: Los conceptos se presentan para revisión antes de conservarlos.
- AC-3: Texto insuficiente informa contenido insuficiente con 422.
- AC-4: Clave inválida o no configurada emite aviso y no completa con 409.
- AC-5: Fallo de comunicación con DeepSeek informa reintentar con 502.
- AC-6: Cuenta pendiente impide extracción con 403.
- AC-7: Cuenta cancelada impide extracción con 403.
- AC-8: Cuenta eliminada impide extracción con 403.
- AC-9: Conceptos extraídos solo desde apuntes del estudiante aprobado.
### Cobertura UI obligatoria
- Vista (/repaso): botón 'Extraer conceptos' consume POST /api/generaci_n_de_material_de_repaso_con_ia/generar con kind='conceptos'
- Panel de revisión lista conceptos clave antes de guardar
- Botón 'Guardar' consume POST /api/generaci_n_de_material_de_repaso_con_ia/materiales
- Mensajes de error para clave inválida, texto insuficiente y fallo de proveedor
### API
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> kind='conceptos', 201 con lista
- POST /api/generaci_n_de_material_de_repaso_con_ia/materiales -> guarda conceptos, 201
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 422 si texto insuficiente
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 409 si clave inválida o no configurada
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 502 si fallo proveedor
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 403 si cuenta no aprobada
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 401 sin sesión válida
### Datos
- review_materials.kind='conceptos' para conceptos clave.
- review_materials.content JSON con lista de conceptos.
- review_materials.status en {'generado','guardado'} default 'generado'.
- review_material_sources vincula apuntes de origen.
- Texto mínimo agregado >= 200 caracteres.
### Seguridad
- Requiere sesión válida (401).
- Requiere cuenta aprobada (403).
- Clave DeepSeek nunca expuesta en respuesta.
- Solo apuntes propios como fuente.
### Estados
- seleccion_valida -> extraer_conceptos -> generado
- generado -> guardar -> guardado
- generado -> descartar -> eliminado
### Tests obligatorios
- test_req_03_ac1_extrae_conceptos_clave
- test_req_03_ac2_revision_antes_guardar
- test_req_03_ac3_texto_insuficiente_422
- test_req_03_ac4_clave_invalida_409
- test_req_03_ac5_fallo_proveedor_502
- test_req_03_ac6_cuenta_pendiente_403
- test_req_03_ac7_cuenta_cancelada_403
- test_req_03_ac8_cuenta_eliminada_403
- test_req_03_ac9_solo_apuntes_propios
- test_ui_req_03_conceptos_flow
### Casos de error
- texto insuficiente: 422 con orientación en español
- clave inválida o ausente: 409 sin material persistido
- fallo proveedor DeepSeek: 502 sin material persistido
- cuenta no aprobada: 403
- sin sesión: 401

## REQ-04: Generar cuestionarios de autoevaluación desde apuntes propios para medir comprensión antes del examen.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante aprobado genera preguntas con su clave DeepSeek.
- AC-2: Las preguntas se presentan para revisión antes de conservarlas.
- AC-3: El estudiante puede responder preguntas sin calificación automática.
- AC-4: Texto insuficiente informa contenido insuficiente con 422.
- AC-5: Clave inválida o no configurada emite aviso y no completa con 409.
- AC-6: Fallo de comunicación con DeepSeek informa reintentar con 502.
- AC-7: Cuenta pendiente impide generación con 403.
- AC-8: Cuenta cancelada impide generación con 403.
- AC-9: Cuenta eliminada impide generación con 403.
- AC-10: Cuestionario generado solo desde apuntes del estudiante aprobado.
### Cobertura UI obligatoria
- Vista (/repaso): botón 'Generar cuestionario' consume POST /api/generaci_n_de_material_de_repaso_con_ia/generar con kind='cuestionario'
- Panel de revisión lista preguntas antes de guardar
- Formulario de respuestas consume POST /api/generaci_n_de_material_de_repaso_con_ia/materiales/{id}/respuestas
- Mensajes de error para clave inválida, texto insuficiente y fallo de proveedor
### API
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> kind='cuestionario', 201 con preguntas
- POST /api/generaci_n_de_material_de_repaso_con_ia/materiales -> guarda cuestionario, 201
- POST /api/generaci_n_de_material_de_repaso_con_ia/materiales/{id}/respuestas -> registra respuestas sin calificar, 201
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 422 si texto insuficiente
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 409 si clave inválida o no configurada
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 502 si fallo proveedor
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 403 si cuenta no aprobada
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 401 sin sesión válida
### Datos
- review_materials.kind='cuestionario' para cuestionarios.
- review_materials.content JSON con preguntas.
- review_materials.status en {'generado','guardado'} default 'generado'.
- review_material_sources vincula apuntes de origen.
- review_material_answers: material_id FK, question_index, answer_text, created_at.
- Texto mínimo agregado >= 200 caracteres.
### Seguridad
- Requiere sesión válida (401).
- Requiere cuenta aprobada (403).
- Clave DeepSeek nunca expuesta en respuesta.
- Solo apuntes propios como fuente.
- Respuestas solo sobre material propio (403 antes de 404).
### Estados
- seleccion_valida -> generar_cuestionario -> generado
- generado -> guardar -> guardado
- guardado -> responder -> respuestas_registradas
- generado -> descartar -> eliminado
### Tests obligatorios
- test_req_04_ac1_genera_cuestionario
- test_req_04_ac2_revision_antes_guardar
- test_req_04_ac3_responde_sin_calificar
- test_req_04_ac4_texto_insuficiente_422
- test_req_04_ac5_clave_invalida_409
- test_req_04_ac6_fallo_proveedor_502
- test_req_04_ac7_cuenta_pendiente_403
- test_req_04_ac8_cuenta_cancelada_403
- test_req_04_ac9_cuenta_eliminada_403
- test_req_04_ac10_solo_apuntes_propios
- test_req_04_respuestas_material_ajeno_403
- test_ui_req_04_cuestionario_flow
### Casos de error
- texto insuficiente: 422 con orientación en español
- clave inválida o ausente: 409 sin material persistido
- fallo proveedor DeepSeek: 502 sin material persistido
- cuenta no aprobada: 403
- sin sesión: 401
- respuestas sobre material ajeno: 403 sin mutación

## REQ-05: Generar tarjetas de repaso desde apuntes propios usando la clave DeepSeek del estudiante.
### Criterios de aceptación (obligatorios)
- Estudiante aprobado genera tarjetas desde apuntes propios con su clave DeepSeek.
- Generación completada presenta tarjetas para revisión antes de conservarlas.
- Estudiante consulta tarjetas generadas para practicar antes del examen.
- Texto insuficiente informa contenido insuficiente y orienta a elegir apuntes con más contenido.
- Clave inválida o no configurada emite aviso y no completa la generación.
- Fallo de comunicación con DeepSeek informa fallo y orienta a reintentar.
- Cuenta pendiente impide generar tarjetas.
- Cuenta cancelada impide generar tarjetas.
- Cuenta eliminada impide generar tarjetas.
- Solo se generan tarjetas desde apuntes del estudiante autenticado y aprobado.
### Cobertura UI obligatoria
- Vista (/material-repaso): formulario selección de materia y apuntes, botón 'Generar tarjetas' consume POST /api/generaci_n_de_material_de_repaso_con_ia/tarjetas
- Vista (/material-repaso): panel de revisión muestra tarjetas generadas con data-testid 'tarjetas-preview'
- Vista (/material-repaso): listado 'tarjetas-list' consume GET /api/generaci_n_de_material_de_repaso_con_ia/tarjetas
### API
- POST /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> genera tarjetas en revisión, 201 con body
- POST /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> 422 si texto insuficiente
- POST /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> 422 si apuntes vacíos o ajenos
- POST /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> 401 sin sesión válida
- POST /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> 403 si cuenta no aprobada
- POST /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> 409 si clave inválida o no configurada
- POST /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> 502 si falla comunicación con DeepSeek
- GET /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> lista tarjetas propias, 200
- GET /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> 401 sin sesión válida
- GET /api/generaci_n_de_material_de_repaso_con_ia/tarjetas -> 403 si cuenta no aprobada
### Datos
- review_materials.id PK autoincremental.
- review_materials.owner_user_id FK users.id no nulo.
- review_materials.subject_id FK subjects.id no nulo.
- review_materials.kind en {'guia','conceptos','cuestionario','tarjetas'} no nulo.
- review_materials.status en {'en_revision','guardado'} no nulo, default 'en_revision'.
- review_materials.payload JSON no nulo con tarjetas generadas.
- review_materials.source_note_ids JSON no nulo con apuntes de origen.
- review_materials.created_at y updated_at no nulos.
### Seguridad
- Requiere sesión válida vía get_current_user.
- Requiere cuenta en estado aprobado.
- Solo apuntes con owner_user_id igual al estudiante.
- Nunca exponer la API key en respuesta ni en payload.
### Estados
- none -> generar_tarjetas -> en_revision
- en_revision -> guardar -> guardado
- en_revision -> descartar -> eliminado
### Tests obligatorios
- test_req_05_ac1_positive_generate_cards
- test_req_05_ac2_preview_before_save
- test_req_05_ac3_list_cards
- test_req_05_ac4_insufficient_text_422
- test_req_05_ac5_invalid_key_409
- test_req_05_ac6_provider_failure_502
- test_req_05_ac7_pending_account_403
- test_req_05_ac8_cancelled_account_403
- test_req_05_ac9_deleted_account_403
- test_req_05_ac10_foreign_notes_rejected
- test_ui_req_05_generate_cards_flow
### Casos de error
- texto de apuntes insuficiente: 422 con detail en español orientando a elegir apuntes con más contenido
- clave DeepSeek inválida o no configurada: 409 con aviso y sin material persistido
- fallo de comunicación con DeepSeek: 502 con orientación a reintentar y sin material persistido
- apuntes de otra cuenta: 422 o 403 sin generar material
- cuenta pendiente, cancelada o eliminada: 403 sin generar material
- sin sesión: 401

## REQ-06: Permitir revisar el material generado antes de conservarlo o descartarlo.
### Criterios de aceptación (obligatorios)
- Generación completada presenta material para revisión antes de conservarlo.
- Material en revisión permanece disponible para guardar o descartar.
- Descartar material en revisión lo retira sin conservarlo en el espacio personal.
- Revisar material de otra cuenta se rechaza.
- Cuenta pendiente impide revisar material generado.
- Cuenta cancelada impide revisar material generado.
- Cuenta eliminada impide revisar material generado.
- Solo el estudiante que generó el material puede revisarlo.
### Cobertura UI obligatoria
- Vista (/material-repaso): panel 'material-preview' consume GET /api/generaci_n_de_material_de_repaso_con_ia/material/{id}
- Vista (/material-repaso): botón 'Descartar' consume DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id}
### API
- GET /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> material propio en revisión, 200
- GET /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 403 si material de otra cuenta
- GET /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 404 si material propio inexistente
- GET /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 401 sin sesión válida
- GET /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 403 si cuenta no aprobada
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> descarta material en revisión, 204
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 403 si material de otra cuenta
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 404 si material propio inexistente
### Datos
- review_materials.status 'en_revision' disponible para revisión.
- Descartar elimina fila o marca deleted_at no nulo.
- review_materials.owner_user_id no nulo.
### Seguridad
- Requiere sesión válida.
- Requiere cuenta aprobada.
- Solo propietario accede a su material.
- 403 antes de 404 para material ajeno.
### Estados
- en_revision -> consultar -> en_revision
- en_revision -> descartar -> eliminado
### Tests obligatorios
- test_req_06_ac1_preview_available
- test_req_06_ac2_review_persists_until_decision
- test_req_06_ac3_discard_removes_material
- test_req_06_ac4_foreign_material_403
- test_req_06_ac5_pending_account_403
- test_req_06_ac6_cancelled_account_403
- test_req_06_ac7_deleted_account_403
- test_req_06_ac8_owner_only_review
- test_ui_req_06_review_discard_flow
### Casos de error
- material de otra cuenta: 403 sin exponer existencia
- material propio inexistente: 404
- cuenta pendiente, cancelada o eliminada: 403
- sin sesión: 401

## REQ-07: Guardar material de repaso revisado vinculado a materia y apuntes de origen.
### Criterios de aceptación (obligatorios)
- Estudiante aprobado guarda material vinculado a materia y apuntes de origen.
- Guardado completado confirma al estudiante que quedó guardado.
- Guardar material de otra cuenta se rechaza.
- Cuenta pendiente impide guardar material.
- Cuenta cancelada impide guardar material.
- Cuenta eliminada impide guardar material.
- Material guardado consultable en el espacio personal del estudiante.
- Cada material guardado permanece en el espacio del generador sin afectar otras cuentas.
### Cobertura UI obligatoria
- Vista (/material-repaso): botón 'Guardar' consume POST /api/generaci_n_de_material_de_repaso_con_ia/material/{id}/guardar
- Vista (/material-repaso): mensaje 'material-guardado-ok' tras guardado
- Vista (/material-repaso): listado 'material-guardado-list' consume GET /api/generaci_n_de_material_de_repaso_con_ia/material
### API
- POST /api/generaci_n_de_material_de_repaso_con_ia/material/{id}/guardar -> guarda material propio, 200 con body
- POST /api/generaci_n_de_material_de_repaso_con_ia/material/{id}/guardar -> 403 si material de otra cuenta
- POST /api/generaci_n_de_material_de_repaso_con_ia/material/{id}/guardar -> 404 si material propio inexistente
- POST /api/generaci_n_de_material_de_repaso_con_ia/material/{id}/guardar -> 409 si material ya guardado
- POST /api/generaci_n_de_material_de_repaso_con_ia/material/{id}/guardar -> 401 sin sesión válida
- POST /api/generaci_n_de_material_de_repaso_con_ia/material/{id}/guardar -> 403 si cuenta no aprobada
- GET /api/generaci_n_de_material_de_repaso_con_ia/material -> lista material guardado propio, 200
### Datos
- review_materials.status 'guardado' tras guardar.
- review_materials.subject_id y source_note_ids conservados.
- review_materials.owner_user_id no nulo.
- review_materials.saved_at no nulo al guardar.
### Seguridad
- Requiere sesión válida.
- Requiere cuenta aprobada.
- Solo propietario guarda su material.
- 403 antes de 404 para material ajeno.
### Estados
- en_revision -> guardar -> guardado
- guardado -> guardar -> 409
### Tests obligatorios
- test_req_07_ac1_save_material_positive
- test_req_07_ac2_save_confirmation
- test_req_07_ac3_foreign_material_403
- test_req_07_ac4_pending_account_403
- test_req_07_ac5_cancelled_account_403
- test_req_07_ac6_deleted_account_403
- test_req_07_ac7_saved_material_listed
- test_req_07_ac8_isolation_between_accounts
- test_req_07_duplicate_save_409
- test_ui_req_07_save_material_flow
### Casos de error
- material de otra cuenta: 403 sin mutación
- material propio inexistente: 404
- material ya guardado: 409 sin duplicar
- cuenta pendiente, cancelada o eliminada: 403
- sin sesión: 401

## REQ-08: Eliminar material de repaso propio para mantener el espacio depurado.
### Criterios de aceptación (obligatorios)
- Estudiante aprobado elimina material propio y confirma la eliminación.
- Eliminar material de otra cuenta se rechaza.
- Eliminar material inexistente informa no encontrado.
- Cuenta pendiente impide eliminar material.
- Cuenta cancelada impide eliminar material.
- Cuenta eliminada impide eliminar material.
- Eliminación retira material sin afectar apuntes de origen ni otras cuentas.
### Cobertura UI obligatoria
- Vista (/material-repaso): botón 'Eliminar' consume DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id}
- Vista (/material-repaso): mensaje 'material-eliminado-ok' tras eliminación
### API
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> elimina material propio, 204
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 403 si material de otra cuenta
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 404 si material propio inexistente
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 401 sin sesión válida
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/material/{id} -> 403 si cuenta no aprobada
### Datos
- Eliminar marca deleted_at no nulo o borra fila.
- review_materials.owner_user_id no nulo.
- Apuntes de origen intactos tras eliminación.
### Seguridad
- Requiere sesión válida.
- Requiere cuenta aprobada.
- Solo propietario elimina su material.
- 403 antes de 404 para material ajeno.
### Estados
- guardado -> eliminar -> eliminado
- en_revision -> eliminar -> eliminado
### Tests obligatorios
- test_req_08_ac1_delete_own_material_positive
- test_req_08_ac2_foreign_material_403
- test_req_08_ac3_missing_material_404
- test_req_08_ac4_pending_account_403
- test_req_08_ac5_cancelled_account_403
- test_req_08_ac6_deleted_account_403
- test_req_08_ac7_notes_untouched_after_delete
- test_ui_req_08_delete_material_flow
### Casos de error
- material de otra cuenta: 403 sin mutación
- material propio inexistente: 404
- cuenta pendiente, cancelada o eliminada: 403
- sin sesión: 401

## REQ-09: Informar con claridad y orientar al estudiante cuando la generación de material de repaso no puede completarse.
### Criterios de aceptación (obligatorios)
- AC-1: Sin clave configurada, informa que no hay clave y orienta a registrarla.
- AC-2: Con clave inválida, informa que el proveedor no la acepta y orienta a reemplazarla o validarla.
- AC-3: Ante fallo de comunicación con DeepSeek, informa que no pudo generarse y orienta a reintentar.
- AC-4: Con texto insuficiente, informa que el contenido no basta y orienta a elegir apuntes con más contenido.
- AC-5: Todo aviso de fallo se emite sin exponer la API key del estudiante.
- AC-6: Cada fallo emite aviso claro y orientación, sin completar la generación solicitada.
### Cobertura UI obligatoria
- Vista (/material-repaso): panel de avisos con data-testid=aviso-generacion muestra mensaje y orientación.
- Botón Generar (data-testid=btn-generar) consume POST /api/generaci_n_de_material_de_repaso_con_ia/generar y muestra aviso.
- Enlace de orientación a /perfil/clave-deepseek cuando falta o es inválida la clave.
### API
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 409 sin clave configurada, detail en español.
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 422 clave inválida, detail en español.
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 502 fallo de comunicación con proveedor, detail en español.
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 422 texto insuficiente, detail en español.
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 201 material generado cuando todo es válido.
### Datos
- generated_materials.status en {'generado','guardado'}, no nulo.
- generated_materials.source_note_ids no nulo, lista de apuntes de origen.
- Ningún campo persiste la API key ni fragmentos de ella.
- Avisos de fallo no crean registro en generated_materials.
### Seguridad
- Requiere sesión válida; 401 sin sesión.
- Requiere cuenta aprobada; 403 si pendiente, cancelada o eliminada.
- La clave se lee del backend y nunca se devuelve en respuestas ni avisos.
- Los detail de error no incluyen el valor de la clave.
### Estados
- sin_material -> generar_sin_clave -> sin_material (409)
- sin_material -> generar_clave_invalida -> sin_material (422)
- sin_material -> generar_fallo_proveedor -> sin_material (502)
- sin_material -> generar_texto_insuficiente -> sin_material (422)
- sin_material -> generar_ok -> material_generado (201)
### Tests obligatorios
- test_req_09_ac1_sin_clave_409_sin_material
- test_req_09_ac2_clave_invalida_422_sin_material
- test_req_09_ac3_fallo_proveedor_502_sin_material
- test_req_09_ac4_texto_insuficiente_422_sin_material
- test_req_09_ac5_aviso_no_expone_clave
- test_req_09_ac6_fallo_no_completa_generacion
- test_req_09_401_sin_sesion
- test_req_09_403_cuenta_pendiente
- test_ui_req_09_aviso_sin_clave
- test_ui_req_09_aviso_clave_invalida
- test_ui_req_09_aviso_fallo_proveedor
- test_ui_req_09_aviso_texto_insuficiente
### Casos de error
- Sin clave DeepSeek configurada: 409 con detail 'No hay una clave de DeepSeek configurada. Regístrala en tu perfil.'
- Clave DeepSeek inválida: 422 con detail 'La clave de DeepSeek no es aceptada por el proveedor. Reemplázala o valídala nuevamente.'
- Fallo de comunicación con DeepSeek: 502 con detail 'No se pudo completar la generación. Reintenta más tarde.'
- Texto de apuntes insuficiente: 422 con detail 'El contenido de los apuntes es insuficiente. Selecciona apuntes con más contenido.'
- Aviso de fallo contiene la clave: Nunca; el detail no incluye el valor de la clave.
- Cuenta pendiente intenta generar: 403 sin crear material.
- Sin sesión intenta generar: 401 sin crear material.

## REQ-10: Garantizar que el material de repaso pertenezca exclusivamente a la cuenta del estudiante que lo generó.
### Criterios de aceptación (obligatorios)
- AC-1: Sin autenticación, se impide el acceso a cualquier material de repaso.
- AC-2: Con cuenta pendiente, cancelada o eliminada, se impide el acceso y toda operación del módulo.
- AC-3: El estudiante aprobado solo ve el material asociado a su propia cuenta.
- AC-4: Consultar, guardar o eliminar material de otra cuenta se rechaza.
- AC-5: El material generado queda vinculado a la materia y apuntes de origen del estudiante.
- AC-6: Se verifica autenticación, estado aprobado y pertenencia antes de cualquier operación.
### Cobertura UI obligatoria
- Vista (/material-repaso): lista data-testid=material-list muestra solo material propio.
- Botón Guardar (data-testid=btn-guardar) consume POST /api/generaci_n_de_material_de_repaso_con_ia/materiales.
- Botón Eliminar (data-testid=btn-eliminar) consume DELETE /api/generaci_n_de_material_de_repaso_con_ia/materiales/{id}.
- Vista (/material-repaso/:id): detalle data-testid=material-detalle consume GET /api/generaci_n_de_material_de_repaso_con_ia/materiales/{id}.
### API
- GET /api/generaci_n_de_material_de_repaso_con_ia/materiales -> 200 solo material propio.
- GET /api/generaci_n_de_material_de_repaso_con_ia/materiales/{id} -> 200 si es propio; 403 si es de otra cuenta.
- POST /api/generaci_n_de_material_de_repaso_con_ia/materiales -> 201 guarda material propio vinculado a materia y apuntes.
- DELETE /api/generaci_n_de_material_de_repaso_con_ia/materiales/{id} -> 204 si es propio; 403 si es de otra cuenta.
- GET /api/generaci_n_de_material_de_repaso_con_ia/materiales -> 401 sin sesión.
- GET /api/generaci_n_de_material_de_repaso_con_ia/materiales -> 403 cuenta no aprobada.
### Datos
- generated_materials.id PK autoincremental.
- generated_materials.owner_user_id FK users.id no nulo.
- generated_materials.subject_id FK subjects.id no nulo.
- generated_materials.source_note_ids no nulo, apuntes del titular.
- generated_materials.deleted_at nullable para borrado lógico.
### Seguridad
- Autorización en backend; nunca confiar en cabeceras ni localStorage.
- 401 antes de 404; 403 antes de revelar existencia de material ajeno.
- Solo el titular puede consultar, guardar o eliminar su material.
- Cuenta pendiente, cancelada o eliminada recibe 403 en toda operación.
### Estados
- material_generado -> guardar -> material_guardado
- material_guardado -> eliminar -> material_eliminado
- material_ajeno -> consultar -> rechazado (403)
- cuenta_no_aprobada -> operar -> rechazado (403)
### Tests obligatorios
- test_req_10_ac1_401_sin_sesion
- test_req_10_ac2_403_cuenta_pendiente
- test_req_10_ac2_403_cuenta_cancelada
- test_req_10_ac2_403_cuenta_eliminada
- test_req_10_ac3_lista_solo_propio
- test_req_10_ac4_403_material_ajeno_get
- test_req_10_ac4_403_material_ajeno_delete
- test_req_10_ac4_403_guardar_apuntes_ajenos
- test_req_10_ac5_vinculo_materia_apuntes
- test_req_10_ac6_404_material_propio_inexistente
- test_ui_req_10_lista_solo_propio
- test_ui_req_10_guardar_y_eliminar
### Casos de error
- Sin sesión consulta material: 401 sin datos.
- Cuenta pendiente consulta material: 403 sin datos.
- Cuenta cancelada consulta material: 403 sin datos.
- Cuenta eliminada consulta material: 403 sin datos.
- Estudiante consulta material ajeno: 403 antes de 404, sin datos.
- Estudiante guarda material con apuntes ajenos: 403 sin persistir.
- Estudiante elimina material ajeno: 403 sin borrar.
- Material propio inexistente: 404 sin datos.

## REQ-11: Proteger la clave de DeepSeek del estudiante para que nunca se exponga durante la generación de material.
### Criterios de aceptación (obligatorios)
- AC-1: La generación usa la clave del estudiante sin mostrarla completa en pantalla.
- AC-2: Confirmaciones, avisos y material generado no exponen la API key.
- AC-3: Avisos por clave inválida o no configurada no revelan el valor de la clave.
- AC-4: La API key no se expone en pantalla, confirmaciones ni material generado.
### Cobertura UI obligatoria
- Vista (/material-repaso): confirmación data-testid=confirmacion-generacion sin clave visible.
- Vista (/material-repaso): material data-testid=material-contenido sin clave visible.
- Vista (/material-repaso): aviso data-testid=aviso-generacion sin clave visible.
### API
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 201 sin clave en body.
- GET /api/generaci_n_de_material_de_repaso_con_ia/materiales/{id} -> 200 sin clave en body.
- POST /api/generaci_n_de_material_de_repaso_con_ia/generar -> 422/409/502 con detail sin clave.
### Datos
- Ninguna tabla del módulo almacena la clave en claro.
- generated_materials no incluye campos de clave.
- Logs y respuestas no contienen la clave ni fragmentos.
### Seguridad
- La clave se descifra solo en backend y no se serializa.
- Respuestas y errores se filtran para excluir la clave.
- Requiere sesión válida y cuenta aprobada.
### Estados
- generacion_iniciada -> exito -> confirmacion_sin_clave
- generacion_iniciada -> fallo -> aviso_sin_clave
### Tests obligatorios
- test_req_11_ac1_generacion_usa_clave_sin_exponerla
- test_req_11_ac2_confirmacion_sin_clave
- test_req_11_ac2_material_sin_clave
- test_req_11_ac3_aviso_clave_invalida_sin_clave
- test_req_11_ac3_aviso_sin_clave_configurada_sin_clave
- test_req_11_ac4_respuestas_y_logs_sin_clave
- test_ui_req_11_confirmacion_sin_clave
- test_ui_req_11_material_sin_clave
- test_ui_req_11_aviso_sin_clave
### Casos de error
- Respuesta exitosa contiene la clave: Nunca; body sin clave.
- Aviso de clave inválida contiene la clave: Nunca; detail sin clave.
- Material generado contiene la clave: Nunca; contenido sin clave.
- Log del backend contiene la clave: Nunca; log filtrado.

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
- E2E: sí (setup-and-login, generate-and-save-study-material, review-discard-and-delete-material, generation-failure-notices)

## Interfaz y flujos E2E
- Rutas UI: /perfil/clave-deepseek, /materias, /materias/:materiaId/apuntes, /material-repaso, /material-repaso/generar, /material-repaso/:materialId
- Flujo `setup-and-login` (REQ-10):
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup-status, method=GET)
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/setup, method=POST, body={"email": "admin@example.com", "password": "Admin1234", "full_name": "Administrador Principal"})
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/register, method=POST, body={"email": "estudiante@example.com", "password": "Estudiante1234", "full_name": "Estudiante de Prueba"})
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/login, method=POST, body={"email": "admin@example.com", "password": "Admin1234"})
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas, method=GET)
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/admin/cuentas/${studentAccountId}/aprobar, method=POST)
  - api (path=/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/auth/logout, method=POST)
  - goto (path=/login)
  - fill (label=Correo electrónico, value=estudiante@example.com)
  - fill (label=Contraseña, value=Estudiante1234)
  - click (role=button, name=Iniciar sesión)
  - expect_url (value=/espacio)
  - expect_visible (testId=espacio-estudio)
- Flujo `generate-and-save-study-material` (REQ-02):
  - api (path=/api/conexi_n_de_la_clave_de_deepseek/clave, method=POST, body={"api_key": "sk-deepseek-e2e-1234567890"})
  - api (path=/api/materias_y_apuntes_de_estudio/materias, method=POST, body={"name": "Biología Celular"})
  - api (path=/api/materias_y_apuntes_de_estudio/materias/${subjectId}/apuntes, method=POST, body={"title": "La célula y sus organelos", "content": "La célula es la unidad básica de la vida. Contiene organelos como el núcleo, las mitocondrias y el retículo endoplasmático. Las mitocondrias producen energía mediante la respiración celular. El núcleo almacena el material genético y coordina las funciones celulares.", "note_date": "2024-05-10"})
  - goto (path=/material-repaso/generar)
  - select (label=Materia, value=Biología Celular)
  - check (label=La célula y sus organelos)
  - select (label=Tipo de material, value=guia_estudio)
  - click (role=button, name=Generar material)
  - expect_visible (testId=material-generado-preview)
  - click (role=button, name=Guardar material)
  - expect_text (value=El material de repaso quedó guardado)
  - goto (path=/material-repaso)
  - expect_visible (testId=material-repaso-lista)
- Flujo `review-discard-and-delete-material` (REQ-08):
  - goto (path=/material-repaso/generar)
  - select (label=Materia, value=Biología Celular)
  - check (label=La célula y sus organelos)
  - select (label=Tipo de material, value=tarjetas_repaso)
  - click (role=button, name=Generar material)
  - expect_visible (testId=material-generado-preview)
  - click (role=button, name=Descartar material)
  - expect_text (value=El material generado fue descartado)
  - goto (path=/material-repaso)
  - click (role=button, name=Eliminar)
  - click (role=button, name=Confirmar eliminación)
  - expect_text (value=El material de repaso fue eliminado)
- Flujo `generation-failure-notices` (REQ-09):
  - api (path=/api/conexi_n_de_la_clave_de_deepseek/clave, method=DELETE)
  - goto (path=/material-repaso/generar)
  - select (label=Materia, value=Biología Celular)
  - check (label=La célula y sus organelos)
  - select (label=Tipo de material, value=cuestionario)
  - click (role=button, name=Generar material)
  - expect_text (value=No hay una clave de DeepSeek configurada)
  - expect_visible (testId=aviso-clave-no-configurada)

## Reglas transversales
- Solo estudiante autenticado y aprobado accede a su propio material
- Verificar pertenencia de apuntes y material antes de operar
- Nunca exponer la API key de DeepSeek en respuestas ni UI
- Persistencia PostgreSQL con migraciones Alembic, sin create_all
- Registrar auditoría de generaciones y fallos sin datos sensibles
