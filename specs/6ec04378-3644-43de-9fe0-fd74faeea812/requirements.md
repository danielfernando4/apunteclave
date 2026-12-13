# Requisitos: Generación de Material de Repaso con IA

## Requisitos

### Requisito 1: Selección de apuntes como fuente de generación
Como Estudiante, quiero seleccionar uno o varios apuntes de una materia propia como fuente de texto, para indicar sobre qué contenido se generará el material de repaso.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado selecciona uno o varios apuntes de una materia propia, el sistema debe registrar esa selección como fuente de texto para la generación solicitada.
2. Cuando el estudiante selecciona apuntes de una materia propia, el sistema debe mostrar únicamente los apuntes asociados a su propia cuenta.
3. Si el estudiante intenta seleccionar un apunte que no pertenece a su cuenta, el sistema debe rechazar la operación.
4. Si el estudiante intenta seleccionar un apunte que ya no existe en su espacio, el sistema debe informar que el apunte no fue encontrado.
5. Si el estudiante no selecciona ningún apunte e intenta iniciar una generación, el sistema debe rechazar la solicitud e indicar que debe seleccionar al menos un apunte.
6. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la selección de apuntes para generación.
7. Como regla general, el sistema debe limitar la selección de apuntes al contenido del espacio personal del estudiante autenticado y aprobado.

### Requisito 2: Generación de guías de estudio
Como Estudiante, quiero generar una guía de estudio estructurada a partir de mis apuntes seleccionados, para repasar el contenido de forma organizada y priorizada.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado solicita generar una guía de estudio sobre apuntes propios seleccionados, el sistema debe producir una guía estructurada a partir del texto de esos apuntes usando la clave de DeepSeek del estudiante.
2. Cuando la generación de la guía se completa, el sistema debe presentar el material generado al estudiante para su revisión antes de conservarlo.
3. Si el texto de los apuntes seleccionados resulta insuficiente para generar la guía, el sistema debe informar que el contenido no es suficiente y orientar al estudiante a seleccionar apuntes con más contenido.
4. Si la generación no puede completarse por una clave inválida o no configurada, el sistema debe emitir el aviso correspondiente y no completar la generación.
5. Si la generación no puede completarse por un problema de comunicación con el proveedor DeepSeek, el sistema debe informar que la generación no pudo realizarse y orientar al estudiante a reintentar.
6. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la generación de guías de estudio.
7. Como regla general, el sistema debe generar la guía únicamente a partir de apuntes que pertenezcan al estudiante autenticado y aprobado.

### Requisito 3: Extracción de conceptos clave
Como Estudiante, quiero extraer los conceptos clave de un tema a partir de mis apuntes, para priorizar el estudio en lo esencial.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado solicita extraer conceptos clave sobre apuntes propios seleccionados, el sistema debe producir una lista de conceptos clave a partir del texto de esos apuntes usando la clave de DeepSeek del estudiante.
2. Cuando la extracción se completa, el sistema debe presentar los conceptos clave generados al estudiante para su revisión antes de conservarlos.
3. Si el texto de los apuntes seleccionados resulta insuficiente para extraer conceptos clave, el sistema debe informar que el contenido no es suficiente y orientar al estudiante a seleccionar apuntes con más contenido.
4. Si la extracción no puede completarse por una clave inválida o no configurada, el sistema debe emitir el aviso correspondiente y no completar la extracción.
5. Si la extracción no puede completarse por un problema de comunicación con el proveedor DeepSeek, el sistema debe informar que la extracción no pudo realizarse y orientar al estudiante a reintentar.
6. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la extracción de conceptos clave.
7. Como regla general, el sistema debe extraer los conceptos clave únicamente a partir de apuntes que pertenezcan al estudiante autenticado y aprobado.

