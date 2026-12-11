# Bitácora — Del oficio a la contestación

## Fase actual
Fase 5 · Pulido y entrega (a la espera de la validación del catálogo por Daniel, del remoto y de la decisión sobre la carpeta).

## Cierres de fase
- 11:05 · Fase 0 (parcial) — repo, .gitignore, estructura, Reglamento descargado (portada DOF 28-04-2026 ✓) y extraído.
  La Ley llegó a las 11:22 (portada "Última Reforma DOF 13-11-2026" ✓, 118 págs.).
- 11:05 · Fase 2 — motor de plazos; los 8 casos de test_plazos.py en verde al primer intento, sin modificarlos.
- 11:30 · Fase 1 — catálogo de 12 requerimientos, 137 citas literales verificadas; reporte de cobertura (docs/cobertura.md).
  ALTO DE VALIDACIÓN enviado. **Pendiente de validar por Daniel.**
- 11:34 · Fase 3 — lector + 4 oficios ficticios; tests del lector en verde.
- 11:36 · Fase 4 — verificador, escrito .docx con marca de agua y paquete para abogado, app Streamlit; oficio (2) de punta a punta.

## Decisiones técnicas
- Python 3.14: es la única versión ≥ 3.11 instalada en el equipo.
- La "página" citada es la página del PDF en base 1 (marcador `<<<PÁG N>>>` en fuentes/*.txt).
- Inhábiles del IMPI en catalogo/inhabiles.json, con su fuente; el código no trae fechas fijas.
- Catálogo editado en scripts/construir_catalogo.py: las citas se copian literal y la página la calcula el código
  buscando la cita en fuentes/ (si no aparece literal, el script falla). Salida: catalogo/requerimientos.json y .md.
- Búsqueda de citas: normaliza espacios y saltos de línea y quita el encabezado repetido de cada página de la Cámara
  de Diputados; no ignora acentos ni puntuación.
- Lector: frases del catálogo normalizadas (minúsculas, sin acentos), con "…" como comodín de hasta 120 caracteres.
  Un pedido ("deberá…", "se le requiere…") sin frase del catálogo en su oración o en las dos anteriores se marca como
  "requerimiento no reconocido" (rojo).
- Escrito: primero un modelo de texto (bloques) que revisa el verificador; luego el mismo modelo se vuelve .docx.
- Marca de agua: python-docx no trae marca de agua nativa; va en el encabezado de cada página y al inicio, en rojo.
- Recorte 1 aplicado desde el inicio: el paquete para abogado es una sección del mismo .docx (sólo amarillo o rojo).
- Fechas permitidas en el escrito: las del motor de plazos (incluidas las de sus notas), las del oficio, la de hoy
  (fecha de firma) y las que la persona declara en preguntas de tipo fecha (p. ej., fecha de prioridad).
- Varios requerimientos: el escrito usa el plazo más corto; el color es el más alto (requerimiento y ruta elegida).
- En esta carpeta la ruta es muy larga para Windows: se quitaron las extensiones compiladas de fontTools del venv
  (usa su versión en Python puro) sólo para generar los PDFs de ejemplo.
- Identidad de git provisional sólo en este repo; se reescribe antes del primer push con la que indique Daniel.

## Validación de Daniel (11-dic, en el chat, sobre la hoja [C] 06)
- Validados con correcciones aplicadas: forma_productos_servicios, forma_datos_solicitud, impedimento_descriptivo_173_iv
  (catalogo/validacion.txt). Correcciones: plazo mostrado como "2 meses" (el adicional del art. 226 va aparte);
  ClasNiza en la ruta de precisar productos; art. 214 fr. IV, 215 de la Ley y 11 fr. VII del Reglamento en el
  fundamento; una sola cita para la fr. IV; consecuencia de forma = abandono y desechamiento de plano; texto de
  distintividad adquirida de Daniel (con "antepenúltimo párrafo" del 173 y art. 333, segundo párrafo, de la Ley);
  todo escrito acompaña el comprobante de pago (art. 11 fr. VII del Reglamento).
- anterioridad_173_xviii: pendiente de su confirmación. Argumento rehecho con sus 10 factores (fonético, ortográfico,
  gráfico, conceptual, naturaleza y finalidad, especialización, consumidor, sustituibilidad, complementariedad,
  mercado y canales); ruta nueva limitar_productos (art. 227 de la Ley, a contrario); en la ruta de consentimiento,
  los arts. 88-90 son del Reglamento (no de la Ley) y el penúltimo párrafo del 173 es el del consentimiento.
- Daniel pasará los textos a un especialista en PI: [C] 07 textos de respuesta para revision PI.docx (fuera del repo).

- 11-dic, tarde · Daniel: quitar el plazo adicional del art. 226 de todo lo visible (app, instrucciones, paquete). El
  motor lo sigue calculando porque lo piden los casos de test_plazos.py, pero no se muestra. Aviso de pago siempre
  visible en la app. Para después: una guía de qué tarifa pagar.
- Notificación por Gaceta (arts. 18, 19 y 20 de la Ley; arts. 25 y 28 del Reglamento): surte efectos en la fecha que
  indique la Gaceta o al día hábil siguiente a su circulación; el plazo corre desde el hábil siguiente. Así lo calcula
  el motor (medio "gaceta").

## 11-dic, tarde · Textos de respuesta cotejados y preguntas de opción
- Cada [bloque alternativo] del Word 07 es ahora una pregunta de opción en la app. Según la respuesta cambian el texto,
  los artículos, los anexos y los petitorios. Algunas respuestas impiden el «listo para firmar».
- Artículos corregidos o precisados contra fuentes/ (por validar por Daniel):
  - Oposición: art. 225, párrafo tercero, de la Ley y art. 116, párrafo segundo, del Reglamento (antes 221, 224 y 225).
  - Suspensión: art. 228, fracción I; ahora el petitorio pide expresamente la suspensión.
  - Distintividad adquirida: se confirma «antepenúltimo párrafo» del art. 173; art. 333, párrafo segundo, de la Ley;
    arts. 86 y 87 del Reglamento; alerta por el art. 105, fracción IV, del Reglamento (señalarlo desde la solicitud).
  - Consentimiento: penúltimo párrafo del art. 173; arts. 88 a 90 del Reglamento; la carta del art. 89, fracción I,
    va siempre, y las fracciones II y III sólo en su caso.
  - Personalidad: art. 27, fracción I (persona física) o II (empresa); limitar por medio de representante pide poder
    para actos de dominio (fracción V).
  - Forma, datos de la solicitud: el artículo depende de lo que pidió el IMPI.
- Prompt para la IA que elija la persona: prompts/ y motor/prompt_llm.py. La app sigue sin llamar a ninguna IA.

## 11-dic, tarde · Correcciones de la auditoría
- Se corrigieron los diez hallazgos prioritarios; detalle, decisiones por validar y límites en
  docs/correcciones_auditoria.md. Pruebas de regresión en tests/test_auditoria.py.
- Nuevo módulo motor/revision.py: reúne lo que impide firmar (plazo vencido, fechas, régimen aplicable, pedidos sin
  confirmar, productos nuevos, contradicciones con el oficio).
- Nuevo oficio ficticio 5, con plazo vigente y solicitud posterior al Reglamento de 2026: es el caso verde de la
  demostración. El oficio 1 queda como caso con plazo vencido.
- Se agregaron al catálogo los transitorios primero y tercero del Reglamento.

## Pendiente de validar (criterio jurídico de Daniel)
- 11:50 · Escrito rehecho con la estructura de las contestaciones de muestra de Daniel (sólo se estudiaron; no se copió
  texto ni dato de ellas al repo): rubro, proemio con protesta de decir verdad, antecedentes, manifestaciones, pruebas
  (documental, instrumental de actuaciones, presuncional), derecho y petitorios. Argumentos nuevos por validar:
  anterioridad (dos elementos de la fr. XVIII; signos en conjunto; producto contra producto; origen empresarial) y
  descriptiva (signo evocativo vs. descriptivo). No se citan tesis: no están en fuentes/ y no se pueden verificar.
- Filas del catálogo de los oficios de ejemplo: forma_productos_servicios, forma_datos_solicitud,
  anterioridad_173_xviii, impedimento_descriptivo_173_iv (con sus párrafos-plantilla).
- Dudas listadas al final de catalogo/requerimientos.md (abandono vs. desechamiento; ruta "limitar productos";
  notificación electrónica no consultada; "cinco días" como hábiles; examen figurativo sin fundamento; semáforos).
- Nota: por avanzar sin bloquearme, las Fases 3 y 4 ya usan el catálogo sin validar; las correcciones se aplican en
  scripts/construir_catalogo.py y los tests vuelven a correr.

## Prueba contra oficios reales (sólo local, nada entra al repo)
- 11:46 · Daniel compartió 7 oficios reales del IMPI y 2 escritos de oposición. Se corrió el lector sobre ellos en local.
  Antes: expediente y marca no se leían, los pedidos en infinitivo tras "se le requiere:" se perdían y el párrafo
  estándar de pago se confundía con "falta de pago". Después: los 9 se clasifican bien (requisitos de forma,
  anterioridad, alegatos, oposición; marcas de certificación → "no reconocido", correcto porque están fuera de alcance).
- Cambios: bloques "se le requiere:" (cada pedido numerado es una unidad), "Expediente (de marca)", "SIGNO DISTINTIVO",
  código de barras como número de oficio, anterioridades "EL REGISTRO DE MARCA N NOMBRE", aviso de pago de tarifa con la
  contestación (va al escrito y a los anexos), y detección del escrito de oposición de un tercero (rojo + abogado).
- Pendiente de validar: frases nuevas de forma_datos_solicitud (traducción) y alegatos; frases de falta_pago más estrictas.

## Bloqueos
- 11:00 — La carpeta de trabajo no traía fuentes/LFPPI.pdf. 11:22 — Daniel indicó su carpeta del proyecto; trae además
  README, archivos de planeación y casos/real. No se usó nada de ahí salvo LFPPI.pdf. Pendiente su decisión.
- Remoto de git: pendiente la URL (sin push todavía).
