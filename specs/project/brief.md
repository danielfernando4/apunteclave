# ApunteClave

## Resumen Ejecutivo
ApunteClave es un gestor de apuntes y resúmenes de estudio que permite a estudiantes crear, organizar, editar y eliminar notas de clase por materias, e integrar inteligencia artificial mediante su propia API key de DeepSeek. Resuelve el problema de los apuntes desordenados y la preparación manual de exámenes, transformando el texto guardado en guías de estudio estructuradas, conceptos clave y cuestionarios o tarjetas de repaso automáticas, con un modelo de pago por consumo directo sin suscripciones ni intermediarios.

## Problema
Los estudiantes acumulan apuntes de clase dispersos, incompletos y sin estructura, lo que dificulta repasar y preparar exámenes de forma eficiente. Las herramientas existentes suelen imponer suscripciones mensuales, no permiten controlar el costo real del uso de IA o no ofrecen un flujo que conecte los apuntes con la generación automática de material de repaso. Además, muchas soluciones obligan a cargar contenido en servicios cerrados sin que el estudiante gestione su propia clave de API, lo que limita la transparencia de costos y la portabilidad de su información.

## Público Objetivo
- **Estudiantes universitarios**: Necesitan organizar apuntes de múltiples materias y generar material de repaso rápido antes de exámenes, con control del gasto en IA y sin ataduras a suscripciones.
- **Estudiantes de secundaria y preparatoria con carga de exámenes**: Requieren convertir notas de clase en guías y cuestionarios para estudiar de forma autónoma, con una interfaz simple y bajo costo.
- **Estudiantes autodidactas y de cursos en línea**: Acumulan material de distintas fuentes y necesitan estructurarlo por temas, extraer conceptos clave y autoevaluarse con tarjetas de repaso generadas a partir de su propio texto.

## Propuesta de Valor
ApunteClave combina un gestor de apuntes por materias con IA activada por la API key propia del estudiante (DeepSeek), de modo que paga únicamente por el consumo directo, sin intermediarios ni suscripciones mensuales. El estudiante mantiene el control de su clave y de su contenido, mientras la aplicación automatiza la conversión de apuntes desordenados en guías de estudio estructuradas, la extracción de conceptos importantes y la generación de cuestionarios y tarjetas de repaso a partir del texto guardado.

## Capacidades Clave
1. **Gestión de apuntes por materias**: Crear, organizar, editar y eliminar notas de clase agrupadas por materia, con una estructura clara para localizar y mantener el contenido.
2. **Conexión de API key de DeepSeek**: Configurar y validar la clave propia del estudiante para habilitar las funciones de inteligencia artificial, con control del consumo asociado.
3. **Generación de guías de estudio estructuradas**: Transformar apuntes desordenados en guías organizadas y listas para repasar a partir del texto guardado.
4. **Extracción de conceptos clave**: Identificar y destacar los conceptos más importantes de cada tema para priorizar el estudio.
5. **Generación automática de cuestionarios y tarjetas de repaso**: Producir cuestionarios y tarjetas de repaso a partir de los apuntes para autoevaluación y preparación de exámenes.
6. **Control de costos por consumo directo**: Modelo sin suscripciones mensuales ni intermediarios, donde el estudiante asume únicamente el consumo de su API key.

## Casos de Uso Principales
- Cuando el estudiante tiene apuntes dispersos de una materia, puede organizarlos y editarlos por materia en ApunteClave para mantener su material de estudio ordenado y accesible.
- Cuando se acerca un examen, el estudiante puede conectar su API key de DeepSeek y convertir sus apuntes en una guía de estudio estructurada para repasar de forma eficiente.
- Cuando necesita autoevaluarse, el estudiante puede generar cuestionarios y tarjetas de repaso automáticamente a partir del texto guardado para medir su comprensión antes del examen.
- Cuando requiere priorizar temas, el estudiante puede extraer los conceptos más importantes de cada tema para enfocar su estudio en lo esencial.

## Alcance

### Incluye
- Creación, organización, edición y eliminación de apuntes y resúmenes de estudio por materias.
- Configuración y uso de la API key propia de DeepSeek para habilitar las funciones de IA.
- Conversión de apuntes en guías de estudio estructuradas.
- Extracción de conceptos más importantes por tema.
- Generación automática de cuestionarios y tarjetas de repaso a partir del texto guardado.
- Modelo de pago por consumo directo de la API, sin suscripciones ni intermediarios.

### Excluye
- Suscripciones mensuales, planes de pago gestionados por la aplicación o intermediación de la facturación de IA.
- Proveedores de IA distintos de DeepSeek en la versión inicial.
- Funciones colaborativas, compartición entre usuarios o edición multiusuario de apuntes.
- Gestión de cuentas institucionales, integraciones con plataformas educativas o sincronización con calendarios.

### Supuestos y Dependencias
- El estudiante cuenta con una API key válida de DeepSeek y acepta el consumo asociado a su uso.
- La disponibilidad, latencia y calidad de las respuestas de IA dependen del servicio de DeepSeek y de la clave del estudiante.
- El estudiante dispone de conexión a internet para usar las funciones de IA.
- El texto de los apuntes es legible y suficiente para que la IA genere guías, conceptos y cuestionarios útiles.

## Restricciones
- El costo de las funciones de IA recae directamente en el estudiante según el consumo de su API key de DeepSeek; la aplicación no absorbe ni intermedia ese costo.
- La funcionalidad de IA está limitada a las capacidades y políticas del proveedor DeepSeek y a la validez de la clave configurada.
- El producto debe proteger la API key del estudiante y no exponerla ni almacenarla de forma insegura.
- El alcance inicial se limita a la gestión individual de apuntes por materias, sin funciones colaborativas ni multiusuario.