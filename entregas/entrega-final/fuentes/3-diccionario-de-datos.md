[[TOC]]

# 1. Presentación

## 1.1. Propósito

El presente diccionario de datos describe, tabla por tabla y campo por campo, la base de datos de **Psicograma**, la aplicación web que apoya al psicólogo del Centro Psicológico Ser Integral E.I.R.L. en la aplicación del test de la Persona bajo la lluvia (PBLL) y en la elaboración del informe. Sirve como referencia para el equipo de desarrollo, para el mantenimiento del sistema y para la auditoría de la información clínica que almacena.

## 1.2. Datos generales de la base

| Elemento | Valor |
|---|---|
| Motor | PostgreSQL 17 (servicio gestionado Supabase) |
| Esquema | `public` (más `auth.users`, administrado por Supabase Auth) |
| Número de tablas | **24** (22 del esquema base y 2 de la agenda) |
| Nivel de normalización | Segunda forma normal (2FN), con una excepción documentada (`strokes.points`) |
| Seguridad | *Row Level Security* (RLS) activa en las 24 tablas |
| Script fuente | `sdd/database/schema.sql` |
| Versionado del esquema | Migraciones Alembic `0001` a `0004` en `backend/migrations/versions/` |
| Datos de catálogo | `sdd/database/seed-catalog.sql` (4 tests, 2 categorías, 16 secciones, 183 indicadores, 6 marcas rápidas, 8 actitudes) |

## 1.3. Convenciones

| Convención | Significado |
|---|---|
| **PK** | Clave primaria |
| **FK → tabla** | Clave foránea hacia la tabla indicada |
| **UQ** | Valor único |
| **Nulo: No** | Campo obligatorio (`NOT NULL`) |
| `UUID` | Identificador universal de 128 bits, generado con `uuid_generate_v4()` |
| `TIMESTAMPTZ` | Fecha y hora con zona horaria; todos los instantes se guardan así |
| `TEXT` | Cadena de longitud variable; los estados se restringen con `CHECK` |
| `JSONB` | Documento JSON binario (solo en `strokes.points`) |
| `ON DELETE CASCADE` | Al borrar el registro padre se borran sus hijos |
| *_ms* | Milisegundos contados desde el inicio de la sesión |

Los nombres de tablas y campos están en inglés y en minúsculas con guion bajo (*snake_case*), igual que en el código del backend. Las descripciones están en español.

## 1.4. Organización de las tablas

| Grupo | Tablas | Contenido |
|---|---|---|
| Catálogos (manual del test) | `tests`, `indicator_categories`, `manual_sections`, `indicator_catalog`, `quick_mark_catalog`, `attitude_catalog` | Datos maestros de solo lectura |
| Identidad y pacientes | `profiles`, `patients` | Examinadores y sus pacientes |
| Sesiones | `sessions`, `consent_records` | Evaluación y consentimiento informado |
| Dibujo | `drawings`, `strokes`, `stroke_metrics` | Dibujo, trazos y métricas objetivas |
| Audio | `audio_recordings`, `transcript_segments` | Grabación y transcripción |
| Registro de la sesión | `session_observations`, `session_quick_marks`, `session_attitudes`, `verbalizations` | Observaciones del examinador |
| Análisis | `session_indicators` | Indicadores propuestos y validados |
| Informe | `reports`, `report_sections` | Informe de 9 secciones |
| Agenda | `appointments`, `google_connections` | Citas y conexión con Google Calendar |

![Modelo físico de la base de datos, parte superior (generado desde Supabase)](img/bd/superior.png)

![Modelo físico de la base de datos, parte inferior (generado desde Supabase)](img/bd/inferior.png)

# 2. Tablas de catálogo

Las tablas de catálogo contienen el **manual del test**, no datos de pacientes. Cualquier usuario autenticado puede leerlas y nadie puede modificarlas desde la aplicación: se cargan por migración o con el script de *seed*.

