"""Del oficio a la contestación — una sola página, sin IA en tiempo de ejecución.

Correr: streamlit run app.py
"""
from datetime import date
from pathlib import Path

import streamlit as st

import vista
from motor import escrito as E
from motor.catalogo import Cita, cargar_catalogo, cargar_escrito_base
from motor.flujo import generar, medio_sugerido, plazo_para, respuestas_automaticas
from motor.lector import ErrorLectura, leer, texto_de_pdf, validar_texto
from motor.prompt_llm import armar_prompt, campos_llm, leer_respuesta
from motor.plazos import MEDIOS, calcular_surtimiento, fecha_larga
from motor.rutas import color_ruta, ruta_por_id

RAIZ = Path(__file__).resolve().parent
EJEMPLOS = {
    "Oficio 1 · te piden aclarar tus productos (forma)": "oficio_1_forma.pdf",
    "Oficio 2 · tu marca se parece a otras (anterioridad, art. 173 fr. XVIII)": "oficio_2_anterioridad.pdf",
    "Oficio 3 · tu marca sólo describe el producto (impedimento absoluto)": "oficio_3_impedimento_absoluto.pdf",
    "Oficio 4 · varios requerimientos a la vez (mixto)": "oficio_4_mixto.pdf",
}

st.set_page_config(page_title="Del oficio a la contestación", page_icon=":material/description:", layout="wide")
vista.estilos()
cat = cargar_catalogo()
base = cargar_escrito_base()
hoy = date.today()


def fundamento(citas: list[Cita], titulo: str = "¿En qué se basa esto?"):
    with st.expander(titulo):
        if not citas:
            st.markdown("_Sin fundamento localizado en la Ley ni en el Reglamento._")
        for c in citas:
            st.markdown(f"**{c.referencia()}**")
            st.markdown(f"> {c.texto}")


# ------------------------------------------------------------------ encabezado
vista.encabezado("Del oficio a la", "contestación",
                 "Entiende el oficio que te mandó el IMPI sobre tu marca y sal con tu escrito de respuesta.",
                 "Todo se procesa en tu equipo. Tu documento no se guarda ni se envía a ningún lado.",
                 "Esto no es asesoría legal.")

# ------------------------------------------------------------------ 1. sube tu oficio
st.header("1. Sube tu oficio")
col_pdf, col_otro = st.columns(2, gap="large")
with col_pdf:
    subido = st.file_uploader("Tu oficio en PDF", type=["pdf"])
with col_otro:
    ejemplo = st.selectbox("Probar con un oficio de ejemplo (ficticio)", ["—"] + list(EJEMPLOS))
    pegado = st.text_area("O pega aquí el texto del oficio", height=110)

texto, origen = None, None
try:
    if subido is not None:
        texto, origen = texto_de_pdf(subido.getvalue()), subido.name
    elif pegado.strip():
        texto, origen = validar_texto(pegado), "texto pegado"
    elif ejemplo != "—":
        texto, origen = texto_de_pdf((RAIZ / "ejemplos" / EJEMPLOS[ejemplo]).read_bytes()), EJEMPLOS[ejemplo]
except ErrorLectura as e:
    st.error(str(e))

if not texto:
    st.stop()

if st.session_state.get("origen") != origen:  # nuevo documento: limpiamos respuestas
    for k in [k for k in st.session_state if k.startswith(("h_", "ruta_", "ia_"))]:
        del st.session_state[k]
    st.session_state["origen"] = origen

lec = leer(texto, cat)
reqs = [cat.por_id(i) for i in lec.ids]
# Desde aquí, dos columnas: el trabajo a la izquierda y la ficha del caso siempre a la vista a la derecha.
principal, lateral = st.columns([2.15, 1], gap="large")
lugar_ficha = lateral.container(key="caso").empty()
vista.ficha(lugar_ficha, lec, hoy)
principal.__enter__()
if lec.es_escrito_oposicion:
    st.warning("Esto parece el **escrito de oposición de otra persona** (un tercero que se opone a tu marca), "
               "no un oficio del IMPI. Contestarlo exige revisar sus argumentos y pruebas: **busca abogado ya.** "
               "Abajo te damos el plazo y un paquete para tu abogado.", icon=":material/gavel:")
st.info("**No olvides el pago.** Toda respuesta al IMPI debe ir pagada: paga la tarifa que corresponde y anexa "
        "el comprobante a tu escrito (art. 11, fracción VII, del Reglamento). Consulta en el IMPI la tarifa vigente."
        + (" **Tu oficio lo pide expresamente.**" if lec.pide_pago_contestacion else ""),
        icon=":material/payments:")

