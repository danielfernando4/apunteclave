# Overview: Conexión de la Clave de DeepSeek

## 1. Problema
Los estudiantes que desean aprovechar las funciones de inteligencia artificial de ApunteClave necesitan una forma segura y transparente de conectar su propia API key de DeepSeek. Sin un mecanismo dedicado, la clave quedaría expuesta en el cliente, sin validación previa y sin visibilidad sobre el consumo asociado, lo que generaría desconfianza, errores difíciles de diagnosticar y pérdida de control sobre el gasto directo. El módulo resuelve la ausencia de un espacio protegido donde el estudiante registre, valide, consulte, reemplace o revoque su clave, y donde pueda revisar el consumo derivado de su uso.

## 2. Objetivo
Proporcionar al estudiante un mecanismo confiable para configurar y administrar su API key de DeepSeek dentro de su perfil, garantizando que la clave se almacene de forma protegida, que su validez pueda verificarse antes de usar las funciones de IA y que el estudiante mantenga control y transparencia sobre el consumo asociado. El valor de negocio es habilitar el modelo de pago por consumo directo sin intermediarios, reduciendo la fricción de configuración y aumentando la confianza del estudiante en el uso de la inteligencia artificial sobre su material de estudio.

## 3. Usuarios Involucrados
- **Estudiante**: Interactúa con el módulo para registrar su API key de DeepSeek, validarla, consultar el estado de su conexión, reemplazarla o revocarla cuando lo desee, y revisar el consumo asociado. Su beneficio es habilitar las funciones de IA con su propia clave, manteniendo control y transparencia sobre el gasto.

## 4. Alcance
### Incluye
- Registro de la API key de DeepSeek por parte del estudiante autenticado y aprobado, con almacenamiento protegido y sin exposición de la clave en pantalla.
- Validación de la clave configurada para confirmar si es válida y está operativa para las funciones de IA.
- Consulta del estado de la conexión (clave activa, inválida o no configurada) con orientación para corregirla.
- Reemplazo de la clave configurada por una nueva, con la misma protección y validación.
- Revocación de la clave, dejando de usarla de inmediato.
- Consulta de la información de consumo asociado a la clave del estudiante para mantener el control del gasto directo.
- Asociación de la clave al perfil del estudiante autenticado y aprobado, garantizando que solo él acceda a su configuración.

### Excluye
- La generación de guías de estudio, conceptos clave, cuestionarios y tarjetas de repaso con IA (corresponde al módulo Generación de Material de Repaso con IA).
- La gestión de materias y apuntes de estudio.
- El registro, inicio de sesión, aprobación, cancelación o eliminación de cuentas de estudiante (corresponde al módulo Acceso, Perfil de Estudio y Administración de Cuentas).
- La administración de claves de DeepSeek de otros estudiantes o cualquier función de gobierno de cuentas.
- La facturación, cobro o gestión de pagos a DeepSeek; el consumo es directo entre el estudiante y el proveedor.
- La configuración de parámetros avanzados del proveedor de IA más allá de la clave y su estado.

## 5. Dependencias y Restricciones
- **Upstream**: Acceso, Perfil de Estudio y Administración de Cuentas. Este módulo requiere la cuenta autenticada y aprobada del estudiante para asociar la clave a su perfil, protegerla dentro de su espacio personal y garantizar que solo el titular acceda a su configuración y consumo.