## 2.1. tests

**Descripción:** tests proyectivos que el sistema reconoce. Solo el PBLL está disponible; los demás se muestran como «Próximamente» en el catálogo.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador del test |
| code | TEXT | No | UQ | — | Código corto: `PBLL`, `HTP`, `DF`, `DFH` |
| name | TEXT | No | — | — | Nombre del test |
| is_available | BOOLEAN | No | — | `false` | Indica si el test puede aplicarse |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de registro |

**Datos cargados:**

| code | name | is_available |
|---|---|---|
| PBLL | Persona bajo la lluvia | true |
| HTP | Casa-Árbol-Persona | false |
| DF | Dibujo de la Familia | false |
| DFH | Dibujo de la Figura Humana | false |

## 2.2. indicator_categories

**Descripción:** categorías del manual de Querol y Chaves Paz (2004). El sistema carga la A y la B; las categorías C (expresiones de conflicto) y D (mecanismos de defensa) se excluyen por decisión ética.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador de la categoría |
| test_id | UUID | No | FK → tests (cascade) | — | Test al que pertenece |
| code | TEXT | No | UQ (test_id, code) | — | Letra de la categoría: `A`, `B` |
| name | TEXT | No | — | — | `Recursos expresivos`, `Análisis de contenido` |

## 2.3. manual_sections

**Descripción:** secciones del manual dentro de cada categoría. Cada sección define el prefijo de los códigos de sus indicadores.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador de la sección |
| category_id | UUID | No | FK → indicator_categories (cascade) | — | Categoría a la que pertenece |
| code | TEXT | No | UQ (category_id, code) | — | Código de la sección (`A-1`, `B-9`…) |
| name | TEXT | No | — | — | Nombre de la sección |
| code_prefix | TEXT | No | — | — | Prefijo de los indicadores (`DIM`, `CUE`…) |

**Secciones cargadas (16) y número de indicadores activos:**

| Sección | Nombre | Prefijo | Indicadores |
|---|---|---|---|
| A-1 | Dimensiones | DIM | 4 |
| A-2 | Emplazamiento | UBI | 5 |
| A-3 | Trazos | TRZ | 16 |
| A-4 | Presión | PRE | 6 |
| A-5 | Tiempo | TMP | 7 |
| A-6 | Secuencia | SEC | 3 |
| A-7 | Movimiento | MOV | 5 |
| A-8 | Sombreados | SOM | 1 |
| B-1 | Orientación de la persona | ORI | 12 |
| B-2 | Posturas | POS | 3 |
| B-3 | Borrados | BOR | 1 |
| B-5 | Detalles accesorios | DET | 22 |
| B-6 | Vestimenta | VES | 8 |
| B-7 | Paraguas | PAR | 18 |
| B-9 | Partes del cuerpo | CUE | 69 |
| B-10 | Identidad sexual | IDX | 3 |
| **Total** | | | **183** |

## 2.4. indicator_catalog

**Descripción:** los 183 indicadores del manual PBLL implementados. Es la tabla que resolvió la violación de 2FN del primer esquema: los datos de cada indicador se guardan una sola vez aquí y no se repiten en cada evaluación.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| code | TEXT | No | PK | — | Código del indicador (`DIM-01`, `CUE-34`) |
| section_id | UUID | No | FK → manual_sections (cascade) | — | Sección del manual que lo origina |
| title | TEXT | No | — | — | Nombre del indicador (p. ej. «Dibujo pequeño») |
| interpretation | TEXT | No | — | — | Interpretación según el manual |
| detection_type | TEXT | No | CHECK | — | Cómo se obtiene: `auto`, `semi`, `manual` |
| is_active | BOOLEAN | No | — | `true` | Permite desactivar un indicador sin borrarlo |

**Dominio de `detection_type`:**

