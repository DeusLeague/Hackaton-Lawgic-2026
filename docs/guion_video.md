# Guion del video — 2:45

Grabación a las 16:00. Pantalla a 1920×1080, navegador al 110 %. Antes de grabar: `streamlit run app.py` abierto, el
selector en «—» y Word listo para abrir el .docx descargado. En cada oficio, marca «Leí mi oficio completo y no me piden
nada más» antes de bajar a las preguntas.

## 1 · El problema (0:00–0:25)
**Pantalla:** el PDF `ejemplos/oficio_2_anterioridad.pdf` abierto, con zoom en el párrafo del art. 173 fr. XVIII.

> «Rosa tiene una panadería. Registró su marca sola en el portal del IMPI y hoy le llegó esto: un oficio con
> artículos, fracciones y un plazo que corre. Si no contesta a tiempo, pierde su trámite. Y no sabe ni qué le piden.»

## 2 · La solución funcionando (0:25–1:35)
**Pantalla:** la app.
1. (0:25) Selector → «Oficio 2». «Sube el oficio. Se procesa en la computadora donde corre la app; no se guarda nada.»
2. (0:35) Muestra lo leído: expediente, marca y las dos marcas citadas. «Lo leyó sin IA: reglas y el catálogo.»
3. (0:45) «¿Cómo te llegó?» → portal, 21 de octubre. «Tienes hasta el **6 de enero de 2027**.» Abre «cómputo
   completo»: «Dos meses desde el 22 de octubre; caen el 22 de diciembre, en vacaciones del IMPI, y se recorre al
   primer hábil.»
4. (1:00) «Qué te piden», en claro. Abre «¿En qué se basa esto?»: «Artículo 173, fracción XVIII, cita textual, página 49.»
5. (1:10) Rutas: explicar que no hay confusión, presentar consentimiento o pedir suspensión. Semáforo 🟡.
6. (1:20) «Llenar con respuestas de ejemplo» → verificación ✅ → descarga. Abre el .docx en Word: escrito con
   expediente, manifestaciones y petitorios; marca de agua «BORRADOR — REVÍSALO CON UN ABOGADO»; última página: paquete
   para tu abogado con la cadena del plazo.
7. (1:30) Cambio rápido al **oficio 5** (forma, con plazo vigente): marca «Leí mi oficio completo», «Llenar con respuestas
   de ejemplo» → 🟢 → «Descargar escrito listo para firmar». Las fechas ya vienen en el oficio. No uses el oficio 1: su
   plazo ya venció y la app lo bloquea.

## 3 · Cómo se construyó (1:35–2:05)
**Pantalla:** el repo en GitHub, `git log --oneline` y `catalogo/requerimientos.md`.

> «Se construyó hoy, por fases: el motor de plazos con 8 casos verificados, el catálogo de requerimientos sacado de la
> Ley y el Reglamento vigentes, el lector, el escrito y el verificador. Cada fase tiene su commit. El abogado valida el
> catálogo; el código no inventa nada en tiempo de ejecución.»

## 4 · Tecnología (2:05–2:25)
**Pantalla:** el diagrama de arquitectura del README y `pytest` en verde (295 pruebas).

> «Python, Streamlit, pypdf, pydantic, python-docx. Sin base de datos ni servidores: corre local. Doscientas noventa y cinco
> pruebas: plazos, citas literales, lector y verificador.»

## 5 · Cómo se usó la IA (2:25–2:45)
**Pantalla:** `tests/test_citas.py` corriendo y una cita del JSON junto a la misma frase en `fuentes/LFPPI.txt`.

> «La IA está en la construcción: Claude leyó la ley, extrajo el catálogo, redactó las plantillas y los oficios
> ficticios. Y el código verifica cada una de las 166 citas, palabra por palabra, contra la fuente. Si no está en la
> ley, no entra. Y si quieres mejorar tus respuestas, la app te arma un prompt con tu caso, sin tus datos personales,
> para la IA que prefieras. Del oficio a la contestación.»
