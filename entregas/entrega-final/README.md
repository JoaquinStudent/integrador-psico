# Entrega final — Proyecto Final (semana 18)

Los tres entregables impresos que pide el docente para el día de la exposición. No modifica nada de `avance-3/`.

| Carpeta | Archivo | Contenido |
|---|---|---|
| `1. Informe/` | `Informe Final - Psicograma.docx` | Capítulos 1 a 4, conclusiones, bibliografía y anexos. Agrega lo de la unidad 4 del sílabo: pruebas de software (3.11), pruebas de seguridad (3.12), despliegue (3.13), plan de monitoreo (3.14) y plan de mantenimiento (3.15) |
| `2. Manual de usuario/` | `Manual de Usuario - Psicograma.docx` | Uso del sistema paso a paso con 22 capturas reales, solución de problemas y glosario |
| `3. Diccionario de datos/` | `Diccionario de Datos - Psicograma.docx` | Las 24 tablas con cada campo, tipo, nulos, claves, valores por defecto, dominios, índices, relaciones, RLS, funciones y migraciones |
| `fuentes/` | `.md` + `generar-docx.js` + `img/` | Texto fuente de los tres documentos y el script que genera los Word |

## Antes de imprimir

1. Abrir cada Word. Si el índice aparece vacío: **clic derecho sobre el índice → Actualizar campos → Actualizar toda la tabla**.
2. Completar lo **resaltado en amarillo**. Son datos que solo el grupo o el centro tienen y no se inventaron:

| Documento | Qué completar |
|---|---|
| Informe | Visión, misión y datos del Centro Ser Integral (§1.1) |
| Informe | Estado real del despliegue, la medición y la capacitación (cronograma §3.3.2, §3.13) |
| Informe | Resultado de `pip-audit` del backend (§3.12) |
| Informe | Tablet física, latencia del espejo y puntaje SUS (Tabla 29) |
| Informe | **Mediciones del tiempo de elaboración** (Tablas 30 y 31) — o el texto alternativo si no se midió |
| Informe | Conclusiones 2, 3 y 5 según lo anterior |
| Informe | Referencia completa de Ministerio de Salud (2025) |
| Manual | Dirección web del sistema (§2.2) |

3. Quitar el resaltado amarillo una vez completado (Inicio → Color de resaltado → Sin color).

## Regenerar los Word desde las fuentes

```bash
cd entregas/entrega-final/fuentes
npm install docx        # una sola vez
node generar-docx.js    # o: node generar-docx.js 2   (solo el manual)
```

Si se edita el Word a mano, ese cambio se pierde al regenerar: editar el `.md` o dejar de regenerar.

## Cifras usadas (verificadas)

- 02/12/2026: 74/74 pruebas de backend sin base de datos, 11/11 del frontend, `check-hexagon.sh` OK; 156 pruebas de backend en total.
- 28/10/2026: suite completa contra la base reconstruida, 156 pasan y 1 omitida.
- Catálogo: 183 indicadores (23 automáticos, 20 semiautomáticos, 140 de verificación) en 16 secciones; 24 tablas.
- Git: 104 commits; PR n.º 7 (`test` → `main`) integrado el 02/12/2026.