for nr in lec.no_reconocidos:
    st.error(f"**Requerimiento no reconocido → consulta a un abogado.**\n\n> {nr}", icon=":material/error:")
if not reqs and not lec.no_reconocidos:
    st.warning("No encontramos en este documento ningún requerimiento del catálogo. "
               "Si crees que sí te piden algo, consulta a un abogado.")
    st.stop()

con_respuesta = [r for r in reqs if r.pide_respuesta]
for r in reqs:
    if not r.pide_respuesta:
        st.success(f"**{r.nombre_claro}.** {r.que_te_piden}")
        fundamento(r.fundamento)
if not con_respuesta:
    if not lec.no_reconocidos:
        st.success("Este documento no te pide respuesta.")
    st.stop()

# ------------------------------------------------------------------ cómo te llegó
st.header("2. ¿Cómo te llegó el oficio?")
claves = list(MEDIOS)
medio = st.radio("Elige una opción", claves, format_func=MEDIOS.get, index=claves.index(medio_sugerido(lec)))
etiqueta = {"electronica_consultada": "¿Qué día lo abriste en el portal?",
            "electronica_no_consultada": "¿Qué día apareció en el portal?",
            "gaceta": "¿Qué día circuló la Gaceta?", "personal": "¿Qué día te lo entregaron?",
            "correo": "¿Qué día te lo entregaron?"}[medio]
col_medio, col_sol = st.columns(2, vertical_alignment="bottom")
fecha_medio = col_medio.date_input(etiqueta, value=lec.fecha_notificacion or hoy, format="DD/MM/YYYY")
fecha_sol = col_sol.date_input("¿Qué día presentaste tu solicitud de marca?", value=lec.fecha_solicitud or hoy,
                               format="DD/MM/YYYY")
surte, explica, art_surte = calcular_surtimiento(medio, fecha_medio)
st.markdown(f"La notificación surte efectos el **{fecha_larga(surte)}**. {explica}")
clave_surt = {"electronica_consultada": "surtimiento_electronica", "electronica_no_consultada": "surtimiento_electronica",
              "gaceta": "surtimiento_gaceta", "personal": "surtimiento_personal", "correo": "surtimiento_personal"}[medio]
fundamento(cat.fundamentos_generales[clave_surt] + cat.fundamentos_generales["inicio"])

# ------------------------------------------------------------------ requerimientos
st.header("3. Qué te piden y qué puedes hacer")
selecciones = []
for r in con_respuesta:
    with st.container(key=f"req_{r.id}"):
        st.subheader(r.nombre_claro)
        st.markdown("#### Qué te piden\n\n" + r.que_te_piden)
        fundamento(r.fundamento)

        p = plazo_para([r], surte, fecha_sol)
        if p:
            st.markdown("#### Cuánto tiempo tienes")
            vista.plazo(p, surte, hoy)
            for a in p.alertas:
                st.warning(a)
            with st.expander("¿En qué se basa esto? (cómputo completo)"):
                for paso in E.pasos_visibles(p):
                    st.markdown(f"- `{paso.fecha.strftime('%d/%m/%Y')}` {paso.texto} — _{paso.fundamento}_")
                st.caption("Damos la fecha más temprana entre dos lecturas razonables del cómputo (A y B).")
                for c in (r.plazo.fundamento + cat.fundamentos_generales["ajuste"]
                          + (cat.fundamentos_generales["transitorio_2026"] if p.alertas else [])):
                    st.markdown(f"**{c.referencia()}**\n\n> {c.texto}")
        st.markdown(f"#### Si no lo atiendes\n\n{r.consecuencia}")
        fundamento(r.consecuencia_fundamento)

        st.markdown("#### Qué puedes hacer")
        ruta_id = st.radio("Elige cómo responder", [x.id for x in r.rutas], key=f"ruta_{r.id}",
                           format_func=lambda x, r=r: ruta_por_id(r, x).nombre, label_visibility="collapsed")
        ruta = ruta_por_id(r, ruta_id)
        st.markdown(ruta.explicacion)
        fundamento(ruta.fundamento)

        docs = r.documentos + ruta.documentos
        if not any("omprobante de pago" in d for d in docs):
            docs = docs + ["El comprobante de pago de la tarifa"]
        st.markdown("#### Qué necesitas\n\n" + "\n".join(f"- {d}" for d in ["Tu escrito firmado"] + docs)
                    + "\n\nSi tus respuestas piden otro documento, te lo decimos en el paso 5.")

        color = color_ruta(r, ruta)
        st.markdown("#### ¿Necesitas abogado?")
        vista.semaforo(color, ruta.regla_semaforo if ruta.semaforo and ruta.semaforo == color else r.semaforo.regla)
        selecciones.append(E.Seleccion(r, ruta))

