# Requisitos: Materias y Apuntes de Estudio

## Requisitos

### Requisito 1: Creación de materias
Como Estudiante, quiero crear materias dentro de mi espacio personal de estudio, para agrupar y organizar los apuntes de cada asignatura.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado registra una materia con un nombre válido, el sistema debe crear la materia y asociarla exclusivamente a la cuenta de ese estudiante.
2. Si el estudiante envía el registro de una materia con el nombre vacío, el sistema debe rechazar la creación e indicar que el nombre de la materia es obligatorio.
3. Si el estudiante ya tiene una materia con el mismo nombre en su espacio personal, el sistema debe rechazar la creación e informar que ya existe una materia con esa denominación.
4. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la creación de materias.
5. Como regla general, el sistema debe conservar cada materia creada dentro del espacio personal del estudiante que la registró.

### Requisito 2: Renombrado de materias
Como Estudiante, quiero renombrar mis materias existentes, para ajustar su denominación cuando cambie el nombre de la asignatura o mi forma de organizarla.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado modifica el nombre de una materia propia con un nombre válido, el sistema debe guardar el nuevo nombre y confirmar la actualización.
2. Si el estudiante envía el renombrado con el nombre vacío, el sistema debe rechazar la operación e indicar que el nombre de la materia es obligatorio.
3. Si el estudiante intenta renombrar una materia de modo que coincida con el nombre de otra materia de su propio espacio, el sistema debe rechazar la operación e informar que ya existe una materia con esa denominación.
4. Si el estudiante intenta renombrar una materia que no pertenece a su cuenta, el sistema debe rechazar la operación.
5. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir el renombrado de materias.
6. Como regla general, el sistema debe conservar los apuntes asociados a la materia cuando esta cambia de nombre.

### Requisito 3: Eliminación de materias
Como Estudiante, quiero eliminar materias de mi espacio personal, para retirar asignaturas que ya no necesito y mantener mi material ordenado.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado elimina una materia propia, el sistema debe retirar la materia de su espacio personal y eliminar junto con ella todos los apuntes que contenía.
2. Cuando el estudiante solicita eliminar una materia que contiene apuntes, el sistema debe informar previamente que la eliminación retirará también los apuntes asociados antes de confirmar la operación.
3. Si el estudiante intenta eliminar una materia que no pertenece a su cuenta, el sistema debe rechazar la operación.
4. Si el estudiante intenta eliminar una materia que ya no existe en su espacio, el sistema debe informar que la materia no fue encontrada.
5. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la eliminación de materias.
6. Como regla general, el sistema debe retirar del espacio personal del estudiante la materia eliminada y sus apuntes asociados, sin afectar materias ni apuntes de otras cuentas.

### Requisito 4: Registro de apuntes de clase
Como Estudiante, quiero registrar apuntes dentro de una materia, para conservar el contenido de mis clases y resúmenes de forma estructurada.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado registra un apunte con título, contenido y fecha dentro de una materia propia, el sistema debe crear el apunte y asociarlo a esa materia y a la cuenta del estudiante.
2. Si el estudiante envía el registro de un apunte con el título o el contenido vacíos, el sistema debe rechazar la creación e indicar los campos faltantes.
3. Si el estudiante intenta registrar un apunte en una materia que no pertenece a su cuenta, el sistema debe rechazar la operación.
4. Si el estudiante intenta registrar un apunte en una materia que no existe en su espacio, el sistema debe informar que la materia no fue encontrada.
5. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir el registro de apuntes.
6. Como regla general, el sistema debe conservar cada apunte dentro de la materia en la que fue registrado y con la fecha indicada por el estudiante.

### Requisito 5: Edición de apuntes
Como Estudiante, quiero editar el contenido de mis apuntes existentes, para corregirlos o ampliarlos cuando lo necesite.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado modifica el título, el contenido o la fecha de un apunte propio con datos válidos, el sistema debe guardar los cambios y confirmar la actualización.
2. Si el estudiante envía la edición con el título o el contenido vacíos, el sistema debe rechazar la actualización e indicar los campos faltantes.
3. Si el estudiante intenta editar un apunte que no pertenece a su cuenta, el sistema debe rechazar la operación.
4. Si el estudiante intenta editar un apunte que ya no existe en su espacio, el sistema debe informar que el apunte no fue encontrado.
5. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la edición de apuntes.
6. Como regla general, el sistema debe conservar el apunte editado dentro de la misma materia en la que estaba registrado.

### Requisito 6: Eliminación de apuntes
Como Estudiante, quiero eliminar apuntes de mi espacio personal, para retirar contenido que ya no necesito y mantener mis materias depuradas.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado elimina un apunte propio, el sistema debe retirarlo de su espacio de estudio y confirmar la eliminación.
2. Si el estudiante intenta eliminar un apunte que no pertenece a su cuenta, el sistema debe rechazar la operación.
3. Si el estudiante intenta eliminar un apunte que ya no existe en su espacio, el sistema debe informar que el apunte no fue encontrado.
4. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la eliminación de apuntes.
5. Como regla general, el sistema debe retirar del espacio personal del estudiante el apunte eliminado sin afectar los demás apuntes de la materia ni el contenido de otras cuentas.

### Requisito 7: Búsqueda y filtrado de apuntes
Como Estudiante, quiero buscar y filtrar mis apuntes por materia o por palabra clave, para localizar el contenido que necesito repasar en segundos.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado busca apuntes por palabra clave, el sistema debe devolver los apuntes propios cuyo título o contenido contenga la palabra clave indicada.
2. Cuando el estudiante autenticado y aprobado filtra apuntes por una materia propia, el sistema debe devolver únicamente los apuntes asociados a esa materia.
3. Cuando el estudiante autenticado y aprobado combina el filtro por materia con una palabra clave, el sistema debe devolver únicamente los apuntes de esa materia que coincidan con la palabra clave.
4. Si la búsqueda o el filtro no arrojan coincidencias, el sistema debe informar que no se encontraron apuntes con los criterios indicados.
5. Si el estudiante intenta filtrar por una materia que no pertenece a su cuenta, el sistema debe rechazar la operación.
6. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la búsqueda y el filtrado de apuntes.
7. Como regla general, el sistema debe limitar los resultados de búsqueda y filtrado al contenido del espacio personal del estudiante autenticado y aprobado.

### Requisito 8: Privacidad y pertenencia del contenido académico
Como Estudiante, quiero que mis materias y apuntes pertenezcan exclusivamente a mi cuenta, para garantizar que mi material académico permanezca privado.

#### Funcionalidades
1. Mientras el usuario no esté autenticado, el sistema debe impedir el acceso a cualquier materia o apunte.
2. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir el acceso a sus materias y apuntes.
3. Cuando el estudiante autenticado y aprobado consulta sus materias y apuntes, el sistema debe mostrar únicamente el contenido asociado a su propia cuenta.
4. Si un estudiante autenticado intenta consultar, modificar o eliminar una materia o un apunte de otra cuenta, el sistema debe rechazar la operación.
5. Cuando la cuenta de un estudiante es eliminada, el sistema debe retirar las materias y apuntes asociados a esa cuenta.
6. Como regla general, el sistema debe verificar la autenticación, el estado aprobado de la cuenta y la pertenencia del contenido antes de conceder cualquier operación sobre materias y apuntes.