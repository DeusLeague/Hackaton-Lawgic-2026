"""Del oficio a la contestación — una sola página, sin IA en tiempo de ejecución.

Correr: streamlit run app.py
"""
from datetime import date
from pathlib import Path

import streamlit as st

from motor import escrito as E
from motor.catalogo import Cita, cargar_catalogo, cargar_escrito_base
from motor.flujo import generar, medio_sugerido, plazo_para, respuestas_automaticas
from motor.lector import ErrorLectura, leer, texto_de_pdf, validar_texto
from motor.plazos import MEDIOS, calcular_surtimiento, fecha_larga
from motor.rutas import color_ruta, ruta_por_id

RAIZ = Path(__file__).resolve().parent
EJEMPLOS = {
    "Oficio 1 · te piden aclarar tus productos (forma)": "oficio_1_forma.pdf",
    "Oficio 2 · tu marca se parece a otras (anterioridad, art. 173 fr. XVIII)": "oficio_2_anterioridad.pdf",
    "Oficio 3 · tu marca sólo describe el producto (impedimento absoluto)": "oficio_3_impedimento_absoluto.pdf",
    "Oficio 4 · varios requerimientos a la vez (mixto)": "oficio_4_mixto.pdf",
}
SEMAFORO = {"verde": ("🟢", "Puedes hacerlo tú"), "amarillo": ("🟡", "Conviene asesoría"),
            "rojo": ("🔴", "Busca abogado ya")}

st.set_page_config(page_title="Del oficio a la contestación", page_icon="📄", layout="centered")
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
st.title("Del oficio a la contestación")
st.markdown("Entiende el oficio que te mandó el IMPI sobre tu marca y sal con tu escrito de respuesta.")
st.info("🔒 Todo se procesa en tu equipo. Tu documento no se guarda ni se envía a ningún lado. "
        "**Esto no es asesoría legal.**")

# ------------------------------------------------------------------ 1. sube tu oficio
st.header("1. Sube tu oficio")
ejemplo = st.selectbox("Probar con un oficio de ejemplo (ficticio)", ["—"] + list(EJEMPLOS))
subido = st.file_uploader("O sube tu oficio en PDF", type=["pdf"])
pegado = st.text_area("O pega aquí el texto del oficio", height=100)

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
    for k in [k for k in st.session_state if k.startswith(("h_", "ruta_"))]:
        del st.session_state[k]
    st.session_state["origen"] = origen

lec = leer(texto, cat)
reqs = [cat.por_id(i) for i in lec.ids]
st.caption(f"Leímos: expediente **{lec.expediente or '¿?'}** · oficio **{lec.numero_oficio or '¿?'}**"
           + (f" del {fecha_larga(lec.fecha_oficio)}" if lec.fecha_oficio else "")
           + (f" · marca **{lec.denominacion}**" if lec.denominacion else ""))
if lec.anterioridades:
    st.caption("Marcas citadas en el oficio: " + "; ".join(f"{a.tipo} {a.numero} «{a.denominacion}»"
                                                          for a in lec.anterioridades))
if lec.es_escrito_oposicion:
    st.warning("📄 Esto parece el **escrito de oposición de otra persona** (un tercero que se opone a tu marca), "
               "no un oficio del IMPI. Contestarlo exige revisar sus argumentos y pruebas: **busca abogado ya.** "
               "Abajo te damos el plazo y un paquete para tu abogado.")
if lec.pide_pago_contestacion:
    st.info("💳 El oficio te pide **pagar una tarifa y anexar el comprobante** a tu respuesta. "
            "Consulta en el IMPI la tarifa vigente.")