| Valor | Significado | Cantidad |
|---|---|---|
| auto | El sistema lo calcula a partir del trazo | 23 |
| semi | El sistema aporta datos y el profesional confirma | 20 |
| manual | Verificación profesional mediante checklist | 140 |

**Índice:** `idx_indicator_catalog_section (section_id)`.

## 2.5. quick_mark_catalog

**Descripción:** marcas rápidas que el examinador pulsa durante la sesión en vivo para registrar un hecho con su minuto.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| code | TEXT | No | PK | — | Código de la marca |
| label | TEXT | No | — | — | Texto que ve el examinador |
| display_order | SMALLINT | No | — | `0` | Orden en pantalla |

**Datos cargados:** `pausa_prolongada` (Pausa prolongada), `uso_borrador` (Uso del borrador), `comentario_espontaneo` (Comentario espontáneo), `muestra_inseguridad` (Muestra inseguridad), `pregunto_por_el_paraguas` (Preguntó por el paraguas), `roto_la_hoja` (Rotó la hoja).

## 2.6. attitude_catalog

**Descripción:** actitudes observables del evaluado que el examinador puede marcar en las observaciones.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| code | TEXT | No | PK | — | Código de la actitud |
| label | TEXT | No | — | — | Texto que ve el examinador |
| display_order | SMALLINT | No | — | `0` | Orden en pantalla |

**Datos cargados:** `colaborador`, `ansioso`, `inseguro`, `impulsivo`, `meticuloso`, `desafiante`, `retraido`, `distraido`.

# 3. Identidad y pacientes

## 3.1. profiles

**Descripción:** perfil profesional del examinador (psicólogo). Su identificador es el mismo del usuario de Supabase Auth; se crea automáticamente al registrarse, mediante el disparador `on_auth_user_created`.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK, FK → auth.users (cascade) | — | Identificador del usuario autenticado |
| full_name | TEXT | No | — | — | Nombre completo del profesional |
| license_number | TEXT | Sí | — | — | Número de colegiatura (aparece en la firma del informe) |
| specialty | TEXT | Sí | — | — | Especialidad |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de creación |

## 3.2. patients

**Descripción:** pacientes registrados por cada examinador. Un examinador solo ve sus propios pacientes.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador del paciente |
| full_name | TEXT | No | — | — | Nombres y apellidos |
| document_number | TEXT | No | UQ (created_by, document_number) | — | DNI u otro documento; no se repite para el mismo examinador |
| birth_date | DATE | No | — | — | Fecha de nacimiento (no puede ser futura; lo valida la API) |
| sex | TEXT | No | CHECK | — | `M` masculino, `F` femenino, `U` no especificado |
| registered_at | TIMESTAMPTZ | No | — | `now()` | Fecha de registro |
| created_by | UUID | No | FK → profiles | — | Examinador propietario del registro |
| is_active | BOOLEAN | No | — | `true` | `false` = baja lógica (el historial se conserva) |
| anonymized_at | TIMESTAMPTZ | Sí | — | — | Fecha en que se anonimizaron los datos personales a solicitud del titular |

**Índice:** `idx_patients_created_by (created_by)`.

# 4. Sesiones

## 4.1. sessions

**Descripción:** cada aplicación de un test a un paciente. Es la tabla central: casi todas las demás dependen de ella.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador de la sesión |
| patient_id | UUID | No | FK → patients (cascade) | — | Paciente evaluado |
| test_id | UUID | No | FK → tests | — | Test aplicado |
| status | TEXT | No | CHECK | `'setup'` | Estado de la sesión (ver dominio) |
| reason | TEXT | Sí | — | — | Motivo de evaluación (sección 2 del informe) |
| created_by | UUID | No | FK → profiles | — | Examinador que conduce la sesión |
| started_at | TIMESTAMPTZ | Sí | — | — | Inicio de la toma (el paciente pulsa «Comenzar») |
| completed_at | TIMESTAMPTZ | Sí | — | — | Cierre de la sesión; inicio de la medición del tiempo de elaboración del informe |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de creación |