# ------------------------------------------------------------------ preguntas
st.header("4. Responde unas preguntas")
auto = respuestas_automaticas(lec)
todos = {h.id: h for h in base.huecos() + [h for s in selecciones for h in s.ruta.huecos]}


def llenar_ejemplo():
    """Llena sólo lo que aplica: una respuesta puede abrir o cerrar otras preguntas."""
    resp = {}
    while faltan_ej := E.huecos_faltantes(selecciones, resp):
        for h in faltan_ej:
            resp[h.id] = auto.get(h.id) or h.ejemplo
    for k, v in resp.items():
        st.session_state[f"h_{k}"] = v


st.button("Llenar con respuestas de ejemplo (demo)", on_click=llenar_ejemplo)
respuestas = {k: st.session_state.get(f"h_{k}") or auto.get(k) or "" for k in todos}
for h in list(todos.values()):
    if h.id not in {x.id for x in E.huecos_requeridos(selecciones, base, respuestas)}:
        continue  # no aplica con lo que ya respondiste
    clave = f"h_{h.id}"
    pregunta, ayuda = E.a_servicios(h.pregunta, respuestas), E.a_servicios(h.ayuda or "", respuestas) or None
    if clave not in st.session_state:
        st.session_state[clave] = auto.get(h.id) or (None if h.tipo == "opcion" else "")
    if h.tipo == "opcion":
        respuestas[h.id] = st.radio(pregunta, [o.valor for o in h.opciones], key=clave, help=ayuda, index=None,
                                    format_func=lambda v, h=h: E.a_servicios(h.opcion(v).etiqueta, respuestas)) or ""
    else:
        campo = st.text_area if h.tipo == "texto_largo" else st.text_input
        respuestas[h.id] = campo(pregunta, key=clave, help=ayuda,
                                 placeholder="Por ejemplo: " + h.ejemplo if h.ejemplo else None)
activas = {h.id for h in E.huecos_requeridos(selecciones, base, respuestas)}
respuestas = {k: v for k, v in respuestas.items() if k in activas}
faltan = E.huecos_faltantes(selecciones, respuestas)
if faltan:
    st.warning("Te faltan: " + "; ".join(E.a_servicios(h.pregunta, respuestas) for h in faltan))
else:
    st.success("Ya respondiste todo.")
plazo = plazo_para([s.req for s in selecciones], surte, fecha_sol)
impide, alertas = E.avisos(selecciones, respuestas, plazo, hoy, fecha_sol)
for x in impide:
    st.error(x, icon=":material/block:")
for x in alertas:
    st.warning(x, icon=":material/warning:")

# ------------------------------------------------------------------ mejora con tu IA
con_prompt = [s for s in selecciones if campos_llm(s, respuestas)]
if con_prompt:
    with st.expander("Mejora tus respuestas con la IA que prefieras (opcional)", icon=":material/edit_note:"):
        st.markdown("Te damos un prompt con tu caso, los artículos que sí se pueden citar y las reglas de redacción. "
                    "Cópialo en ChatGPT, Claude, Gemini o la que uses; te ayudará a elaborar, mejorar y revisar tu texto.")
        st.info("La app no envía nada: tú decides dónde pegarlo. Quitamos tu nombre, domicilio, correo, expediente y "
                "folios, pero **el prompt sí lleva tu marca, las marcas citadas y lo que escribiste**. Revísalo antes de pegarlo.",
                icon=":material/lock:")
        s_ia = con_prompt[0] if len(con_prompt) == 1 else st.selectbox(
            "¿Qué respuesta quieres trabajar?", con_prompt, format_func=lambda s: s.req.nombre_claro)
        prompt = armar_prompt(s_ia, respuestas, lec, impide + alertas)
        st.markdown("**1. Copia el prompt** (botón de copiar, arriba a la derecha del recuadro) **o descárgalo.**")
        st.code(prompt, language="markdown", height=220)
        st.download_button("Descargar prompt (.md)", prompt, file_name=f"prompt_{s_ia.ruta.id}.md",
                           mime="text/markdown", icon=":material/download:")

        def aplicar_ia(campos=tuple(h.id for h in campos_llm(s_ia, respuestas))):
            nuevas, av = leer_respuesta(st.session_state.get("ia_respuesta", ""), set(campos))
            for k, v in nuevas.items():
                st.session_state[f"h_{k}"] = v
            st.session_state["ia_resultado"] = (len(nuevas), av)

        st.text_area("**2. Pega aquí lo que te devolvió** (el bloque con los campos entre [[ ]])", key="ia_respuesta", height=150)
        st.button("Pasar el texto a mis respuestas", on_click=aplicar_ia)
        if "ia_resultado" in st.session_state:
            n, av = st.session_state["ia_resultado"]
            if n:
                st.success(f"Actualizamos {n} {'respuesta' if n == 1 else 'respuestas'}. Léelas arriba y confirma que todo "
                           "sea cierto. Los artículos se verifican en el paso 5.")
            for a in av:
                st.warning(a)