for nr in lec.no_reconocidos:
    st.error(f"🔴 **Requerimiento no reconocido → consulta a un abogado.**\n\n> {nr}")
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
fecha_medio = st.date_input(etiqueta, value=lec.fecha_notificacion or hoy, format="DD/MM/YYYY")
fecha_sol = st.date_input("¿Qué día presentaste tu solicitud de marca?", value=lec.fecha_solicitud or hoy,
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
    with st.container(border=True):
        st.subheader(r.nombre_claro)
        st.markdown("**Qué te piden.** " + r.que_te_piden)
        fundamento(r.fundamento)

        p = plazo_para([r], surte, fecha_sol)
        if p:
            dias = p.dias_restantes(hoy)
            st.markdown(f"**Cuánto tiempo tienes.** Tienes hasta el **{fecha_larga(p.vence)}** "
                        f"({'te quedan ' + str(dias) + ' días' if dias >= 0 else 'el plazo ya venció'}).")
            if r.plazo.admite_adicional:
                st.markdown(f"Si pagas plazo adicional (tarifa vigente del IMPI), tienes hasta el "
                            f"**{fecha_larga(p.vence_adicional)}**.")
            for a in p.alertas:
                st.warning(a)
            with st.expander("¿En qué se basa esto? (cómputo completo)"):
                for paso in p.cadena:
                    st.markdown(f"- `{paso.fecha.strftime('%d/%m/%Y')}` {paso.texto} — _{paso.fundamento}_")
                st.caption("Damos la fecha más temprana entre dos lecturas razonables del cómputo (A y B).")
                for c in (r.plazo.fundamento + r.plazo.fundamento_adicional + cat.fundamentos_generales["ajuste"]
                          + (cat.fundamentos_generales["transitorio_2026"] if p.alertas else [])):
                    st.markdown(f"**{c.referencia()}**\n\n> {c.texto}")
        st.markdown(f"**Si no lo atiendes.** {r.consecuencia}")
        fundamento(r.consecuencia_fundamento)

        st.markdown("**Qué puedes hacer.**")
        ruta_id = st.radio("Elige cómo responder", [x.id for x in r.rutas], key=f"ruta_{r.id}",
                           format_func=lambda x, r=r: ruta_por_id(r, x).nombre)
        ruta = ruta_por_id(r, ruta_id)
        st.markdown(ruta.explicacion)
        fundamento(ruta.fundamento)

        docs = r.documentos + ruta.documentos
        st.markdown("**Qué necesitas.** " + ("; ".join(docs) if docs else "Sólo tu escrito firmado."))

        color = color_ruta(r, ruta)
        icono, texto_color = SEMAFORO[color]
        st.markdown(f"**¿Necesitas abogado?** {icono} **{texto_color}.** "
                    f"{ruta.regla_semaforo if ruta.semaforo and ruta.semaforo == color else r.semaforo.regla}")
        selecciones.append(E.Seleccion(r, ruta))

# ------------------------------------------------------------------ preguntas
st.header("4. Responde unas preguntas")
huecos = E.huecos_requeridos(selecciones, base)
auto = respuestas_automaticas(lec)
if st.button("Llenar con respuestas de ejemplo (demo)"):
    for h in huecos:
        st.session_state[f"h_{h.id}"] = auto.get(h.id) or h.ejemplo or ""
respuestas = {}
for h in huecos:
    clave = f"h_{h.id}"
    if clave not in st.session_state:
        st.session_state[clave] = auto.get(h.id, "")
    campo = st.text_area if h.tipo == "texto_largo" else st.text_input
    respuestas[h.id] = campo(h.pregunta, key=clave, help=h.ayuda)
faltan = E.huecos_faltantes(selecciones, respuestas)
if faltan:
    st.warning("Te faltan: " + "; ".join(h.pregunta for h in faltan))
else:
    st.success("Ya respondiste todo.")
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
icono, texto_color = SEMAFORO[color]
plazo = plazo_para([s.req for s in selecciones], surte, fecha_sol)
salida = generar(lec, selecciones, respuestas, plazo, hoy, color, fecha_medio, fecha_sol)

st.markdown(f"Semáforo del oficio: {icono} **{texto_color}** (manda el color más alto).")
v = salida.verificacion
with st.expander("Verificación automática " + ("✅ todo en orden" if v.ok else "⚠️ hay pendientes"), expanded=not v.ok):
    st.markdown(f"- Artículos citados que existen en el catálogo: {'✅' if not v.articulos else '❌ ' + '; '.join(v.articulos)}")
    st.markdown(f"- Citas textuales que existen literal en la Ley o el Reglamento: {'✅' if not v.citas else '❌ ' + '; '.join(v.citas)}")
    st.markdown(f"- Fechas que salen del motor de plazos o del documento: {'✅' if not v.fechas else '❌ ' + ', '.join(v.fechas)}")
    st.markdown(f"- Datos sin llenar: {'✅ ninguno' if not v.huecos else '❌ ' + ', '.join(v.huecos)}")

nombre = f"contestacion_{lec.expediente or 'oficio'}"
if salida.listo_para_firmar:
    st.success("Tu escrito está listo para firmar y presentar.")
    st.download_button("⬇️ Descargar escrito listo para firmar (.docx)", salida.docx, file_name=f"{nombre}.docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", type="primary")
else:
    if color in ("amarillo", "rojo"):
        st.warning("Por el semáforo, tu escrito sale como BORRADOR con marca de agua e incluye un "
                   "paquete para tu abogado (resumen, fundamentos, cómputo del plazo y rutas).")
    if faltan or not v.ok:
        st.error("Mientras falten datos o la verificación no pase, sólo puedes descargar un borrador.")
    st.download_button("⬇️ Descargar BORRADOR + paquete para tu abogado (.docx)" if color != "verde"
                       else "⬇️ Descargar BORRADOR (.docx)", salida.docx, file_name=f"{nombre}_BORRADOR.docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", type="primary")
st.caption("Esto no es asesoría legal. Revisa el escrito antes de firmarlo. Consulta en el IMPI la tarifa vigente "
           "de cualquier pago.")
