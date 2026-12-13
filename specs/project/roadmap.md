<h1>Roadmap: ApunteClave</h1>
<h2>1. Visión General de la Solución</h2>
<p>ApunteClave es un gestor de apuntes y resúmenes de estudio que permite a los estudiantes crear, organizar, editar y eliminar notas de clase agrupadas por materias, y convertir ese texto en material de repaso útil mediante inteligencia artificial activada con la API key propia de DeepSeek del estudiante. El sistema resuelve el problema de los apuntes dispersos y la preparación manual de exámenes, ofreciendo guías de estudio estructuradas, conceptos clave, cuestionarios y tarjetas de repaso generadas a partir del contenido guardado, con un modelo de pago por consumo directo sin suscripciones ni intermediarios.</p>
<p>La estrategia de descomposición se organiza en cuatro áreas de valor que respetan el ciclo de vida natural del estudiante: primero el acceso, el perfil de estudio y la administración de cuentas, luego el catálogo de materias y apuntes, después la conexión segura de la clave de DeepSeek, y finalmente la generación de material de repaso con inteligencia artificial. Cada área entrega un tramo operativo completo y verificable, de modo que el estudiante obtiene valor incremental sin depender de funciones que aún no existen.</p>
<hr>
<h2>2. Áreas Funcionales del Sistema (Specs)</h2>
<h3>1. Acceso, Perfil de Estudio y Administración de Cuentas</h3>
<ul>
<li><strong>Propósito:</strong> Establecer la identidad del estudiante dentro de ApunteClave, su espacio personal de estudio y el gobierno de las cuentas mediante un administrador inicial que aprueba, cancela o elimina las cuentas de estudiante. Es el área fundacional sobre la que se apoyan todas las demás.</li>
<li><strong>Usuarios Clave:</strong> Estudiante (usuario principal), administrador inicial del espacio.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>Primer Uso (Setup Wizard): El sistema presenta un asistente de configuración inicial para registrar la cuenta del administrador principal en el primer arranque, cuando aún no existe ningún usuario administrador.</li>
<li>El estudiante crea su cuenta e inicia sesión con sus credenciales; la cuenta queda en estado pendiente hasta que el administrador la apruebe.</li>
<li>El administrador revisa las cuentas de estudiante pendientes y las aprueba para habilitar el acceso al espacio personal de estudio.</li>
<li>El administrador cancela o elimina cuentas de estudiante, y el sistema revoca de inmediato el acceso y retira el contenido asociado según corresponda.</li>
<li>El estudiante actualiza sus datos de perfil y preferencias de estudio (nombre, nivel educativo, materias de interés) para personalizar su experiencia.</li>
<li>El estudiante cierra sesión y el sistema protege el acceso a su contenido hasta una nueva autenticación.</li>
<li>El administrador inicial gestiona las cuentas de estudiante registradas en el espacio y consulta su estado (pendiente, aprobada, cancelada o eliminada).</li>
</ul>
</li>
<li><strong>Dependencias:</strong> Ninguna (Área Fundacional de partida).</li>
</ul>
<h3>2. Materias y Apuntes de Estudio</h3>
<ul>
<li><strong>Propósito:</strong> Permitir al estudiante organizar su material de estudio en materias y mantener sus apuntes y resúmenes ordenados, editables y localizables. Es el corazón operativo del gestor de apuntes.</li>
<li><strong>Usuarios Clave:</strong> Estudiante.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante crea, renombra y elimina materias para estructurar su material por asignatura o tema.</li>
<li>El estudiante registra un nuevo apunte de clase dentro de una materia, con título, contenido y fecha.</li>
<li>El estudiante edita el contenido de un apunte existente para corregirlo o ampliarlo.</li>
<li>El estudiante elimina apuntes que ya no necesita y el sistema los retira de su espacio de estudio.</li>
<li>El estudiante busca y filtra sus apuntes por materia o palabra clave para localizar rápidamente lo que necesita repasar.</li>
</ul>
</li>
<li><strong>Dependencias:</strong><ul>
<li><strong>Acceso, Perfil de Estudio y Administración de Cuentas:</strong> Requiere la identidad autenticada y aprobada del estudiante para asociar cada materia y apunte a su espacio personal y garantizar que solo él acceda a su contenido.</li>
</ul>
</li>
</ul>
<h3>3. Conexión de la Clave de DeepSeek</h3>
<ul>
<li><strong>Propósito:</strong> Permitir al estudiante configurar y validar su propia API key de DeepSeek para habilitar las funciones de inteligencia artificial, con control y transparencia sobre el consumo asociado, protegiendo la clave en todo momento.</li>
<li><strong>Usuarios Clave:</strong> Estudiante.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante registra su API key de DeepSeek en su perfil y el sistema la almacena de forma protegida sin exponerla en pantalla.</li>
<li>El estudiante valida la clave configurada y el sistema confirma si es válida y está operativa para las funciones de IA.</li>
<li>El estudiante consulta el estado de su conexión (clave activa, inválida o no configurada) y recibe orientación para corregirla.</li>
<li>El estudiante reemplaza o revoca su clave cuando lo desee, y el sistema deja de usarla de inmediato.</li>
<li>El estudiante revisa la información de consumo asociado a su clave para mantener el control del gasto directo.</li>
</ul>
</li>
<li><strong>Dependencias:</strong><ul>
<li><strong>Acceso, Perfil de Estudio y Administración de Cuentas:</strong> Requiere la cuenta autenticada y aprobada del estudiante para asociar la clave a su perfil y protegerla dentro de su espacio personal.</li>
</ul>
</li>
</ul>
<h3>4. Generación de Material de Repaso con IA</h3>
<ul>
<li><strong>Propósito:</strong> Transformar los apuntes guardados en material de estudio estructurado —guías de estudio, conceptos clave, cuestionarios y tarjetas de repaso— usando la clave de DeepSeek del estudiante, para que repase y se autoevalúe de forma eficiente antes de los exámenes.</li>
<li><strong>Usuarios Clave:</strong> Estudiante.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante selecciona uno o varios apuntes de una materia y genera una guía de estudio estructurada a partir de su texto.</li>
<li>El estudiante solicita la extracción de los conceptos clave de un tema para priorizar su estudio en lo esencial.</li>
<li>El estudiante genera cuestionarios de autoevaluación a partir de sus apuntes y responde las preguntas para medir su comprensión.</li>
<li>El estudiante genera tarjetas de repaso a partir del texto guardado y las consulta para practicar antes del examen.</li>
<li>El estudiante revisa, guarda y elimina el material de repaso generado, manteniéndolo vinculado a la materia y apuntes de origen.</li>
<li>El estudiante recibe avisos claros cuando la generación no puede completarse por clave inválida, falta de conexión o texto insuficiente, con orientación para resolverlo.</li>
</ul>
</li>
<li><strong>Dependencias:</strong><ul>
<li><strong>Materias y Apuntes de Estudio:</strong> Requiere los apuntes guardados por materia, que son la fuente de texto para generar guías, conceptos, cuestionarios y tarjetas.</li>
<li><strong>Conexión de la Clave de DeepSeek:</strong> Requiere la clave válida y activa del estudiante para ejecutar las funciones de inteligencia artificial y controlar el consumo asociado.</li>
</ul>
</li>
</ul>
<hr>
<h2>3. Secuencia de Hitos de Implementación</h2>
<table>
<thead>
<tr>
<th>Área Funcional</th>
<th>Áreas Previas Requeridas</th>
<th>Justificación de Negocio</th>
</tr>
</thead>
<tbody><tr>
<td>Acceso, Perfil de Estudio y Administración de Cuentas</td>
<td>Ninguna</td>
<td>Área fundacional y base de partida: establece la identidad del estudiante, su espacio personal y el gobierno de cuentas mediante el administrador inicial</td>
</tr>
<tr>
<td>Materias y Apuntes de Estudio</td>
<td>Acceso, Perfil de Estudio y Administración de Cuentas</td>
<td>Requiere la cuenta autenticada y aprobada del estudiante para asociar materias y apuntes a su espacio personal</td>
</tr>
<tr>
<td>Conexión de la Clave de DeepSeek</td>
<td>Acceso, Perfil de Estudio y Administración de Cuentas</td>
<td>Requiere el perfil aprobado del estudiante para asociar y proteger su API key de DeepSeek</td>
</tr>
<tr>
<td>Generación de Material de Repaso con IA</td>
<td>Materias y Apuntes de Estudio; Conexión de la Clave de DeepSeek</td>
<td>Requiere los apuntes guardados como fuente de texto y la clave válida del estudiante para ejecutar la generación con IA</td>
</tr>
</tbody></table>