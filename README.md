# Del oficio a la contestación

> App que permite a un comerciante dilucidar la complejidad del oficio recibido del IMPI, y lo apoya a contestar en casos viables, sin necesidad de un abogado.

App local, **sin IA en tiempo de ejecución**, para que una persona sin formación jurídica entienda un requerimiento
del IMPI durante el registro de su marca y salga con el escrito de contestación que sólo tiene que firmar y presentar.
Cuando el caso lo amerita, entrega además un paquete para su abogado.

> **Esto no es asesoría legal.** Los oficios de ejemplo son ficticios: «DOCUMENTO FICTICIO — NO EMITIDO POR EL IMPI».

## Qué hace y para quién
Piensa en la dueña de una panadería que registró su marca sola en el portal del IMPI y recibe un oficio que no
entiende. La app tiene un solo flujo:

1. **Sube tu oficio** (PDF o texto pegado), o prueba con uno de los 5 ejemplos ficticios. Si el documento no es un requerimiento del
   trámite de registro (una negativa, una renovación u otro documento), la app se detiene y lo explica.
2. **Qué te piden**, en lenguaje claro.
3. **Cuánto tiempo tienes**: una sola fecha y los días que te quedan. Las fechas que no vengan en el oficio las escribes
   tú; la app nunca las supone.
4. **Qué puedes hacer**: las rutas de respuesta del catálogo; tú eliges una.
5. **¿Necesitas abogado?** Un semáforo: verde, puedes hacerlo tú; amarillo, conviene asesoría; rojo, busca abogado ya.
6. **Responde unas preguntas** para llenar los datos del escrito. Algunas son de opción: según lo que elijas cambian
   el texto, los artículos, los anexos y los petitorios, y la app te avisa si algo impide firmar.
   Si quieres, un botón te da un **prompt listo para pegar en la IA que prefieras** y mejorar tus respuestas.
7. **Tu escrito** en .docx. Si algo impide firmarlo, la app te dice qué:
   - en verde y sin pendientes, listo para firmar;
   - en amarillo o rojo, como borrador con marca de agua y un paquete para tu abogado.

Cada afirmación sobre la ley tiene debajo un desplegable **«¿En qué se basa esto?»**. Trae el artículo, la fracción, la
cita textual tomada de la Ley o del Reglamento y la página del PDF.

Para el abogado, el paquete incluye:
- el resumen del expediente;
- los requerimientos, con su id y su fundamento;
- la cadena completa del cómputo del plazo;
- las anterioridades citadas;
- las rutas posibles y la ruta elegida.

## Cómo correrlo
```powershell
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```
Pruebas: `.venv\Scripts\python -m pytest`

Python: en el equipo de desarrollo sólo estaba instalado Python 3.14, la versión ≥ 3.11 más cercana disponible.

## Arquitectura
**Código determinista + catálogo validado + verificador.** No hay IA en tiempo de ejecución: un plazo mal calculado o un
artículo mal citado es inaceptable, así que todo lo que no puede fallar lo decide código revisable y probado.

```
app.py                     Streamlit, una página
vista.py                   piezas visuales propias: encabezado, semáforo, línea del plazo y ficha del caso
estilo.css                 identidad visual; los colores base van en .streamlit/config.toml
motor/lector.py            PDF/texto → requerimientos (frases del catálogo) + expediente, oficio, fechas, anterioridades (regex)
motor/plazos.py            surtimiento (arts. 25-27 Reg.), inicio (art. 28 Reg.), meses de fecha a fecha (art. 21 Ley),
                           ajuste (art. 7 Reg.), lecturas A/B → la más temprana
motor/catalogo.py          esquema pydantic del catálogo
motor/rutas.py             rutas de respuesta por id de requerimiento
motor/escrito.py           escrito: modelo de texto → .docx (estructura fija + párrafos-plantilla del catálogo)
motor/verificador.py       artículos existen en el catálogo · citas literales en fuentes/ · fechas del motor o del
                           documento · cero [[huecos]]
motor/prompt_llm.py        prompt para la IA que elija la persona (sin datos personales) y lectura de lo que devuelve
prompts/                   texto del prompt y guía argumentativa de cada opción, editables sin tocar código
motor/revision.py          lo que impide firmar: plazo vencido, fechas, régimen, pedidos sin confirmar, productos nuevos
motor/flujo.py             orquesta todo (la app y las pruebas usan lo mismo)
catalogo/requerimientos.json   12 requerimientos, 166 citas literales (generado por scripts/construir_catalogo.py)
catalogo/escrito_base.json     requisitos de toda promoción (arts. 11 y 14 del Reglamento)
catalogo/inhabiles.json        días inhábiles del IMPI con su fuente
fuentes/                       LFPPI (DOF 13-11-2026) y Reglamento (DOF 28-04-2026), PDF y .txt con <<<PÁG N>>>
```

