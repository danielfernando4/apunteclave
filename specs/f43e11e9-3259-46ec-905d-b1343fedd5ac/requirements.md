# Requisitos: Acceso, Perfil de Estudio y Administración de Cuentas

## Requisitos

### Requisito 1: Asistente de configuración inicial del administrador
Como Administrador inicial del espacio, quiero registrar la cuenta del administrador principal en el primer arranque del sistema, para que exista un usuario con facultades de gobierno antes de que cualquier estudiante pueda registrarse.

#### Funcionalidades
1. Cuando el sistema arranca y no existe ningún usuario administrador registrado, el sistema debe presentar el asistente de configuración inicial como único camino disponible para crear la cuenta del administrador principal.
2. Cuando el administrador inicial completa los datos requeridos del asistente (nombre, credenciales de acceso), el sistema debe crear la cuenta del administrador principal y marcarla como aprobada y activa.
3. Si el administrador inicial intenta acceder al asistente de configuración inicial cuando ya existe un usuario administrador registrado, el sistema debe impedir el acceso al asistente e informar que la configuración inicial ya fue completada.
4. Si el administrador inicial envía el formulario del asistente con campos obligatorios vacíos, el sistema debe rechazar el registro e indicar los campos faltantes.
5. Mientras no exista un usuario administrador registrado, el sistema debe impedir el registro de cuentas de estudiante y el inicio de sesión de cualquier usuario.
6. Como regla general, el sistema debe garantizar que solo exista un administrador inicial creado mediante el asistente de configuración inicial.

### Requisito 2: Registro de cuentas de estudiante
Como Estudiante, quiero crear mi cuenta con mis credenciales, para solicitar acceso a mi espacio personal de estudio dentro de ApunteClave.

#### Funcionalidades
1. Cuando un estudiante envía el formulario de registro con nombre, credenciales y datos de perfil válidos, el sistema debe crear la cuenta en estado pendiente y confirmar la recepción de la solicitud.
2. Si el estudiante intenta registrarse con un identificador de acceso ya existente en el espacio, el sistema debe rechazar el registro e informar que el identificador ya está en uso.
3. Si el estudiante envía el formulario de registro con campos obligatorios vacíos, el sistema debe rechazar el registro e indicar los campos faltantes.
4. Mientras la cuenta del estudiante permanezca en estado pendiente, el sistema debe impedir el acceso al espacio personal de estudio.
5. Como regla general, el sistema debe asociar cada cuenta de estudiante a un único identificador de acceso y a un estado de cuenta consultable.

### Requisito 3: Inicio de sesión con credenciales
Como Estudiante, quiero iniciar sesión con mis credenciales, para acceder a mi espacio personal de estudio una vez aprobada mi cuenta.

#### Funcionalidades
1. Cuando un estudiante con cuenta aprobada ingresa credenciales correctas, el sistema debe autenticarlo y habilitar el acceso a su espacio personal de estudio.
2. Si el estudiante ingresa credenciales incorrectas, el sistema debe rechazar el inicio de sesión e informar que las credenciales no son válidas, sin revelar cuál dato es incorrecto.
3. Si el estudiante con cuenta en estado pendiente intenta iniciar sesión, el sistema debe rechazar el acceso e informar que su cuenta aún no ha sido aprobada.
4. Si el estudiante con cuenta en estado cancelada o eliminada intenta iniciar sesión, el sistema debe rechazar el acceso e informar que su cuenta no está habilitada.
5. Cuando el administrador inicial ingresa credenciales correctas, el sistema debe autenticarlo y habilitar el acceso a las funciones de gobierno de cuentas.
6. Como regla general, el sistema debe validar las credenciales contra la cuenta registrada antes de conceder cualquier acceso.

### Requisito 4: Cierre de sesión seguro
Como Estudiante, quiero cerrar mi sesión de forma segura, para proteger mi contenido académico cuando dejo de usar el sistema.

#### Funcionalidades
1. Cuando el usuario autenticado solicita cerrar sesión, el sistema debe finalizar la sesión activa y revocar el acceso al espacio personal de estudio.
2. Cuando la sesión se cierra, el sistema debe impedir el acceso al contenido académico hasta que el usuario vuelva a autenticarse.
3. Si un usuario intenta acceder a una función protegida después de cerrar sesión, el sistema debe rechazar el acceso y exigir una nueva autenticación.
4. Como regla general, el sistema debe invalidar la sesión cerrada de modo que no pueda reutilizarse para acceder al contenido.

### Requisito 5: Restricción del acceso al espacio personal de estudio
Como Estudiante, quiero que mi espacio personal de estudio solo sea accesible para mi cuenta autenticada y aprobada, para garantizar que mi material académico permanezca privado.

#### Funcionalidades
1. Mientras el usuario no esté autenticado, el sistema debe impedir el acceso a cualquier espacio personal de estudio.
2. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir el acceso a su espacio personal de estudio.
3. Cuando un estudiante autenticado y aprobado accede a su espacio personal de estudio, el sistema debe mostrar únicamente el contenido asociado a su propia cuenta.
4. Si un estudiante autenticado intenta acceder al espacio personal de estudio de otra cuenta, el sistema debe rechazar el acceso.
5. Como regla general, el sistema debe verificar la autenticación y el estado aprobado de la cuenta antes de conceder acceso al espacio personal de estudio.