**Dominio de `status` y transiciones permitidas:**

| Valor | Significado | Puede pasar a |
|---|---|---|
| setup | Sesión creada | consent, cancelled |
| consent | Consentimiento firmado | active, cancelled |
| active | El paciente está dibujando | completed, cancelled |
| completed | Sesión finalizada | — (no se reabre) |
| cancelled | Sesión cancelada; el registro se conserva | — |

Cualquier otra transición la rechaza la API con el código 409.

**Índices:** `idx_sessions_patient`, `idx_sessions_created_by`, `idx_sessions_test`, `idx_sessions_status` (parcial: solo sesiones no completadas).

## 4.2. consent_records

**Descripción:** consentimiento informado de la sesión (relación 1 a 1). Sin consentimiento firmado no se puede iniciar la toma.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| session_id | UUID | No | FK → sessions (cascade), UQ | — | Sesión a la que pertenece |
| audio_authorized | BOOLEAN | No | — | `false` | Autoriza la grabación de audio |
| digital_authorized | BOOLEAN | No | — | `false` | Autoriza el almacenamiento digital del dibujo |
| confidential_ack | BOOLEAN | No | — | `false` | Declara haber sido informado del tratamiento confidencial |
| signature_url | TEXT | Sí | — | — | Ruta de la firma en el almacenamiento privado |
| signed_at | TIMESTAMPTZ | No | — | `now()` | Fecha y hora de la firma |

# 5. Dibujo y trazos

## 5.1. drawings

**Descripción:** dibujo producido en la sesión (relación 1 a 1).

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| session_id | UUID | No | FK → sessions (cascade), UQ | — | Sesión de origen |
| final_image_url | TEXT | Sí | — | — | Imagen final en el almacenamiento privado |
| orientation | TEXT | No | CHECK | `'horizontal'` | `horizontal` o `vertical`: cómo usó la hoja el paciente (RF-17) |
| canvas_width | INTEGER | No | — | — | Ancho del lienzo en píxeles (para calcular área y emplazamiento) |
| canvas_height | INTEGER | No | — | — | Alto del lienzo en píxeles |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de registro |

## 5.2. strokes

**Descripción:** cada trazo del dibujo, en el orden en que se hizo. Guardarlos por separado permite consultar la secuencia de ejecución (A-6) y los borrados (B-3).

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| drawing_id | UUID | No | FK → drawings (cascade) | — | Dibujo al que pertenece |
| stroke_index | INTEGER | No | UQ (drawing_id, stroke_index) | — | Orden de ejecución (0, 1, 2…) |
| tool | TEXT | No | CHECK | `'pen'` | `pen` (lápiz) o `eraser` (borrador) |
| started_at_ms | INTEGER | No | — | — | Inicio del trazo, en ms desde el inicio de la sesión |
| ended_at_ms | INTEGER | No | CHECK ≥ started_at_ms | — | Fin del trazo |
| point_count | INTEGER | No | — | — | Número de puntos del trazo |
| avg_pressure | REAL | Sí | — | — | Presión media de 0,0 a 1,0 |
| bbox_x, bbox_y | REAL | No | — | — | Esquina superior izquierda del rectángulo que contiene el trazo |
| bbox_width, bbox_height | REAL | No | — | — | Ancho y alto de ese rectángulo |
| points | JSONB | No | — | — | Serie temporal de puntos `[{x, y, t, p}]` |

> **Excepción documentada a la 1FN.** `points` es una lista guardada en JSONB porque un trazo es una serie temporal de cientos de puntos que se lee y escribe entera y nunca se consulta punto por punto. Normalizarla generaría unas 5 000 filas por sesión sin beneficio de consulta.

**Índice:** `idx_strokes_drawing (drawing_id, stroke_index)`.