Reglas que impone el código:
- El escrito sólo sale «listo para firmar» si:
  - el semáforo es verde;
  - el verificador pasa completo;
  - no queda ningún `[[hueco]]` sin llenar;
  - el plazo no ha vencido y las fechas son posibles y coinciden con el oficio;
  - la solicitud es del 23 de julio de 2026 o posterior, cuando entró en vigor el Reglamento de 2026 (los asuntos
    anteriores siguen con las reglas de cuando se presentaron);
  - la persona confirmó que el oficio no pide nada más y comparó sus productos con los de su solicitud;
  - ninguna respuesta lo impide (por ejemplo: falta el pago, se agregaron productos o una empresa firma «por propio
    derecho»).
- En cualquier otro caso sale como borrador, con los motivos. Cada regla tiene su prueba en `tests/test_auditoria.py` y
  su explicación en `docs/correcciones_auditoria.md`.
- Si hay varios requerimientos, manda el color más alto.
- Un pedido del oficio que no encaja en el catálogo se muestra como «Requerimiento no reconocido → consulta a un
  abogado», en rojo.
- El documento subido se procesa en memoria y no se guarda en disco.

## Cómo se usó la IA para construirlo
La IA trabajó **en la construcción, no en la ejecución**. La hizo Claude, en una sesión con el autor:
- **Leyó la Ley y el Reglamento** con un método rastreable:
  - un índice artículo → página;
  - un barrido de palabras clave;
  - lectura íntegra de las disposiciones generales y de marcas (ver `docs/cobertura.md`).
- **Extrajo el catálogo** de requerimientos. Cada uno trae fundamento, plazo, consecuencia, rutas, documentos, frases
  típicas del oficio y semáforo.
- **Redactó los párrafos-plantilla** del escrito y las preguntas en lenguaje claro.
- **Generó los 5 oficios ficticios** de ejemplo, con redacción distinta de las frases del catálogo.
- **Escribió el código y las pruebas.**

Todo lo jurídico queda **verificado por código**:
- `tests/test_citas.py` comprueba que cada una de las 166 citas existe literal en `fuentes/` y en la página citada;
- el verificador revisa cada escrito antes de exportarlo.

Lo que no se encontró textual se marca «sin fundamento localizado»; nada se completó de memoria. El criterio jurídico
del catálogo lo valida el autor; el estado está en `docs/estado.md`.

## El prompt para la IA que prefieras
La app sigue sin llamar a ninguna IA. En el paso 4, la persona puede copiar un prompt armado con su caso y pegarlo en
ChatGPT, Claude, Gemini u otra:
- explica qué es el programa, qué busca y en qué lugar del escrito entra cada respuesta;
- trae las citas literales de la Ley y el Reglamento, y prohíbe citar cualquier otra cosa (tampoco tesis de memoria);
- pide argumentar con silogismo jurídico, subsunción elemento por elemento y refutación anticipada;
- pide diagnóstico, texto por campo, tabla de validación y observaciones.

El prompt no lleva nombre, domicilio, correo, expediente ni folios; sí lleva la marca, las marcas citadas y lo que la
persona escribió. Lo que devuelve la IA se pega en la app, que sólo acepta los campos pedidos y lo pasa por el mismo
verificador: un artículo fuera del catálogo deja el escrito como borrador.

## Datos de ejemplo
Los oficios de `ejemplos/` son **ficticios**:
- denominaciones, titulares y números inventados (expedientes de la serie 99xxxxx);
- sin logos, firmas, sellos ni QR;
- cada página lleva la leyenda «DOCUMENTO FICTICIO — NO EMITIDO POR EL IMPI».

Se generan con `scripts/generar_oficios.py`. Los domicilios y correos de las respuestas de ejemplo también son
inventados.