### Requisito 6: Actualización de perfil y preferencias de estudio
Como Estudiante, quiero mantener actualizados mi nombre, nivel educativo y materias de interés, para que mi experiencia de estudio refleje mis datos y preferencias.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado actualiza su nombre, nivel educativo o materias de interés con datos válidos, el sistema debe guardar los cambios y confirmar la actualización.
2. Si el estudiante envía la actualización de perfil con campos obligatorios vacíos, el sistema debe rechazar la actualización e indicar los campos faltantes.
3. Si el estudiante intenta modificar datos de perfil de otra cuenta, el sistema debe rechazar la operación.
4. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la actualización de su perfil y preferencias.
5. Como regla general, el sistema debe conservar los datos de perfil y preferencias de estudio asociados a la cuenta del estudiante autenticado.

### Requisito 7: Revisión y aprobación de cuentas pendientes
Como Administrador inicial del espacio, quiero revisar las cuentas de estudiante pendientes y aprobarlas, para habilitar el acceso de estudiantes legítimos a su espacio personal de estudio.

#### Funcionalidades
1. Cuando el administrador inicial consulta las cuentas registradas, el sistema debe mostrar cada cuenta de estudiante con su estado actual (pendiente, aprobada, cancelada o eliminada).
2. Cuando el administrador inicial aprueba una cuenta en estado pendiente, el sistema debe cambiar su estado a aprobada y habilitar el acceso del estudiante a su espacio personal de estudio.
3. Si el administrador inicial intenta aprobar una cuenta que no está en estado pendiente, el sistema debe rechazar la operación e informar que la cuenta no es aprobable en su estado actual.
4. Mientras una cuenta permanezca en estado pendiente, el sistema debe mantener bloqueado el acceso del estudiante a su espacio personal de estudio.
5. Como regla general, el sistema debe registrar el cambio de estado de cada cuenta al momento de la aprobación.

### Requisito 8: Cancelación de cuentas de estudiante
Como Administrador inicial del espacio, quiero cancelar cuentas de estudiante, para revocar su acceso de inmediato cuando corresponda.

#### Funcionalidades
1. Cuando el administrador inicial cancela una cuenta de estudiante, el sistema debe cambiar su estado a cancelada y revocar de inmediato el acceso al espacio personal de estudio.
2. Si el estudiante cuya cuenta fue cancelada intenta iniciar sesión o acceder a una función protegida, el sistema debe rechazar el acceso e informar que su cuenta no está habilitada.
3. Si el administrador inicial intenta cancelar una cuenta que ya está en estado cancelada o eliminada, el sistema debe rechazar la operación e informar que la cuenta no es cancelable en su estado actual.
4. Mientras la cuenta permanezca en estado cancelada, el sistema debe mantener bloqueado el acceso del estudiante a su espacio personal de estudio.
5. Como regla general, el sistema debe conservar el estado cancelada como parte del historial consultable de la cuenta.

### Requisito 9: Eliminación de cuentas de estudiante
Como Administrador inicial del espacio, quiero eliminar cuentas de estudiante, para retirar la cuenta y el contenido asociado cuando corresponda.

#### Funcionalidades
1. Cuando el administrador inicial elimina una cuenta de estudiante, el sistema debe cambiar su estado a eliminada, revocar de inmediato el acceso y retirar el contenido asociado a esa cuenta.
2. Si el estudiante cuya cuenta fue eliminada intenta iniciar sesión o acceder a una función protegida, el sistema debe rechazar el acceso e informar que su cuenta no está habilitada.
3. Si el administrador inicial intenta eliminar una cuenta que ya está en estado eliminada, el sistema debe rechazar la operación e informar que la cuenta ya fue eliminada.
4. Mientras la cuenta permanezca en estado eliminada, el sistema debe mantener bloqueado el acceso del estudiante a su espacio personal de estudio.
5. Como regla general, el sistema debe conservar el estado eliminada como parte del historial consultable de la cuenta.

### Requisito 10: Consulta del estado de las cuentas
Como Administrador inicial del espacio, quiero consultar el estado de las cuentas de estudiante registradas, para conocer en todo momento su situación dentro del espacio.

#### Funcionalidades
1. Cuando el administrador inicial consulta las cuentas registradas, el sistema debe mostrar cada cuenta de estudiante con su estado actual (pendiente, aprobada, cancelada o eliminada).
2. Si el administrador inicial consulta una cuenta que no existe en el espacio, el sistema debe informar que la cuenta no fue encontrada.
3. Mientras el usuario no esté autenticado como administrador inicial, el sistema debe impedir la consulta del estado de las cuentas de estudiante.
4. Como regla general, el sistema debe reflejar en la consulta el estado más reciente de cada cuenta de estudiante.