# Requisitos: Conexión de la Clave de DeepSeek

## Requisitos

### Requisito 1: Registro protegido de la API key de DeepSeek
Como Estudiante, quiero registrar mi propia API key de DeepSeek en mi perfil, para habilitar las funciones de inteligencia artificial de ApunteClave con mi propia clave.

#### Funcionalidades
1. Cuando un estudiante autenticado y aprobado envía su API key de DeepSeek, el sistema debe asociarla a su propia cuenta y confirmar que la clave quedó registrada.
2. Cuando el estudiante registra su API key, el sistema debe almacenarla de forma protegida, sin mostrarla completa en pantalla ni en las confirmaciones posteriores.
3. Si el estudiante envía el registro de la API key con el campo vacío, el sistema debe rechazar el registro e indicar que la clave es obligatoria.
4. Si un usuario no autenticado o con cuenta en estado pendiente, cancelada o eliminada intenta registrar una API key, el sistema debe rechazar la operación.
5. Si un estudiante intenta registrar una API key sobre la cuenta de otro estudiante, el sistema debe rechazar la operación.
6. Mientras el estudiante ya tenga una API key registrada, el sistema debe impedir un segundo registro directo y ofrecer el reemplazo como camino para cambiarla.
7. Como regla general, el sistema debe asociar cada API key registrada a una única cuenta de estudiante autenticado y aprobado.

### Requisito 2: Validación de la clave configurada
Como Estudiante, quiero validar mi API key de DeepSeek, para confirmar que es válida y está operativa antes de usar las funciones de inteligencia artificial.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado solicita validar su API key registrada, el sistema debe verificar la clave contra el proveedor DeepSeek e informar si es válida y está operativa.
2. Cuando la validación resulta exitosa, el sistema debe marcar la conexión como activa y confirmar al estudiante que la clave está lista para usarse.
3. Si la validación determina que la clave no es válida, el sistema debe marcar la conexión como inválida e informar que la clave no es aceptada por el proveedor.
4. Si el estudiante solicita validar una clave cuando no tiene ninguna registrada, el sistema debe informar que no hay clave configurada y orientarlo a registrarla.
5. Si la validación no puede completarse por un problema de comunicación con el proveedor, el sistema debe informar que la validación no pudo realizarse y conservar el estado anterior de la conexión.
6. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la validación de su clave.
7. Como regla general, el sistema debe registrar el resultado de cada validación para reflejarlo en el estado de la conexión.

### Requisito 3: Consulta del estado de la conexión
Como Estudiante, quiero consultar el estado de mi conexión con DeepSeek, para saber si mi clave está activa, inválida o no configurada y cómo corregirla.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado consulta el estado de su conexión, el sistema debe mostrar si su clave está activa, inválida o no configurada.
2. Cuando el estado de la conexión sea inválida, el sistema debe mostrar una orientación para corregirla, indicando que debe reemplazar o validar nuevamente la clave.
3. Cuando el estado de la conexión sea no configurada, el sistema debe mostrar una orientación para registrar una API key.
4. Si un usuario no autenticado intenta consultar el estado de la conexión, el sistema debe rechazar el acceso.
5. Si un estudiante intenta consultar el estado de la conexión de otra cuenta, el sistema debe rechazar el acceso.
6. Como regla general, el sistema debe reflejar en la consulta el estado más reciente de la conexión del estudiante autenticado.

### Requisito 4: Reemplazo de la clave configurada
Como Estudiante, quiero reemplazar mi API key de DeepSeek por una nueva, para actualizarla cuando la anterior deje de ser válida o quiera usar otra.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado envía una nueva API key para reemplazar la existente, el sistema debe sustituir la clave anterior y confirmar el reemplazo.
2. Cuando el reemplazo se completa, el sistema debe almacenar la nueva clave con la misma protección que el registro inicial y sin mostrarla completa en pantalla.
3. Cuando el reemplazo se completa, el sistema debe dejar la conexión en estado pendiente de validación hasta que el estudiante valide la nueva clave.
4. Si el estudiante envía el reemplazo con el campo vacío, el sistema debe rechazar la operación e indicar que la clave es obligatoria.
5. Si el estudiante intenta reemplazar la clave cuando no tiene ninguna registrada, el sistema debe informar que no hay clave configurada y orientarlo a registrarla.
6. Si un estudiante intenta reemplazar la clave de otra cuenta, el sistema debe rechazar la operación.
7. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir el reemplazo de su clave.
8. Como regla general, el sistema debe conservar una única clave vigente por cuenta de estudiante tras cada reemplazo.

### Requisito 5: Revocación de la clave
Como Estudiante, quiero revocar mi API key de DeepSeek, para dejar de usarla de inmediato cuando lo decida.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado solicita revocar su API key, el sistema debe eliminar la clave asociada a su cuenta y dejar de usarla de inmediato.
2. Cuando la revocación se completa, el sistema debe dejar la conexión en estado no configurada y confirmar al estudiante que la clave fue revocada.
3. Si el estudiante solicita revocar su clave cuando no tiene ninguna registrada, el sistema debe informar que no hay clave configurada para revocar.
4. Si un estudiante intenta revocar la clave de otra cuenta, el sistema debe rechazar la operación.
5. Mientras la cuenta del estudiante esté en estado pendiente, cancelada o eliminada, el sistema debe impedir la revocación de su clave.
6. Como regla general, el sistema debe garantizar que, tras la revocación, ninguna función de inteligencia artificial utilice la clave revocada.

### Requisito 6: Consulta del consumo asociado a la clave
Como Estudiante, quiero revisar la información de consumo asociada a mi API key de DeepSeek, para mantener el control y la transparencia sobre mi gasto directo.

#### Funcionalidades
1. Cuando el estudiante autenticado y aprobado consulta el consumo de su clave, el sistema debe mostrar la información de consumo asociada a su propia clave.
2. Cuando el estudiante no tiene una clave configurada, el sistema debe informar que no hay consumo asociado disponible y orientarlo a registrar una clave.
3. Si un usuario no autenticado intenta consultar el consumo, el sistema debe rechazar el acceso.
4. Si un estudiante intenta consultar el consumo de la clave de otra cuenta, el sistema debe rechazar el acceso.
5. Si la información de consumo no puede obtenerse por un problema de comunicación con el proveedor, el sistema debe informar que el consumo no pudo consultarse en ese momento.
6. Como regla general, el sistema debe mostrar el consumo únicamente al titular de la clave y sin exponer la clave completa en la consulta.