## No es asesoría legal
La app informa y prepara un borrador a partir de tus respuestas. No sustituye a un abogado. El semáforo te dice cuándo
conviene buscar uno. Consulta siempre en el IMPI la tarifa vigente de cualquier pago.

## Librerías (pip)
streamlit, pypdf, pydantic v2, python-docx, fpdf2 (sólo para generar los PDFs de ejemplo), pytest.

## Decisiones técnicas
- **Página citada** = página del PDF en base 1. Los .txt llevan el marcador `<<<PÁG N>>>`.
- **Búsqueda literal de citas.** Sólo normaliza espacios y saltos de línea, y quita el encabezado que la Cámara de
  Diputados repite en cada hoja. No ignora acentos ni puntuación.
- **Catálogo como código fuente.** Se edita en `scripts/construir_catalogo.py`. La página de cada cita la calcula el
  código buscándola en la fuente; si la cita no aparece literal, el script falla.
- **Plazos, lecturas A y B.**
  - A: día de inicio + N meses.
  - B: surtimiento + N meses.
  - En ambas aplica el ajuste del art. 7 del Reglamento.
  - El motor también calcula el plazo adicional (art. 226 de la Ley; art. 8 del Reglamento), pero la app no lo muestra: la persona debe contestar dentro de los 2 meses.
  - Se muestra la fecha más temprana (criterio prudente) y la cadena completa va en el desplegable.
  - Los plazos en días (pago y alegatos) cuentan sólo hábiles (art. 21 de la Ley).
- **Inhábiles en JSON** con su fuente. Hay alerta si el cómputo toca un año sin acuerdo publicado (2028 en adelante).
  También la hay si la solicitud se presentó antes del 4-abr-2026 (transitorio segundo del decreto DOF 03-04-2026).
- **Lector sin IA.**
  - Frases normalizadas (sin acentos, minúsculas) con «…» como comodín.
  - Expresiones regulares para el expediente, el oficio, las fechas, el titular, la denominación y las anterioridades.
  - Las anterioridades sólo se toman si aparecen literal en el texto.
- **Verificador de artículos.** Cada «artículo N» debe decir si es de la Ley o del Reglamento, y existir (con su
  fracción) entre las citas de lo que se está contestando. También detiene fechas imposibles y texto de relleno.
- **Marca de agua.** Va en el encabezado de cada página y al inicio del documento, porque python-docx no trae marca de
  agua nativa.
- **Paquete para abogado.** Es una sección del mismo .docx: recorte 1, aplicado por tiempo.
- **Pago.** La app siempre recuerda pagar la tarifa y anexar el comprobante (art. 11, fr. VII, del Reglamento). El
  escrito lo anexa y lo pide en el petitorio, salvo que el requerimiento sea justamente la falta de pago. La guía de qué
  tarifa pagar queda para después.
- **Anterioridad (art. 173, fr. XVIII).** Cuatro rutas: argumentar que no hay confusión (signos y productos, con los
  factores de análisis), limitar los productos o servicios, presentar el consentimiento del titular o pedir
  la suspensión si ya se inició una acción contra la otra marca.
- **Plazo adicional.** El motor lo calcula (art. 226 de la Ley, art. 8 del Reglamento), pero la app no lo muestra: la
  persona debe contestar dentro de los 2 meses.
- **Lector probado contra oficios reales.** Se probó en local contra oficios y escritos reales del IMPI; ninguno está en
  el repo. Las pruebas del lector usan textos ficticios con esa redacción.
- **Límites de entrada:** PDF de 5 MB como máximo y 200,000 caracteres de texto (cabe un escrito de oposición de unas 40 páginas). Si el PDF no trae texto (escaneado), la
  app lo dice y pide pegar el texto.

## Limitaciones conocidas
- **PDFs escaneados:** no hay OCR. La app pide pegar el texto.
- **Oficios con redacción atípica:** el lector reconoce las frases del catálogo y sus variantes. Lo que no reconoce lo
  marca en rojo y sugiere abogado, pero puede no detectar un pedido redactado de forma muy distinta.
- **Inhábiles desde 2028:** no hay acuerdo publicado; la app lo advierte.
- **Alcance:** sólo el trámite de registro de marca, de la presentación a la resolución. Quedan fuera la declaración de
  uso, la renovación y los medios de defensa contra una negativa (ver «Fuera de alcance» en
  `catalogo/requerimientos.md`).