### Requisito 4: Generación de cuestionarios de autoevaluación
Como Estudiante, quiero generar un cuestionario de autoevaluación a partir de mis apuntes, para medir mi comprensión antes del examen.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado solicita generar un cuestionario de autoevaluación sobre apuntes propios seleccionados, el sistema debe producir preguntas a partir del texto de esos apuntes usando la clave de DeepSeek del estudiante.
2. Cuando la generación del cuestionario se completa, el sistema debe presentar las preguntas generadas al estudiante para su revisión antes de conservarlas.
3. Cuando el estudiante responde las preguntas del cuestionario, el sistema debe permitirle responderlas para medir su comprensión, sin calificar automáticamente su rendimiento.
4. Si el texto de los apuntes seleccionados resulta insuficiente para generar el cuestionario, el sistema debe informar que el contenido no es suficiente y orientar al estudiante a seleccionar apuntes con más contenido.
5. Si la generación no puede completarse por una clave inválida o no configurada, el sistema debe emitir el aviso correspondiente y no completar la generación.
6. Si la generación no puede completarse por un problema de comunicación con el proveedor DeepSeek, el sistema debe informar que la generación no pudo realizarse y orientar al estudiante a reintentar.
7. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la generación de cuestionarios.
8. Como regla general, el sistema debe generar el cuestionario únicamente a partir de apuntes que pertenezcan al estudiante autenticado y aprobado.

### Requisito 5: Generación de tarjetas de repaso
Como Estudiante, quiero generar tarjetas de repaso a partir de mi texto guardado, para practicar antes del examen.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado solicita generar tarjetas de repaso sobre apuntes propios seleccionados, el sistema debe producir tarjetas a partir del texto de esos apuntes usando la clave de DeepSeek del estudiante.
2. Cuando la generación de las tarjetas se completa, el sistema debe presentar las tarjetas generadas al estudiante para su revisión antes de conservarlas.
3. Cuando el estudiante consulta las tarjetas de repaso generadas, el sistema debe permitirle practicar con ellas antes del examen.
4. Si el texto de los apuntes seleccionados resulta insuficiente para generar las tarjetas, el sistema debe informar que el contenido no es suficiente y orientar al estudiante a seleccionar apuntes con más contenido.
5. Si la generación no puede completarse por una clave inválida o no configurada, el sistema debe emitir el aviso correspondiente y no completar la generación.
6. Si la generación no puede completarse por un problema de comunicación con el proveedor DeepSeek, el sistema debe informar que la generación no pudo realizarse y orientar al estudiante a reintentar.
7. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la generación de tarjetas de repaso.
8. Como regla general, el sistema debe generar las tarjetas únicamente a partir de apuntes que pertenezcan al estudiante autenticado y aprobado.

### Requisito 6: Revisión del material generado
Como Estudiante, quiero revisar el material generado antes de conservarlo, para decidir si lo guardo o lo descarto.

#### Funcionalidades
1. Cuando el sistema completa una generación de material de repaso, el sistema debe presentar el material generado al estudiante para su revisión antes de conservarlo.
2. Mientras el material generado esté en revisión, el sistema debe mantenerlo disponible para que el estudiante decida guardarlo o descartarlo.
3. Cuando el estudiante descarta el material generado durante la revisión, el sistema debe retirarlo sin conservarlo en su espacio personal.
4. Si el estudiante intenta revisar material generado que no pertenece a su cuenta, el sistema debe rechazar la operación.
5. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la revisión del material generado.
6. Como regla general, el sistema debe permitir la revisión del material generado únicamente al estudiante que lo generó.

### Requisito 7: Guardado del material de repaso generado
Como Estudiante, quiero guardar el material de repaso que revisé y aprobé, para conservarlo vinculado a mi materia y a mis apuntes de origen.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado guarda el material de repaso generado, el sistema debe conservarlo vinculado a la materia y a los apuntes de origen del estudiante que lo generó.
2. Cuando el guardado se completa, el sistema debe confirmar al estudiante que el material de repaso quedó guardado.
3. Si el estudiante intenta guardar material de repaso generado que no pertenece a su cuenta, el sistema debe rechazar la operación.
4. Si el estudiante intenta guardar material de repaso cuando su cuenta está en estado pendiente, cancelada o eliminada, el sistema debe rechazar la operación.
5. Mientras el material de repaso esté guardado, el sistema debe permitir al estudiante consultarlo dentro de su espacio personal.
6. Como regla general, el sistema debe conservar cada material de repaso guardado dentro del espacio personal del estudiante que lo generó, sin afectar el contenido de otras cuentas.