## 5.3. stroke_metrics

**Descripción:** las siete métricas objetivas calculadas del dibujo (relación 1 a 1 con la sesión). Se guardan ya calculadas porque el informe y el panel las leen muchas veces.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| session_id | UUID | No | FK → sessions (cascade), UQ | — | Sesión |
| total_time_ms | INTEGER | Sí | — | — | Tiempo total de ejecución (A-5) |
| latency_ms | INTEGER | Sí | — | — | Latencia de inicio: tiempo hasta el primer trazo (A-5) |
| stroke_count | INTEGER | No | — | `0` | Número de trazos |
| pressure_avg | REAL | Sí | — | — | Presión media del dibujo (A-4) |
| pause_count | INTEGER | No | — | `0` | Pausas mayores de 3 segundos entre trazos (A-5) |
| erase_count | INTEGER | No | — | `0` | Número de borrados (B-3) |
| area_pct | REAL | Sí | — | — | Porcentaje de la hoja ocupado por la figura (A-1) |
| sequence_start | TEXT | Sí | — | — | Primera parte dibujada (A-6) |
| computed_at | TIMESTAMPTZ | No | — | `now()` | Fecha del cálculo |

# 6. Audio y transcripción

## 6.1. audio_recordings

**Descripción:** grabaciones de audio de la sesión. Solo existen si el consentimiento autorizó el audio.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| session_id | UUID | No | FK → sessions (cascade) | — | Sesión |
| storage_path | TEXT | No | — | — | Ruta del archivo en el *bucket* privado `session-files` |
| duration_seconds | INTEGER | Sí | — | — | Duración en segundos |
| started_at_ms | INTEGER | Sí | — | — | Momento de inicio de la grabación, en el mismo reloj que las marcas rápidas |
| transcribed_at | TIMESTAMPTZ | Sí | — | — | Fecha de la transcripción; nulo = pendiente |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de registro |

**Índice:** `idx_audio_session (session_id)`.

## 6.2. transcript_segments

**Descripción:** segmentos de la transcripción con su marca de tiempo.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| recording_id | UUID | No | FK → audio_recordings (cascade) | — | Grabación |
| segment_index | INTEGER | No | UQ (recording_id, segment_index) | — | Orden del segmento |
| start_ms | INTEGER | No | — | — | Inicio del segmento |
| end_ms | INTEGER | No | CHECK ≥ start_ms | — | Fin del segmento |
| text | TEXT | No | — | — | Texto transcrito |
| segment_type | TEXT | No | CHECK | `'speech'` | `speech` (habla) o `annotation` (anotación) |

**Índice:** `idx_transcript_recording (recording_id, segment_index)`.

# 7. Registro de la sesión

## 7.1. session_observations

**Descripción:** notas libres del examinador sobre la sesión (relación 1 a 1).

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| session_id | UUID | No | PK, FK → sessions (cascade) | — | Sesión |
| additional_notes | TEXT | No | — | `''` | Observaciones adicionales |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de creación |
| updated_at | TIMESTAMPTZ | No | — | `now()` | Última modificación (disparador automático) |

## 7.2. session_quick_marks

**Descripción:** marcas rápidas registradas durante la sesión, con el momento exacto.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| session_id | UUID | No | FK → sessions (cascade) | — | Sesión |
| mark_code | TEXT | No | FK → quick_mark_catalog | — | Tipo de marca |
| marked_at_ms | INTEGER | No | — | — | Momento de la marca, en ms desde el inicio |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de registro |

**Índices:** `idx_quick_marks_session`, `idx_quick_marks_code`.

## 7.3. session_attitudes

**Descripción:** actitudes marcadas para la sesión (relación muchos a muchos entre sesiones y actitudes).

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| session_id | UUID | No | PK, FK → sessions (cascade) | — | Sesión |
| attitude_code | TEXT | No | PK, FK → attitude_catalog | — | Actitud observada |

