# Overview: Acceso, Perfil de Estudio y Administración de Cuentas

## 1. Problema
Los estudiantes que preparan exámenes acumulan apuntes dispersos en cuadernos, documentos y mensajes, sin un espacio propio y seguro donde concentrar su material de estudio. Al mismo tiempo, cualquier herramienta colaborativa o multiusuario expone el riesgo de que personas ajenas accedan al contenido académico personal si no existe un control claro de identidad y de admisión de cuentas. Sin un mecanismo que establezca quién es cada estudiante, qué espacio de estudio le pertenece y quién autoriza su entrada, el resto de las funciones del gestor de apuntes carecen de base: no habría forma de asociar materias, apuntes ni claves de IA a una persona concreta, ni de revocar el acceso cuando sea necesario. Adicionalmente, en el primer arranque del sistema no existe ningún usuario con facultades de gobierno, por lo que se requiere un mecanismo de configuración inicial que cree al administrador del espacio antes de que cualquier estudiante pueda registrarse.

## 2. Objetivo
Establecer la identidad del estudiante dentro de ApunteClave, su espacio personal de estudio y el gobierno de las cuentas, de modo que todo el contenido académico quede vinculado a una persona autenticada y aprobada. El valor de negocio es doble: por un lado, el estudiante obtiene un acceso seguro y personalizado a su espacio de estudio, con un perfil que refleja su nivel educativo y sus materias de interés; por otro, el administrador inicial ejerce el control de admisión y permanencia de las cuentas, aprobando, cancelando o eliminando estudiantes y revocando su acceso de inmediato. Este módulo constituye el área fundacional sobre la que se apoyan todas las demás áreas del producto, garantizando que solo usuarios legítimos accedan a su propio material.

## 3. Usuarios Involucrados
- **Estudiante**: Interactúa con el módulo para crear su cuenta, iniciar y cerrar sesión de forma segura, mantener actualizados sus datos de perfil y preferencias de estudio (nombre, nivel educativo, materias de interés) y acceder a su espacio personal de estudio una vez aprobada su cuenta.
- **Administrador inicial del espacio**: Interactúa con el módulo para registrarse en el primer arranque mediante el asistente de configuración inicial, revisar las cuentas de estudiante pendientes, aprobarlas para habilitar el acceso, y cancelar o eliminar cuentas cuando corresponda, consultando en todo momento el estado de cada cuenta.

## 4. Alcance
### Incluye
- Asistente de configuración inicial (Setup Wizard) que se presenta en el primer arranque, cuando aún no existe ningún usuario administrador, para registrar la cuenta del administrador principal del espacio.
- Registro de cuentas de estudiante con sus credenciales, quedando la cuenta en estado pendiente hasta la aprobación del administrador.
- Autenticación de usuarios mediante inicio de sesión con credenciales y cierre de sesión seguro que protege el acceso al contenido hasta una nueva autenticación.
- Gobierno de cuentas por parte del administrador inicial: revisión de cuentas pendientes, aprobación para habilitar el acceso al espacio personal de estudio, cancelación y eliminación de cuentas de estudiante, con revocación inmediata del acceso y retiro del contenido asociado según corresponda.
- Consulta del estado de las cuentas de estudiante registradas en el espacio (pendiente, aprobada, cancelada o eliminada).
- Actualización de los datos de perfil y preferencias de estudio del estudiante (nombre, nivel educativo, materias de interés) para personalizar su experiencia.
- Restricción del acceso al espacio personal de estudio a las cuentas autenticadas y aprobadas.

### Excluye
- La creación, edición, organización y búsqueda de materias y apuntes de estudio, que pertenecen al área de Materias y Apuntes de Estudio.
- El registro, validación, reemplazo, revocación y consulta de consumo de la API key de DeepSeek, que pertenece al área de Conexión de la Clave de DeepSeek.
- La generación de guías de estudio, conceptos clave, cuestionarios y tarjetas de repaso con inteligencia artificial, que pertenece al área de Generación de Material de Repaso con IA.
- La gestión de roles adicionales distintos del administrador inicial y del estudiante, así como la administración delegada o multiusuario del gobierno de cuentas.
- La recuperación de contraseñas, la verificación por correo electrónico y cualquier integración con proveedores de identidad externos.
- La facturación, suscripciones o cobros asociados a las cuentas.

## 5. Dependencias y Restricciones
- **Upstream**: Ninguna. Este es un módulo fundacional.