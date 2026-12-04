[[TOC]]

# 1. Introducción

## 1.1. ¿Qué es Psicograma?

**Psicograma** es una aplicación web que apoya al psicólogo en la aplicación del test proyectivo **Persona bajo la lluvia (PBLL)** y en la elaboración de su informe. El paciente dibuja en una tablet con lápiz digital; el sistema registra no solo el dibujo terminado, sino **el proceso del trazo**: el orden de los trazos, los tiempos, las pausas, la presión y los borrados. Mientras tanto, el psicólogo observa el dibujo en vivo desde su computadora y registra sus observaciones.

Al terminar la sesión, el sistema calcula siete medidas objetivas del dibujo, propone indicadores del manual, presenta un checklist de los 183 indicadores para que el profesional los verifique y genera un **borrador de informe de nueve secciones** que el psicólogo revisa, corrige y valida.

> **Importante.** Psicograma **no emite diagnósticos**. Todo lo que propone son datos y sugerencias que el psicólogo acepta o rechaza. La sección de conclusiones del informe siempre la escribe el profesional.

## 1.2. A quién está dirigido este manual

| Usuario | Qué hace en el sistema | Capítulos que le interesan |
|---|---|---|
| **Examinador** (psicólogo) | Registra pacientes, agenda citas, conduce la sesión, verifica indicadores y valida el informe | Todos |
| **Paciente** | Solo dibuja en la tablet; no maneja la aplicación | Capítulo 6 (para que el examinador sepa qué verá el paciente) |

## 1.3. Convenciones de este manual

- Los nombres de botones y opciones aparecen en **negrita**, tal como se ven en pantalla.
- Las rutas del menú se escriben así: **Sesiones → Nueva sesión**.
- Los recuadros sombreados contienen advertencias o recomendaciones.

# 2. Requisitos y acceso

## 2.1. Equipos necesarios

| Equipo | Uso | Requisito |
|---|---|---|
| Computadora | Interfaz del examinador | Navegador actualizado (Google Chrome recomendado), pantalla de 1366 × 768 o mayor, micrófono si se grabará audio |
| Tablet con lápiz digital | Interfaz del paciente | Navegador actualizado; se recomienda lápiz con sensibilidad a la presión |
| Red | Comunicación entre ambos equipos | Conexión a internet estable; durante la sesión, ambos equipos deben estar conectados |

## 2.2. Cómo ingresar a la aplicación