**Índice:** `idx_attitudes_code (attitude_code)`.

## 7.4. verbalizations

**Descripción:** frases del paciente, extraídas de la transcripción o anotadas por el examinador.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| session_id | UUID | No | FK → sessions (cascade) | — | Sesión |
| offset_ms | INTEGER | Sí | — | — | Momento de la frase; nulo si la anotó el examinador |
| text | TEXT | No | — | — | Texto de la verbalización |
| source | TEXT | No | CHECK | `'transcription'` | `transcription` o `examiner` |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de registro |

**Índice:** `idx_verbalizations_session (session_id)`.

# 8. Análisis e informe

## 8.1. session_indicators

**Descripción:** indicadores del manual evaluados en una sesión concreta: los que propone el sistema y los que marca o valida el examinador.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| session_id | UUID | No | PK, FK → sessions (cascade) | — | Sesión |
| indicator_code | TEXT | No | PK, FK → indicator_catalog | — | Indicador del manual |
| status | TEXT | No | CHECK | `'suggestion'` | `suggestion`, `validated`, `rejected` |
| source | TEXT | No | CHECK | `'auto'` | Origen: `auto` (reglas), `llm` (reservado), `manual` (checklist) |
| confidence | TEXT | Sí | CHECK | — | `high`, `medium`, `low` |
| evidence | TEXT | Sí | — | — | Por qué se sugirió: métrica y umbral |
| validated_by | UUID | Sí | FK → profiles | — | Profesional que validó o rechazó |
| validated_at | TIMESTAMPTZ | Sí | — | — | Fecha de la validación |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de registro |

**Restricciones:** un indicador `validated` o `rejected` exige `validated_by` y `validated_at` (CHECK). La política de seguridad impide atribuir una validación a otro profesional. Volver a analizar el dibujo no cambia lo ya validado.

**Índices:** `idx_session_indicators_code`, `idx_session_indicators_status (session_id, status)`.

## 8.2. reports

**Descripción:** informe psicológico de la sesión (relación 1 a 1).

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| session_id | UUID | No | FK → sessions (cascade), UQ | — | Sesión |
| status | TEXT | No | CHECK | `'draft'` | `draft` (borrador) o `validated` (validado) |
| validated_at | TIMESTAMPTZ | Sí | — | — | Fecha de validación; fin de la medición del tiempo de elaboración |
| validated_by | UUID | Sí | FK → profiles | — | Profesional que valida y firma |
| pdf_url | TEXT | Sí | — | — | Ruta del PDF exportado |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de creación del borrador |
| updated_at | TIMESTAMPTZ | No | — | `now()` | Última modificación (disparador automático) |

**Restricción:** un informe `validated` exige `validated_at` y `validated_by`. La diferencia `validated_at − sessions.completed_at` es el tiempo de elaboración del informe, la variable dependiente del proyecto.

## 8.3. report_sections

**Descripción:** las nueve secciones del informe.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| report_id | UUID | No | FK → reports (cascade) | — | Informe |
| section_number | SMALLINT | No | UQ (report_id, section_number), CHECK 1–9 | — | Número de sección |
| title | TEXT | No | — | — | Título de la sección |
| content | TEXT | No | — | `''` | Contenido |
| is_ai_generated | BOOLEAN | No | — | `false` | La redactó el modelo de lenguaje |
| edited_by_examiner | BOOLEAN | No | — | `false` | El examinador la modificó |
| updated_at | TIMESTAMPTZ | No | — | `now()` | Última modificación (disparador automático) |

**Secciones del informe:**