### Requisito 8: Eliminación del material de repaso generado
Como Estudiante, quiero eliminar el material de repaso que ya no necesito, para mantener mi espacio de estudio depurado.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado elimina un material de repaso propio, el sistema debe retirarlo de su espacio personal y confirmar la eliminación.
2. Si el estudiante intenta eliminar material de repaso que no pertenece a su cuenta, el sistema debe rechazar la operación.
3. Si el estudiante intenta eliminar material de repaso que ya no existe en su espacio, el sistema debe informar que el material no fue encontrado.
4. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la eliminación de material de repaso.
5. Como regla general, el sistema debe retirar del espacio personal del estudiante el material de repaso eliminado sin afectar los apuntes de origen ni el contenido de otras cuentas.

### Requisito 9: Avisos ante fallos de generación
Como Estudiante, quiero recibir avisos claros y orientación cuando la generación no puede completarse, para entender qué ocurrió y cómo resolverlo.

#### Funcionalidades
1. Si la generación no puede completarse porque la clave de DeepSeek no está configurada, el sistema debe informar que no hay clave configurada y orientar al estudiante a registrarla.
2. Si la generación no puede completarse porque la clave de DeepSeek es inválida, el sistema debe informar que la clave no es aceptada por el proveedor y orientar al estudiante a reemplazarla o validarla nuevamente.
3. Si la generación no puede completarse por un problema de comunicación con el proveedor DeepSeek, el sistema debe informar que la generación no pudo realizarse y orientar al estudiante a reintentar.
4. Si la generación no puede completarse porque el texto de los apuntes seleccionados es insuficiente, el sistema debe informar que el contenido no es suficiente y orientar al estudiante a seleccionar apuntes con más contenido.
5. Cuando el sistema emite un aviso de fallo de generación, el sistema debe hacerlo sin exponer la API key del estudiante en el mensaje.
6. Como regla general, el sistema debe emitir un aviso claro y una orientación de resolución ante cada fallo de generación, sin completar la generación solicitada.

### Requisito 10: Privacidad y pertenencia del material de repaso
Como Estudiante, quiero que mi material de repaso pertenezca exclusivamente a mi cuenta, para garantizar que mi contenido académico permanezca privado.

#### Funcionalidades
1. Mientras el usuario no esté autenticado, el sistema debe impedir el acceso a cualquier material de repaso.
2. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir el acceso a su material de repaso y la ejecución de cualquier operación del módulo.
3. Cuando el estudiante autenticado y aprobado consulta su material de repaso, el sistema debe mostrar únicamente el material asociado a su propia cuenta.
4. Si un estudiante autenticado intenta consultar, guardar o eliminar material de repaso de otra cuenta, el sistema debe rechazar la operación.
5. Cuando el sistema genera material de repaso, el sistema debe vincularlo a la materia y a los apuntes de origen del estudiante que lo generó.
6. Como regla general, el sistema debe verificar la autenticación, el estado aprobado de la cuenta y la pertenencia del contenido antes de conceder cualquier operación sobre el material de repaso.

### Requisito 11: Protección de la clave de DeepSeek durante la generación
Como Estudiante, quiero que mi clave de DeepSeek no se exponga durante la generación de material, para mantener la seguridad de mi credencial.

#### Funcionalidades
1. Cuando el sistema ejecuta una generación de material de repaso, el sistema debe usar la clave de DeepSeek del estudiante sin mostrarla completa en pantalla.
2. Cuando el sistema emite confirmaciones, avisos o el material generado, el sistema debe hacerlo sin exponer la API key del estudiante.
3. Si la generación no puede completarse por una clave inválida o no configurada, el sistema debe emitir el aviso correspondiente sin revelar el valor de la clave.
4. Como regla general, el sistema debe garantizar que la API key del estudiante no se exponga en pantalla, en confirmaciones ni en el material generado.