with st.expander("¿Por qué te pedimos estos datos? (requisitos de todo escrito)"):
    for req in base.requisitos:
        st.markdown(f"- {req.descripcion}")
        for c in req.fundamento:
            st.markdown(f"  - **{c.referencia()}**: “{c.texto}”")

# ------------------------------------------------------------------ escrito
st.header("5. Tu escrito")
color = E.color_de(selecciones, len(lec.no_reconocidos))
for s in selecciones:
    color = max([color, color_ruta(s.req, s.ruta)], key=["verde", "amarillo", "rojo"].index)
salida = generar(lec, selecciones, respuestas, plazo, hoy, color, fecha_medio, fecha_sol)

vista.ficha(lugar_ficha, lec, hoy, plazo, color, len(faltan), salida.listo_para_firmar)
vista.semaforo(color, "Es el semáforo de todo el oficio: manda el color más alto.")
v = salida.verificacion
SI, NO = ":green[:material/check_circle:]", ":red[:material/cancel:]"
with st.expander("Verificación automática: " + ("todo en orden" if v.ok else "hay pendientes"), expanded=not v.ok,
                 icon=":material/verified:" if v.ok else ":material/pending_actions:"):
    st.markdown(f"- Artículos citados que existen en el catálogo: {SI if not v.articulos else NO + ' ' + '; '.join(v.articulos)}")
    st.markdown(f"- Citas textuales que existen literal en la Ley o el Reglamento: {SI if not v.citas else NO + ' ' + '; '.join(v.citas)}")
    st.markdown(f"- Fechas que salen del motor de plazos o del documento: {SI if not v.fechas else NO + ' ' + ', '.join(v.fechas)}")
    st.markdown(f"- Datos sin llenar: {f'{SI} ninguno' if not v.huecos else NO + ' ' + ', '.join(v.huecos)}")

anexos = E.documentos(selecciones, respuestas)
if "falta_pago" not in {s.req.id for s in selecciones}:
    anexos.append("Comprobante de pago de la tarifa por contestar el oficio")
st.markdown("#### Qué debes anexar\n\n" + "\n".join(f"- {d}" for d in anexos))

nombre = f"contestacion_{lec.expediente or 'oficio'}"
if salida.listo_para_firmar:
    st.success("Tu escrito está listo para firmar y presentar.")
    st.download_button("Descargar escrito listo para firmar (.docx)", salida.docx, file_name=f"{nombre}.docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", type="primary",
                       icon=":material/download:")
else:
    if color in ("amarillo", "rojo"):
        st.warning("Por el semáforo, tu escrito sale como BORRADOR con marca de agua e incluye un "
                   "paquete para tu abogado (resumen, fundamentos, cómputo del plazo y rutas).")
    if faltan or not v.ok or salida.impide:
        st.error("Mientras falten datos, haya algo por resolver o la verificación no pase, sólo puedes descargar un borrador.")
    st.download_button("Descargar BORRADOR + paquete para tu abogado (.docx)" if color != "verde"
                       else "Descargar BORRADOR (.docx)", salida.docx, file_name=f"{nombre}_BORRADOR.docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", type="primary",
                       icon=":material/download:")
st.caption("Esto no es asesoría legal. Revisa el escrito antes de firmarlo. Consulta en el IMPI la tarifa vigente "
           "de cualquier pago.")