| N.º | Título | Origen del contenido |
|---|---|---|
| 1 | Datos de identificación | Datos del paciente y del profesional |
| 2 | Motivo de evaluación | Campo `sessions.reason` o el examinador |
| 3 | Instrumento aplicado | Test de la sesión |
| 4 | Condiciones de administración | Consentimiento, orientación de la hoja, duración |
| 5 | Descripción del dibujo | Métricas objetivas (redacción asistida, con respaldo) |
| 6 | Observaciones conductuales | Marcas rápidas, actitudes, notas y verbalizaciones |
| 7 | Indicadores de recursos expresivos | Indicadores validados de la categoría A |
| 8 | Indicadores de contenido | Indicadores validados de la categoría B |
| 9 | Conclusiones del profesional | **Vacía**: la redacta siempre el psicólogo. Como máximo recibe una sugerencia de recomendaciones marcada, que bloquea la validación hasta que el profesional la revise |

**Índice:** `idx_report_sections (report_id, section_number)`.

# 9. Agenda

## 9.1. appointments

**Descripción:** citas agendadas por el examinador. Una cita puede convertirse en sesión.

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| id | UUID | No | PK | `uuid_generate_v4()` | Identificador |
| patient_id | UUID | No | FK → patients (cascade) | — | Paciente citado |
| test_id | UUID | No | FK → tests | — | Test previsto |
| created_by | UUID | No | FK → profiles | — | Examinador |
| starts_at | TIMESTAMPTZ | No | — | — | Inicio de la cita |
| ends_at | TIMESTAMPTZ | No | CHECK > starts_at | — | Fin de la cita |
| status | TEXT | No | CHECK | `'scheduled'` | `scheduled`, `started`, `cancelled` |
| notes | TEXT | Sí | — | — | Nota interna (no se envía a Google) |
| session_id | UUID | Sí | FK → sessions (set null) | — | Sesión creada desde la cita |
| google_event_id | TEXT | Sí | — | — | Identificador del evento en Google Calendar |
| created_at | TIMESTAMPTZ | No | — | `now()` | Fecha de registro |

**Restricción de exclusión:** `EXCLUDE USING gist (created_by WITH =, tstzrange(starts_at, ends_at) WITH &&) WHERE (status <> 'cancelled')`. Un mismo examinador no puede tener dos citas activas cuyos horarios se crucen, aunque lleguen dos peticiones al mismo tiempo. Requiere la extensión `btree_gist`.

**Índices:** `idx_appointments_patient`, `idx_appointments_test`, `idx_appointments_session`.

## 9.2. google_connections

**Descripción:** conexión del examinador con su Google Calendar (relación 1 a 1 con el perfil).

| Campo | Tipo | Nulo | Clave | Por defecto | Descripción |
|---|---|---|---|---|---|
| user_id | UUID | No | PK, FK → profiles (cascade) | — | Examinador |
| refresh_token | TEXT | No | — | — | Token de refresco de Google, **cifrado con Fernet** por el backend |
| connected_at | TIMESTAMPTZ | No | — | `now()` | Fecha de conexión |

# 10. Relaciones entre tablas

| Tabla padre | Tabla hija | Cardinalidad | Al borrar el padre |
|---|---|---|---|
| auth.users | profiles | 1 : 1 | Cascada |
| profiles | patients | 1 : N | Restringido |
| profiles | sessions | 1 : N | Restringido |
| profiles | appointments | 1 : N | Restringido |
| profiles | google_connections | 1 : 0..1 | Cascada |
| patients | sessions | 1 : N | Cascada |
| patients | appointments | 1 : N | Cascada |
| tests | indicator_categories | 1 : N | Cascada |
| indicator_categories | manual_sections | 1 : N | Cascada |
| manual_sections | indicator_catalog | 1 : N | Cascada |
| tests | sessions / appointments | 1 : N | Restringido |
| sessions | consent_records | 1 : 0..1 | Cascada |
| sessions | drawings | 1 : 0..1 | Cascada |
| drawings | strokes | 1 : N | Cascada |
| sessions | stroke_metrics | 1 : 0..1 | Cascada |
| sessions | audio_recordings | 1 : N | Cascada |
| audio_recordings | transcript_segments | 1 : N | Cascada |
| sessions | session_observations | 1 : 0..1 | Cascada |
| sessions | session_quick_marks | 1 : N | Cascada |
| quick_mark_catalog | session_quick_marks | 1 : N | Restringido |
| sessions | session_attitudes | 1 : N | Cascada |
| attitude_catalog | session_attitudes | 1 : N | Restringido |
| sessions | verbalizations | 1 : N | Cascada |
| sessions | session_indicators | 1 : N | Cascada |
| indicator_catalog | session_indicators | 1 : N | Restringido |
| sessions | reports | 1 : 0..1 | Cascada |
| reports | report_sections | 1 : 9 | Cascada |
| sessions | appointments | 0..1 : 0..1 | Pone nulo |

