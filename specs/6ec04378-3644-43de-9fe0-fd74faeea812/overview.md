# Overview: Generación de Material de Repaso con IA

## 1. Problema
El estudiante de ApunteClave acumula apuntes y resúmenes de clase organizados por materias, pero ese material permanece como texto plano que debe releer y procesar manualmente para preparar sus exámenes. La elaboración de guías de estudio, la identificación de conceptos esenciales, la redacción de preguntas de autoevaluación y la confección de tarjetas de repaso consumen tiempo y dependen de la capacidad de síntesis del propio estudiante, lo que provoca repasos desordenados, contenido poco priorizado y una preparación desigual entre asignaturas. Sin una herramienta que transforme automáticamente sus apuntes en material de repaso estructurado, el valor del contenido guardado queda desaprovechado y el estudiante llega al examen sin una autoevaluación efectiva.

## 2. Objetivo
Transformar los apuntes guardados por el estudiante en material de estudio estructurado —guías de estudio, conceptos clave, cuestionarios de autoevaluación y tarjetas de repaso— mediante el uso de su propia clave de DeepSeek, de modo que repase y se autoevalúe de forma eficiente antes de los exámenes. El valor de negocio que aporta este módulo es convertir el gestor de apuntes en una herramienta activa de preparación de exámenes, cerrando el ciclo de vida del estudiante: organizar, generar, repasar y autoevaluarse, con control directo del consumo de IA y sin intermediarios ni suscripciones.

## 3. Usuarios Involucrados
- **Estudiante**: Es el único actor de este módulo. Interactúa con él para seleccionar sus apuntes, generar material de repaso a partir de su texto, revisarlo, guardarlo o eliminarlo, y recibir avisos claros cuando la generación no puede completarse. Obtiene como beneficio un repaso priorizado y una autoevaluación efectiva sin elaborar el material manualmente.

## 4. Alcance
### Incluye
- Selección de uno o varios apuntes de una materia propia como fuente de texto para la generación.
- Generación de guías de estudio estructuradas a partir del texto de los apuntes seleccionados.
- Extracción de conceptos clave de un tema para priorizar el estudio en lo esencial.
- Generación de cuestionarios de autoevaluación a partir de los apuntes, con preguntas que el estudiante responde para medir su comprensión.
- Generación de tarjetas de repaso a partir del texto guardado, consultables para practicar antes del examen.
- Revisión del material generado antes de conservarlo.
- Guardado del material de repaso generado, manteniéndolo vinculado a la materia y a los apuntes de origen.
- Eliminación del material de repaso generado por el propio estudiante.
- Avisos claros y orientación al estudiante cuando la generación no puede completarse por clave inválida, falta de conexión con el proveedor o texto insuficiente.
- Restricción de todas las operaciones del módulo al estudiante autenticado y aprobado, garantizando que solo acceda a su propio material y a sus propios apuntes.

### Excluye
- La creación, edición, renombrado y eliminación de materias y apuntes, que pertenecen al módulo Materias y Apuntes de Estudio.
- El registro, validación, reemplazo, revocación y consulta de consumo de la API key de DeepSeek, que pertenecen al módulo Conexión de la Clave de DeepSeek.
- La autenticación, el registro de cuentas, la aprobación, cancelación o eliminación de cuentas de estudiante y la gestión del perfil, que pertenecen al módulo Acceso, Perfil de Estudio y Administración de Cuentas.
- La facturación, cobro o intermediación del consumo de IA: el estudiante paga directamente a DeepSeek con su propia clave.
- La edición manual del contenido generado por la IA más allá de su revisión, guardado y eliminación.
- La corrección automática de las respuestas del estudiante a los cuestionarios ni la calificación del rendimiento académico.
- La exportación del material de repaso a formatos externos o su compartición con otros usuarios.
- La definición de los modelos de IA, prompts o parámetros técnicos internos de generación.

## 5. Dependencias y Restricciones
- **Upstream**:
  - **Materias y Apuntes de Estudio**: Requiere los apuntes guardados por materia, que constituyen la fuente de texto para generar guías, conceptos, cuestionarios y tarjetas, y la pertenencia de esos apuntes a la cuenta del estudiante.
  - **Conexión de la Clave de DeepSeek**: Requiere la clave válida y activa del estudiante para ejecutar las funciones de inteligencia artificial y controlar el consumo asociado; ante clave inválida o no configurada, el módulo debe emitir los avisos correspondientes sin completar la generación.
- **Restricciones**:
  - Todas las operaciones del módulo exigen un estudiante autenticado y con cuenta en estado aprobado; las cuentas pendientes, canceladas o eliminadas no pueden generar, guardar ni eliminar material de repaso.
  - El material de repaso generado debe quedar vinculado a la materia y a los apuntes de origen del estudiante que lo generó, y solo ese estudiante puede consultarlo, guardarlo o eliminarlo.
  - La generación depende de la disponibilidad del proveedor DeepSeek; los fallos de comunicación deben comunicarse al estudiante con orientación para resolverlos, sin exponer la clave.
  - El módulo no debe exponer la API key del estudiante en pantalla, en confirmaciones ni en el material generado.
  - El consumo de IA se realiza con la clave propia del estudiante, por lo que el módulo debe respetar el control y la transparencia del gasto directo definidos en el módulo upstream.