1. Abra el navegador y escriba la dirección de Psicograma que le entregó el administrador. ==[COMPLETAR: dirección web del sistema cuando se despliegue; en el entorno de demostración es http://localhost:5173]==
2. Se mostrará la pantalla de **inicio de sesión**.

![Pantalla de inicio de sesión](img/capturas/00-login.png){w=13}

## 2.3. Crear una cuenta profesional

1. En la pantalla de inicio, elija **Crear cuenta profesional**.
2. Escriba su **Nombre completo**, su **Correo electrónico** y una **Contraseña**.
3. Pulse **Crear cuenta**. El sistema crea automáticamente su perfil profesional.
4. Después ingrese a **Ajustes** para completar su número de colegiatura y su especialidad (ver capítulo 10).

## 2.4. Iniciar y cerrar sesión

1. Escriba su **Correo electrónico** y su **Contraseña**.
2. Pulse **Iniciar sesión**. Ingresará al **Dashboard**.
3. Para salir, pulse **Cerrar sesión** en la esquina inferior izquierda del menú.

> Cada examinador ve **únicamente sus propios pacientes, sesiones e informes**. Nadie más puede consultarlos, ni siquiera otro usuario del mismo centro.

## 2.5. La pantalla principal y el menú

El menú lateral, a la izquierda, está siempre visible y da acceso a todos los módulos:

| Opción | Para qué sirve |
|---|---|
| **Dashboard** | Resumen de su actividad: sesiones, informes pendientes y próximas citas |
| **Pacientes** | Registrar, buscar y consultar pacientes |
| **Tests** | Catálogo de tests proyectivos disponibles |
| **Citas** | Agenda de citas (con sincronización opcional a Google Calendar) |
| **Sesiones** | Historial de sesiones y creación de nuevas |
| **Informes** | Borradores e informes validados |
| **Ajustes** | Perfil profesional y conexión con Google Calendar |

# 3. Dashboard

El **Dashboard** es la primera pantalla después de ingresar. Muestra un saludo, cuatro indicadores de su actividad, las sesiones recientes y las próximas citas.

![Dashboard del examinador](img/capturas/01-dashboard.jpg)

| Elemento | Descripción |
|---|---|
| Indicadores | **Sesiones esta semana**, **Informes pendientes**, **Pacientes activos** y **Tiempo prom. por informe** |
| Sesiones recientes | Las últimas sesiones con su estado; el botón de cada fila cambia según el estado (**Ver análisis**, **Revisar**, **Ver detalle**) |
| Próximas citas | Las citas agendadas más cercanas |

> El indicador **Tiempo prom. por informe** muestra «--» mientras no existan informes validados.

# 4. Gestión de pacientes

## 4.1. Listado de pacientes

Ingrese a **Pacientes**. Verá la tabla con todos sus pacientes: nombre, documento, edad, última evaluación, número de evaluaciones y estado.

![Listado de pacientes](img/capturas/02-listado-pacientes.jpg)

- Para **buscar**, escriba el nombre o el número de documento en el cuadro **Buscar por nombre o documento...**.
- Use los **filtros** de la parte superior: **Todos**, **Con evaluación pendiente**, **Menores de edad** y **Este mes**.
- El estado **Pendiente** indica que el paciente tiene un informe por terminar; **Al día**, que no tiene pendientes.
- Use las flechas **‹ ›** para cambiar de página.

## 4.2. Registrar un paciente

1. En **Pacientes**, pulse **Nuevo paciente**.
2. Complete el formulario:

| Campo | Obligatorio | Indicaciones |
|---|---|---|
| Nombre completo | Sí | Nombres y apellidos |
| Número de documento | Sí | DNI u otro documento. No puede repetirse entre sus pacientes |
| Fecha de nacimiento | Sí | No puede ser una fecha futura |
| Sexo | Sí | Masculino, Femenino u otra opción disponible |

3. Pulse **Registrar paciente**. El paciente aparecerá en el listado.

> Si el sistema indica que el documento **ya está registrado**, ese paciente ya existe en su lista: búsquelo en lugar de crearlo otra vez.

## 4.3. Editar un paciente

En el listado, pulse **Editar** en la fila del paciente, corrija los datos y guarde los cambios.

## 4.4. Ficha del paciente

En el listado, pulse **Ver**. La ficha tiene tres pestañas:

| Pestaña | Contenido |
|---|---|
| Datos generales | Datos del paciente y notas personales |
| Historial de evaluaciones | Todas sus sesiones con la fecha, el test, el estado y el botón **Abrir** |
| Informes | Informes generados para este paciente |

![Ficha del paciente](img/capturas/03-ficha-paciente.jpg)

Desde la ficha puede pulsar **+ Iniciar nueva evaluación** para crear una sesión con este paciente ya seleccionado.

> Las **Notas personales** se guardan solo en el navegador del equipo que está usando. No aparecerán si ingresa desde otra computadora.

## 4.5. Desactivar o anonimizar un paciente

| Acción | Qué hace | Cuándo usarla |
|---|---|---|
| **Desactivar** | Baja lógica: el paciente deja de aparecer como activo, pero su historial se conserva. Se revierte con **Reactivar** | Cuando el paciente ya no se atiende |
| **Anonimizar** | Reemplaza sus datos personales para que no sea identificable | Solo cuando el titular de los datos lo solicita |

> La anonimización **no se puede deshacer**: el sistema pide confirmación antes de aplicarla. Úsela solo con la solicitud del paciente.

# 5. Citas y catálogo de tests

## 5.1. Catálogo de tests

En **Tests** se muestran los instrumentos del sistema. Actualmente está disponible la **Persona bajo la lluvia (PBLL)**, con 183 indicadores; Casa-Árbol-Persona, Dibujo de la Familia y Dibujo de la Figura Humana aparecen como «Próximamente».

![Catálogo de tests proyectivos](img/capturas/04-catalogo-tests.jpg)

## 5.2. Agendar una cita

1. Ingrese a **Citas** y pulse **Nueva cita**.
2. Elija el **Paciente** y el **Test**, la **Fecha**, la **Hora** y la **Duración**.
3. Si lo desea, escriba una **Nota** (es interna: no se envía a Google).
4. Guarde la cita. Aparecerá en la lista **Próximas**.

> El sistema **no permite** dos citas suyas en horarios que se crucen. Si eso ocurre, le mostrará el horario con el que choca para que elija otro.

Si tiene conectado Google Calendar (capítulo 10), la cita aparece también en su calendario. Por privacidad, el evento de Google solo lleva **las iniciales del paciente**.

## 5.3. Iniciar una sesión desde una cita

El día de la cita, pulse **Iniciar sesión** en la fila de la cita. El sistema abre el asistente de nueva sesión con el paciente y el test ya elegidos. Si la sesión ya fue creada, el botón dice **Abrir sesión**.

Para anular una cita, pulse **Cancelar**: el horario queda libre otra vez.

# 6. Nueva sesión de evaluación

## 6.1. Asistente de tres pasos

Ingrese a **Sesiones → Nueva sesión** (o use **+ Iniciar nueva evaluación** desde la ficha del paciente). El asistente tiene tres pasos.

**Paso 1 — Paciente.** Busque y seleccione al paciente.

![Paso 1: selección del paciente](img/capturas/05-nueva-sesion-paso1-paciente.jpg)

**Paso 2 — Test.** Seleccione **Persona bajo la lluvia**.

![Paso 2: selección del test](img/capturas/06-nueva-sesion-paso2-test.jpg)

**Paso 3 — Consentimiento informado.**

1. Lea al paciente (o a su apoderado) el texto del consentimiento.
2. Marque las tres autorizaciones: **grabación de audio**, **almacenamiento digital del dibujo** y **tratamiento confidencial de los datos**.
3. Pida al paciente o a su apoderado que **firme** en el recuadro. Si se equivoca, use **Limpiar firma**.
4. Pulse **Comenzar sesión →**.

![Paso 3: consentimiento firmado](img/capturas/08-nueva-sesion-paso3-consentimiento-firmado.jpg)

> **Sin las tres autorizaciones y la firma, el botón Comenzar sesión no se activa.** Si el paciente es menor de edad, firma su apoderado o tutor legal, presentando su identificación.

## 6.2. Conectar la tablet del paciente

Al comenzar, el examinador pasa a la pantalla de **sesión en vivo**, que mostrará «Esperando tablet» y una tarjeta con el enlace para la tablet.

![Sesión en vivo esperando la tablet](img/capturas/09-sesion-en-vivo-esperando-tablet.jpg)

1. En la tablet, abra el navegador e ingrese a Psicograma con **la misma cuenta del examinador**.
2. Abra el enlace que muestra la tarjeta, o simplemente la dirección **/sesion/activa**, que siempre entra a la sesión que está lista.
3. Cuando la tablet se conecte, la pantalla del examinador mostrará **Tablet conectada**.
4. Entregue la tablet al paciente en posición **horizontal**, como indica el manual del test.

# 7. Lo que ve el paciente en la tablet

La interfaz del paciente es deliberadamente mínima: en un test proyectivo, cualquier estímulo adicional (colores, guías, mensajes) contamina lo que se interpreta.

## 7.1. Bienvenida y consigna

El paciente ve la consigna exacta del manual, **«Dibuje una persona bajo la lluvia»**, y un único botón: **Comenzar**. Al pulsarlo empieza a contar el tiempo de la sesión.

![Bienvenida del paciente con la consigna](img/capturas/11-paciente-bienvenida.jpg)

## 7.2. Lienzo de dibujo

El paciente dibuja sobre una hoja en blanco. Solo dispone de cuatro herramientas:

| Herramienta | Función |
|---|---|
| Lápiz | Dibujar (se recomienda el lápiz digital) |
| Borrador | Borrar partes del dibujo; cada borrado se registra |
| Deshacer | Quitar el último trazo |
| **Terminé** | Indicar que terminó el dibujo |

![Lienzo de dibujo del paciente](img/capturas/12-paciente-lienzo.jpg)

- Si el paciente **gira la hoja**, el sistema lo respeta y lo registra como dato.
- Con lápiz digital, el sistema **ignora el apoyo de la palma** sobre la pantalla.

## 7.3. Terminar y cierre

Al pulsar **Terminé**, el sistema pregunta **«¿Terminaste tu dibujo?»** para evitar cierres accidentales. Al confirmar, el dibujo se guarda y aparece una pantalla de agradecimiento, sin ningún resultado.

![Confirmación de fin del dibujo](img/capturas/13-paciente-confirmacion-termine.jpg){w=12}

![Pantalla de cierre del paciente](img/capturas/14-paciente-cierre.jpg){w=12}

# 8. Sesión en vivo (examinador)

Mientras el paciente dibuja, el examinador observa todo desde su computadora.

![Sesión en vivo con el espejo del dibujo y las métricas](img/capturas/10-sesion-en-vivo-con-espejo-y-metricas.jpg)

| Zona de la pantalla | Contenido |
|---|---|
| Cabecera | Paciente, test, cronómetro, estado de la grabación y botones **Cancelar sesión** y **Finalizar sesión** |
| Dibujo en tiempo real | Copia exacta de lo que el paciente dibuja, trazo a trazo; indica si la tablet está conectada y la orientación de la hoja |
| Guion PBLL | Indicaciones del protocolo por etapa (Preparación, Consigna, Ejecución, Cierre) y qué responder ante situaciones frecuentes, según el manual |
| Métricas en vivo | Tiempo transcurrido, latencia de inicio, número de trazos, presión promedio, pausas, borrados y área ocupada; se actualizan cada 2 segundos |

## 8.1. Marcas rápidas y observaciones

Debajo del guion están las **marcas rápidas**. Con un clic registran un hecho y el minuto en que ocurrió: *Pausa prolongada*, *Uso del borrador*, *Comentario espontáneo*, *Muestra inseguridad*, *Preguntó por el paraguas* y *Rotó la hoja*. También puede marcar las **actitudes** observadas y escribir notas.

## 8.2. Grabación de audio

Si el consentimiento autorizó el audio, la grabación **empieza sola con el primer trazo** del paciente. El examinador puede detenerla o reanudarla con el botón del micrófono. Al terminar, el audio se transcribe automáticamente.

> Si el consentimiento **no** autorizó el audio, el sistema no graba.

## 8.3. Finalizar o cancelar

- Cuando el paciente pulsa **Terminé**, el examinador recibe el aviso. Pulse **Finalizar sesión** para cerrarla.
- **Cancelar sesión** detiene la evaluación y conserva el registro como «cancelada».

> Una sesión finalizada **no se puede reabrir**. Finalícela solo cuando el paciente haya terminado.

# 9. Análisis e informe

## 9.1. Observaciones posteriores a la sesión

Después de finalizar, el sistema muestra la **línea de tiempo** de la sesión con el reproductor de audio y la transcripción por segmentos. Revise y complete sus observaciones, y pulse **Continuar al análisis**.

![Observaciones post-sesión y transcripción](img/capturas/15-observaciones-post-sesion.jpg)

## 9.2. Pantalla de análisis

Pulse **Analizar dibujo**. A la izquierda verá el dibujo original y a la derecha tres pestañas.

**Pestaña Medición objetiva.** Las siete medidas calculadas del trazo, cada una con la sección del manual a la que corresponde.

![Medición objetiva del dibujo](img/capturas/16-analisis-medicion-objetiva.jpg)

**Pestaña Elementos detectados.** Las **sugerencias del sistema**: indicadores que las reglas detectaron en el trazo, con su nivel de confianza (alto, medio o bajo). Para cada uno pulse **✓** para aceptarlo o **✗** para rechazarlo.

![Sugerencias del sistema](img/capturas/17-analisis-elementos-detectados.jpg)

**Pestaña Verificación profesional.** Checklist de los indicadores que requieren su observación directa, organizados por las secciones del manual. Despliegue cada sección y marque los indicadores presentes en el dibujo. La barra de **Progreso general** muestra cuántos lleva revisados.

![Verificación profesional por secciones](img/capturas/19-verificacion-seccion-expandida.jpg)

Pulse **Guardar verificación** para guardar su avance. Puede volver más tarde: lo ya validado no se pierde aunque vuelva a analizar el dibujo.

## 9.3. Generar el borrador del informe

Cuando termine la verificación, pulse **Generar informe**. El sistema arma un borrador de nueve secciones a partir de los datos de la sesión y de los indicadores que usted validó.

| N.º | Sección | Cómo se llena |
|---|---|---|
| 1 | Datos de identificación | Automático |
| 2 | Motivo de evaluación | Lo escribe el examinador |
| 3 | Instrumento aplicado | Automático |
| 4 | Condiciones de administración | Automático |
| 5 | Descripción del dibujo | Redacción asistida a partir de las medidas |
| 6 | Observaciones conductuales | Automático (marcas, actitudes, notas y verbalizaciones) |
| 7 | Indicadores de recursos expresivos | Redacción asistida a partir de los indicadores validados |
| 8 | Indicadores de contenido | Redacción asistida a partir de los indicadores validados |
| 9 | Conclusiones del profesional | **Siempre las escribe el psicólogo** |

> Si el servicio de redacción no responde, el informe se genera igual y el sistema le avisa qué secciones quedaron pendientes para que las complete.

## 9.4. Editar y validar el informe

![Editor del informe](img/capturas/20-editor-informe-inicio.jpg)

1. Revise cada sección en el editor. A la izquierda está el índice: las secciones **vacías se marcan en ámbar**.
2. Corrija o complete el texto directamente. **Cada sección se guarda sola.**
3. Escriba las **Conclusiones del profesional** (sección 9). Si el sistema dejó una sugerencia de recomendaciones, revísela: mientras no lo haga, no podrá validar.
4. Cuando todas las secciones estén completas, pulse **Validar informe**. El informe queda firmado con su nombre, su colegiatura y la fecha.

> Un informe validado ya no se edita. Valídelo solo cuando esté conforme con el contenido.

## 9.5. Descargar el PDF y consultar informes

- En un informe validado aparece el botón **Descargar PDF**.
- En **Informes** encontrará todos sus borradores e informes validados, con búsqueda y filtros por estado.
- En la ficha de cada paciente, la pestaña **Informes** muestra su historial.

![Listado de informes](img/capturas/23-listado-informes.jpg)

## 9.6. Historial de sesiones

En **Sesiones** está el historial completo, con búsqueda y filtros por estado. El botón de cada fila lleva a la acción que corresponde: continuar la sesión, ver el análisis o revisar el informe.

![Historial de sesiones](img/capturas/22-listado-sesiones.jpg)

| Estado | Significado |
|---|---|
| Por configurar | Sesión creada, falta el consentimiento |
| Esperando consentimiento | Sesión preparada, esperando el consentimiento o que el paciente empiece |
| En curso | El paciente está dibujando |
| Completada | Sesión finalizada; lista para análisis e informe |
| Cancelada | Sesión anulada; el registro se conserva |

# 10. Ajustes

En **Ajustes** se configura el perfil profesional y la conexión con Google Calendar.

![Pantalla de ajustes](img/capturas/24-ajustes.jpg)

## 10.1. Perfil profesional

Complete su **Nombre completo**, su **Número de matrícula profesional** (por ejemplo, «CPsP 12345») y su **Especialidad**. La matrícula aparece en la firma de los informes validados.

## 10.2. Conectar Google Calendar (opcional)

1. Pulse **Conectar Google Calendar**.
2. Elija su cuenta de Google y acepte los permisos.
3. A partir de ese momento, sus citas se crean también en su calendario, con solo las iniciales del paciente.
4. Para dejar de sincronizar, pulse **Desconectar**.

# 11. Solución de problemas

| Problema | Causa probable | Qué hacer |
|---|---|---|
| No puedo ingresar | Correo o contraseña incorrectos | Revise los datos; verifique que no esté activado Bloq Mayús |
| «Sin conexión» o error al cargar | Se perdió la conexión con el servidor | Revise su internet y recargue la página |
| El botón **Comenzar sesión** no se activa | Faltan autorizaciones o la firma | Marque las tres casillas y pida la firma |
| La pantalla del examinador sigue en «Esperando tablet» | La tablet no abrió el enlace o no inició sesión | En la tablet, inicie sesión con la cuenta del examinador y abra **/sesion/activa** |
| La tablet aparece «Sin conexión» durante la sesión | La tablet perdió la red | Reconecte la tablet; el dibujo continúa donde quedó |
| No se grabó el audio | El consentimiento no autorizó el audio o el navegador no dio permiso al micrófono | Revise el consentimiento y permita el micrófono en el navegador |
| No se puede **Validar informe** | Hay secciones vacías (en ámbar) o una sugerencia de la sección 9 sin revisar | Complete las secciones marcadas y revise la sugerencia |
| No aparece **Descargar PDF** | El informe aún es borrador | Valide primero el informe |
| No puedo agendar una cita | El horario se cruza con otra cita | Elija otro horario |
| «No se pudo consultar el estado» en Google Calendar | La conexión con Google no está configurada en el servidor | Comuníquelo al administrador del sistema |

# 12. Buenas prácticas y privacidad

- **Cierre sesión** al terminar, sobre todo en equipos compartidos.
- No comparta su contraseña: la tablet del consultorio se usa con su cuenta solo durante la sesión.
- **No intervenga en el dibujo** del paciente ni le muestre la pantalla del examinador.
- Firme el consentimiento **antes** de cada sesión y respete lo que el paciente autorizó.
- Recuerde que las sugerencias del sistema son **apoyo**: la interpretación y las conclusiones son responsabilidad del profesional.

# 13. Glosario

| Término | Definición |
|---|---|
| PBLL | Test proyectivo de la Persona bajo la lluvia (Querol y Chaves Paz, 2004) |
| Indicador | Rasgo del dibujo que el manual asocia a una interpretación (por ejemplo, «Dibujo pequeño») |
| Indicador automático | Lo calcula el sistema a partir del trazo |
| Indicador semiautomático | El sistema aporta datos y el profesional confirma |
| Verificación profesional | Indicador que el psicólogo marca observando el dibujo |
| Latencia de inicio | Tiempo entre la consigna y el primer trazo |
| Pausa | Intervalo de más de 3 segundos sin dibujar |
| Espejo | Copia en vivo del dibujo en la pantalla del examinador |
| Marca rápida | Registro de un hecho con un clic durante la sesión |
| Borrador de informe | Informe generado por el sistema que el psicólogo revisa antes de validar |
