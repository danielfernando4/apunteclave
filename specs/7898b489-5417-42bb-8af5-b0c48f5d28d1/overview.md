# Overview: Materias y Apuntes de Estudio

## 1. Problema
Los estudiantes acumulan apuntes de clase dispersos en cuadernos, documentos sueltos y aplicaciones genéricas que no responden a su lógica de estudio. Esta dispersión provoca pérdida de material, duplicidad de notas, dificultad para localizar un tema concreto antes de un examen y desorden entre asignaturas. Sin una estructura por materias ni una búsqueda efectiva, el estudiante invierte tiempo en reorganizar en lugar de repasar, y el material que debería servir de base para el estudio queda inutilizable o inaccesible.

## 2. Objetivo
Proveer al estudiante un espacio personal donde organice su material académico en materias y mantenga apuntes y resúmenes ordenados, editables y localizables. El valor de negocio es convertir el contenido disperso en una base de estudio estructurada y confiable: cada materia agrupa sus apuntes, cada apunte es corregible y ampliable, y la búsqueda por materia o palabra clave permite recuperar lo necesario en segundos. Este módulo constituye el corazón operativo de ApunteClave y el insumo textual sobre el que se apoyarán las capacidades de generación de material de repaso.

## 3. Usuarios Involucrados
- **Estudiante**: interactúa con el módulo para crear y estructurar sus materias, registrar, editar y eliminar sus apuntes, y localizar contenido por materia o palabra clave. Obtiene un espacio de estudio privado, ordenado y siempre disponible dentro de su cuenta aprobada.

## 4. Alcance
### Incluye
- Creación de materias dentro del espacio personal del estudiante autenticado y aprobado.
- Renombrado de materias existentes para ajustar su denominación.
- Eliminación de materias, con la definición del comportamiento del sistema sobre los apuntes que contienen.
- Registro de apuntes de clase dentro de una materia, con título, contenido y fecha.
- Edición del contenido de un apunte existente para corregirlo o ampliarlo.
- Eliminación de apuntes, retirándolos del espacio de estudio del estudiante.
- Búsqueda y filtrado de apuntes por materia y por palabra clave.
- Garantía de que cada materia y apunte pertenece exclusivamente a la cuenta del estudiante autenticado y aprobado que lo creó.

### Excluye
- Registro, autenticación, aprobación y administración de cuentas de estudiante (pertenece a Acceso, Perfil de Estudio y Administración de Cuentas).
- Actualización de perfil y preferencias de estudio del estudiante.
- Configuración, validación, reemplazo o revocación de la API key de DeepSeek.
- Generación de guías de estudio, conceptos clave, cuestionarios o tarjetas de repaso mediante inteligencia artificial.
- Edición colaborativa, compartición de materias o apuntes entre cuentas y cualquier forma de acceso multiusuario al mismo contenido.
- Adjuntar archivos, imágenes o material multimedia a los apuntes.
- Versionado o historial de cambios del contenido de los apuntes.
- Sincronización con servicios externos de almacenamiento o calendarios.

## 5. Dependencias y Restricciones
- **Upstream**: **Acceso, Perfil de Estudio y Administración de Cuentas**. Este módulo requiere la identidad autenticada y aprobada del estudiante para asociar cada materia y apunte a su espacio personal, impedir el acceso a contenido de otras cuentas y respetar la revocación de acceso cuando la cuenta sea cancelada o eliminada. Sin esa identidad y estado de cuenta válidos, no es posible crear ni consultar materias y apuntes.