# 11. Seguridad de los datos

## 11.1. Row Level Security

Las 24 tablas tienen RLS activa. El backend abre cada petición con `SET LOCAL ROLE authenticated` y la identidad del usuario, de modo que las políticas se aplican también a las consultas de la API.

| Tablas | Política | Regla |
|---|---|---|
| Las 6 de catálogo | `catalog readable` | Solo lectura para usuarios autenticados |
| profiles | `own profile readable / updatable` | Cada usuario ve y edita solo su perfil |
| patients | `own patients` | `auth.uid() = created_by` |
| sessions | `own sessions` | Propia, y con `WITH CHECK` el paciente también debe ser propio |
| consent_records, drawings, stroke_metrics, audio_recordings, session_observations, session_quick_marks, session_attitudes, verbalizations | `via session` | `owns_session(session_id)` |
| strokes | `via drawing` | El dibujo pertenece a una sesión propia |
| transcript_segments | `via recording` | La grabación pertenece a una sesión propia |
| session_indicators, reports | `via session` + `WITH CHECK` | Sesión propia y `validated_by` solo puede ser el usuario actual |
| report_sections | `via report` | El informe pertenece a una sesión propia |
| appointments | `own appointments` + `WITH CHECK` | Cita propia; paciente y sesión referenciados también propios |
| google_connections | `own google connection` | `auth.uid() = user_id` |

## 11.2. Funciones y disparadores

| Objeto | Tipo | Función |
|---|---|---|
| `handle_new_user()` | Función (SECURITY DEFINER) | Crea el perfil al registrarse un usuario |
| `on_auth_user_created` | Disparador en `auth.users` | Ejecuta `handle_new_user()` después de cada alta |
| `owns_session(sid)` | Función (SECURITY DEFINER, STABLE) | Devuelve si la sesión pertenece al usuario actual; la usan las políticas de las tablas hijas |
| `touch_updated_at()` | Función | Actualiza `updated_at` antes de cada modificación |
| `touch_session_observations`, `touch_reports`, `touch_report_sections` | Disparadores | Ejecutan `touch_updated_at()` |

## 11.3. Datos sensibles

| Dato | Tabla | Protección |
|---|---|---|
| Nombre, documento y fecha de nacimiento del paciente | patients | RLS por examinador; anonimización a solicitud (`anonymized_at`); nunca se escriben en los registros de error |
| Dibujo, audio y firma | drawings, audio_recordings, consent_records | Archivos en *bucket* privado; el audio se entrega a través del backend tras comprobar la propiedad |
| Token de Google | google_connections | Cifrado con Fernet; solo el backend lo descifra |
| Evento en Google Calendar | (externo) | Solo lleva las iniciales del paciente |

# 12. Historial de versiones del esquema

| Migración | Contenido |
|---|---|
| 0001 | Esquema inicial normalizado a 2FN (22 tablas) |
| 0002 | Privacidad de pacientes (`anonymized_at`, sexo `U`) |
| 0003 | Agenda de citas y conexión con Google Calendar (2 tablas) |
| 0004 | Políticas RLS con `WITH CHECK` en sesiones, indicadores e informes |
