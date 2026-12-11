"""Arma el escrito de contestación. Estructura fija en código; el texto jurídico sale del catálogo.

Primero se construye un modelo de texto (lista de bloques), que es lo que revisa el verificador.
Después ese mismo modelo se convierte en .docx.
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Pt, RGBColor

from motor.catalogo import (RE_HUECO, EscritoBase, Hueco, Opcion, Requerimiento, Ruta, cargar_escrito_base,
                            color_mayor, condicion_de, cumple)
from motor.lector import Lectura
from motor.plazos import ResultadoPlazo, fecha_corta

AVISO = ("Esto no es asesoría legal. Este documento se generó con una herramienta informativa a partir de "
         "tus respuestas; revísalo antes de firmarlo.")
MARCA_AGUA = "BORRADOR — REVÍSALO CON UN ABOGADO ANTES DE PRESENTAR"
ORDINALES_F = ["PRIMERA", "SEGUNDA", "TERCERA", "CUARTA", "QUINTA", "SEXTA", "SÉPTIMA", "OCTAVA"]
ORDINALES = ["PRIMERO", "SEGUNDO", "TERCERO", "CUARTO", "QUINTO", "SEXTO", "SÉPTIMO", "OCTAVO"]
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_texto(d: date) -> str:
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


@dataclass
class Seleccion:
    req: Requerimiento
    ruta: Ruta


@dataclass
class Bloque:
    tipo: str        # titulo, subtitulo, parrafo, centrado, salto, firma, lista
    texto: str = ""
    seccion: str = "escrito"   # escrito / instrucciones / abogado


@dataclass
class Escrito:
    bloques: list[Bloque] = field(default_factory=list)
    color: str = "verde"
    borrador: bool = False
    motivos_borrador: list[str] = field(default_factory=list)

    def texto(self, seccion: Optional[str] = None) -> str:
        return "\n".join(b.texto for b in self.bloques if seccion is None or b.seccion == seccion)


def rellenar(plantilla: str, respuestas: dict[str, str]) -> str:
    """Sustituye [[hueco]] por su respuesta; deja el hueco visible si falta."""
    def sub(m):
        v = (respuestas.get(m.group(1)) or "").strip()
        if not v:
            return m.group(0)
        if plantilla[m.end(): m.end() + 1] == ".":  # la plantilla ya pone el punto
            v = v.rstrip(" .;,")
        if plantilla[: m.start()].endswith(". "):   # empieza oración
            v = v[:1].upper() + v[1:]
        return v
    texto = RE_HUECO.sub(sub, plantilla)
    # Contracciones obligatorias cuando la respuesta empieza con "el" ("respecto de el registro" -> "del registro").
    return re.sub(r"\b(de|a) el\b", lambda m: m.group(1) + "l", texto)


# Cuando firma un representante, el escrito habla de la persona solicitante en tercera persona.
EN_REPRESENTACION = [
    ("favorezca mis intereses", "favorezca los intereses de la persona solicitante"),
    ("En todo lo que me beneficie", "En todo lo que beneficie a la persona solicitante"),
    ("a mi derecho", "al derecho de la persona solicitante"),
    ("que promoví", "que la persona solicitante promovió"),
    ("que he efectuado", "que la persona solicitante ha efectuado"),
    ("para los que solicito el registro", "para los que se solicita el registro"),
    ("la marca que solicito", "la marca que se solicita"),
    ("presentada a mi solicitud", "presentada a la solicitud"),
    ("me fue notificado", "fue notificado"),
    ("me comunicó", "comunicó"),
    ("me concedió", "concedió"),
]


def hay_representante(respuestas: dict[str, str]) -> bool:
    return respuestas.get("quien_firma") in ("rep_fisica", "rep_moral")


def a_servicios(texto: str, respuestas: dict[str, str]) -> str:
    """Si la marca es para servicios, el texto fijo habla de servicios ("productos o servicios" no cambia)."""
    if respuestas.get("tipo_oferta") != "servicios":
        return texto
    return re.sub(r"\b([Pp])roducto(s?)\b(?! o servicio)",
                  lambda m: ("S" if m.group(1) == "P" else "s") + "ervicio" + m.group(2), texto)


def adaptar(texto: str, respuestas: dict[str, str]) -> str:
    """Ajusta el texto fijo (nunca las respuestas) a quién firma y a qué distingue la marca."""
    if hay_representante(respuestas):
        for a, b in EN_REPRESENTACION:
            texto = texto.replace(a, b)
    return a_servicios(texto, respuestas)


def huecos_activos(huecos: list[Hueco], respuestas: dict[str, str]) -> list[Hueco]:
    return [h for h in huecos if cumple(h.si, respuestas)]


def parrafos(plantilla: str, huecos: list[Hueco], respuestas: dict[str, str]) -> list[str]:
    """Plantilla → párrafos finales: condiciones, texto de las opciones elegidas, persona y respuestas."""
    opciones = {h.id: h.opcion(respuestas.get(h.id)) for h in huecos if h.tipo == "opcion"}

    def opcion(m):
        o = opciones.get(m.group(1))
        return o.texto if o else m.group(0)
    out = []
    for p in plantilla.split("\n\n"):
        si, texto = condicion_de(p)
        if cumple(si, respuestas):
            texto = rellenar(adaptar(RE_HUECO.sub(opcion, texto), respuestas),
                             {k: v for k, v in respuestas.items() if k not in opciones})
            out += [x.strip() for x in texto.split("\n") if x.strip()]
    return out


def anexos_por_confirmar(selecciones: list[Seleccion], huecos: list[Hueco], respuestas: dict[str, str]) -> bool:
    """¿El escrito dice que acompaña algo además del pago por contestar (que tiene su propia pregunta)?"""
    docs = [d for s in selecciones for d in s.req.documentos + s.ruta.documentos
            if s.req.id == "falta_pago" or not d.startswith("Comprobante de pago")]
    elegidas = [h.opcion(respuestas.get(h.id)) for h in huecos_activos(huecos, respuestas) if h.tipo == "opcion"]
    return bool(docs or [d for o in elegidas if o for d in o.documentos])


PENDIENTE_PAGO = "[PENDIENTE: pagar la tarifa y anexar el comprobante antes de declarar que se acompaña.]"
PENDIENTE_ANEXO = " [PENDIENTE: confirmar que ya se tiene y se anexa lo que aquí se menciona.]"
RE_ANEXA = re.compile(r"acompañ[oa]n? al presente|\bexhibo\b|que acompaño|Tener por exhibidos los documentos")


def marcar_pendientes(e: Escrito, respuestas: dict[str, str]) -> None:
    """Lo que la persona dijo que todavía no tiene no se afirma, ni siquiera en el borrador."""
    for b in e.bloques:
        if b.seccion != "escrito":
            continue
        if re.search(r"(?:acompaño al presente|Tener por exhibido) el comprobante de pago", b.texto):
            if respuestas.get("pago_contestacion") == "no":
                b.texto = PENDIENTE_PAGO
        elif respuestas.get("anexos_listos") == "no" and RE_ANEXA.search(b.texto):
            b.texto += PENDIENTE_ANEXO


def huecos_requeridos(selecciones: list[Seleccion], base: Optional[EscritoBase] = None,
                      respuestas: Optional[dict[str, str]] = None) -> list[Hueco]:
    """Preguntas que sí aplican a lo elegido. Sin respuestas, supone las de ejemplo."""
    base = base or cargar_escrito_base()
    todos = base.huecos() + [h for s in selecciones for h in s.ruta.huecos]
    if respuestas is None:
        respuestas = {h.id: h.ejemplo for h in todos}
    ids = {s.req.id for s in selecciones}
    sobran = ({"pago_contestacion"} if "falta_pago" in ids else set()) | (
        {"acredita_representacion"} if "personalidad" in ids else set())
    if not anexos_por_confirmar(selecciones, todos, respuestas):
        sobran.add("anexos_listos")
    vistos, out = set(), []
    for h in huecos_activos(todos, respuestas):
        if h.id not in vistos and h.id not in sobran:
            vistos.add(h.id)
            out.append(h)
    return out


def huecos_faltantes(selecciones: list[Seleccion], respuestas: dict[str, str]) -> list[Hueco]:
    return [h for h in huecos_requeridos(selecciones, respuestas=respuestas) if not (respuestas.get(h.id) or "").strip()]


def opciones_elegidas(selecciones: list[Seleccion], respuestas: dict[str, str]) -> list[Opcion]:
    out = [h.opcion(respuestas.get(h.id)) for h in huecos_requeridos(selecciones, respuestas=respuestas)
           if h.tipo == "opcion"]
    return [o for o in out if o]


def documentos(selecciones: list[Seleccion], respuestas: dict[str, str]) -> list[str]:
    out = [d for s in selecciones for d in s.req.documentos + s.ruta.documentos]
    out += [d for o in opciones_elegidas(selecciones, respuestas) for d in o.documentos]
    return list(dict.fromkeys(out))


RE_EMPRESA = re.compile(r"\b(S\.?\s?A\.?|S\.? de R\.?\s?L\.?|S\.?\s?A\.?\s?S\.?|A\.\s?C\.|S\.\s?C\.)(\s|,|$)|de C\.?\s?V\.?", re.I)


def avisos(selecciones: list[Seleccion], respuestas: dict[str, str], fecha_solicitud: Optional[date] = None) -> tuple[list[str], list[str]]:
    """(impedimentos para firmar, alertas) que resultan de cruzar las respuestas entre sí. Plazo y fechas: revision.py."""
    elegidas = opciones_elegidas(selecciones, respuestas)
    impide, alerta = [o.impide for o in elegidas if o.impide], [o.alerta for o in elegidas if o.alerta]
    if any("POR CONFIRMAR" in (v or "").upper() for v in respuestas.values()):
        impide.append("Una de tus respuestas todavía dice «POR CONFIRMAR». Completa ese dato o quítalo.")
    if respuestas.get("quien_firma") == "propio" and RE_EMPRESA.search(respuestas.get("nombre_promovente") or ""):
        impide.append("El solicitante parece ser una empresa: debe firmar su representante, no «por propio derecho» "
                      "(art. 27 de la Ley).")
    if hay_representante(respuestas) and any(s.ruta.id == "limitar_productos" for s in selecciones):
        texto = ("Para que un representante limite productos o servicios se necesita un poder, general o especial, para "
                 "actos de dominio (art. 27, fracción V, de la Ley).")
        forma = respuestas.get("acredita_representacion")
        if forma in ("carta_poder", "protesta"):
            impide.append(texto)
        elif forma == "acreditada":
            alerta.append(texto + " Confirma que el que ya está en el expediente lo sea.")
    if fecha_solicitud and respuestas.get("fecha_prioridad"):
        from motor.plazos import sumar_meses
        from motor.verificador import fechas_en
        for f in fechas_en(respuestas["fecha_prioridad"])[:1]:
            if f > fecha_solicitud or sumar_meses(f, 6)[0] < fecha_solicitud:
                impide.append("Tu solicitud en México no está dentro de los seis meses siguientes a la extranjera (art. "
                              "218 de la Ley). Revisa las fechas con un abogado.")
    return list(dict.fromkeys(impide)), list(dict.fromkeys(alerta))


def color_de(selecciones: list[Seleccion], no_reconocidos: int = 0) -> str:
    colores = [s.req.semaforo.color for s in selecciones] + [s.ruta.semaforo for s in selecciones if s.ruta.semaforo]
    if no_reconocidos:
        colores.append("rojo")
    return color_mayor(colores)


ASUNTOS = {"forma_productos_servicios": "REQUISITOS", "forma_datos_solicitud": "REQUISITOS",
           "falta_pago": "REQUISITOS", "personalidad": "REQUISITOS", "prioridad": "REQUISITOS",
           "anterioridad_173_xviii": "CITA DE ANTERIORIDAD", "impedimento_descriptivo_173_iv": "IMPEDIMENTO LEGAL",
           "impedimento_absoluto_otro": "IMPEDIMENTO LEGAL", "oposicion": "OPOSICIÓN", "alegatos_229": "ALEGATOS"}
PROEMIO = {"REQUISITOS": "diversos requisitos", "CITA DE ANTERIORIDAD": "una cita de anterioridad",
           "IMPEDIMENTO LEGAL": "un impedimento legal", "OPOSICIÓN": "la oposición presentada a mi solicitud",
           "ALEGATOS": "la apertura del periodo de alegatos"}


def _derecho(selecciones: list[Seleccion], respuestas: dict[str, str], con_pago: bool = False) -> str:
    """Párrafo DERECHO armado sólo con los artículos (y fracciones) citados en el catálogo para lo elegido."""
    por_fuente: dict[str, dict[str, list[str]]] = {"LFPPI": {}, "Reg_LFPPI": {}}
    citas = [c for s in selecciones for c in s.req.fundamento + s.ruta.fundamento]
    citas += [c for o in opciones_elegidas(selecciones, respuestas) for c in o.fundamento]
    for c in citas:
        if not c.articulo.split()[0].isdigit():
            continue
        fr = por_fuente[c.fuente].setdefault(c.articulo, [])
        if c.fraccion and c.fraccion not in fr:
            fr.append(c.fraccion)
    if con_pago:  # el comprobante de pago que acompaña toda promoción
        fr = por_fuente["Reg_LFPPI"].setdefault("11", [])
        if "VII" not in fr:
            fr.append("VII")
    def lista(arts: dict[str, list[str]]) -> str:
        xs = []
        for a in sorted(arts, key=lambda a: int(a.split()[0])):
            fr = sorted(arts[a], key=lambda f: ROMANOS.index(f) if f in ROMANOS else len(ROMANOS))
            xs.append(a if not fr else f"{a}, fracción {fr[0]}" if len(fr) == 1
                      else f"{a}, fracciones {', '.join(fr[:-1])} y {fr[-1]}")
        return xs[0] if len(xs) == 1 else "; ".join(xs[:-1]) + " y " + xs[-1]
    nombres = {"LFPPI": "de la Ley Federal de Protección a la Propiedad Industrial",
               "Reg_LFPPI": "del Reglamento de la Ley Federal de Protección a la Propiedad Industrial"}
    partes = [f"{'el artículo' if len(arts) == 1 else 'los artículos'} {lista(arts)} {nombres[f]}"
              for f, arts in por_fuente.items() if arts]
    return "Son aplicables al presente asunto " + ", así como ".join(partes) + "."


def construir(lectura: Lectura, selecciones: list[Seleccion], respuestas: dict[str, str],
              plazo: Optional[ResultadoPlazo], hoy: date, color: str,
              fecha_notificacion: Optional[date] = None, fecha_solicitud: Optional[date] = None) -> Escrito:
    e = Escrito(color=color)
    B = lambda tipo, texto="", seccion="escrito": e.bloques.append(Bloque(tipo, texto, seccion))
    r = respuestas
    denominacion = lectura.denominacion or "la marca solicitada"
    fecha_notificacion = fecha_notificacion or (plazo.surte if plazo else None)
    fecha_solicitud = fecha_solicitud or lectura.fecha_solicitud

    # Rubro
    asuntos = list(dict.fromkeys(ASUNTOS.get(s.req.id, "REQUISITOS") for s in selecciones))
    B("derecha", f"EXPEDIENTE DE MARCA: {rellenar('[[numero_expediente]]', r)}")
    B("derecha", f"SIGNO DISTINTIVO: {denominacion}")
    if lectura.numero_oficio:
        B("derecha", f"OFICIO: {lectura.numero_oficio}")
    B("derecha", "ASUNTO: CONTESTACIÓN A OFICIO DE " + " Y ".join(asuntos) + ".")
    # Destinatario
    for linea in ("H. INSTITUTO MEXICANO DE LA PROPIEDAD INDUSTRIAL", "DIRECCIÓN DIVISIONAL DE MARCAS",
                  "P R E S E N T E."):
        B("negrita", linea)
    # Comparecencia
    T = lambda texto: adaptar(texto, r)
    ids, rutas = {s.req.id for s in selecciones}, {s.ruta.id for s in selecciones}
    if hay_representante(r):
        if "personalidad" in ids:
            personalidad = "personalidad que acredito en los términos del presente escrito"
        else:
            h = next(h for h in cargar_escrito_base().huecos() if h.id == "acredita_representacion")
            o = h.opcion(r.get("acredita_representacion"))
            personalidad = o.texto if o else "[[acredita_representacion]]"
            # Persona física: fracción I; empresa: fracción II (facultades e instrumento en la carta).
            personalidad = personalidad.replace("[[fraccion_carta_poder]]", "II" if r.get("quien_firma") == "rep_moral" else "I")
        quien = ("[[nombre_representante]], en representación de [[nombre_promovente]], solicitante de la marca citada "
                 f"al rubro, {personalidad}, ")
    else:
        quien = ("[[nombre_promovente]], por mi propio derecho y en mi carácter de solicitante de la marca citada al "
                 "rubro, ")
    B("parrafo", rellenar(
        quien + "señalando como domicilio para oír y recibir notificaciones el ubicado en [[domicilio_notificaciones]] y "
        "como correo electrónico [[correo_electronico]], ante esta H. Autoridad respetuosamente comparezco y:", r))
    B("titulo", "E X P O N G O")
    oficio = f"oficio {lectura.numero_oficio}" if lectura.numero_oficio else "oficio"
    if lectura.fecha_oficio:
        oficio += f" de fecha {fecha_texto(lectura.fecha_oficio)}"
    notif = T(f", el cual manifiesto bajo protesta de decir verdad que me fue notificado el "
             f"{fecha_texto(fecha_notificacion)}") if fecha_notificacion else ""
    temas = [PROEMIO[a] for a in asuntos]
    temas = temas[0] if len(temas) == 1 else ", ".join(temas[:-1]) + " y " + temas[-1]
    B("parrafo", T(f"Que por medio del presente escrito, dentro del plazo concedido por esa H. Autoridad, vengo a dar "
                   f"contestación al {oficio}{notif}, mediante el cual esa H. Autoridad me comunicó {temas}."))
    # Antecedentes
    B("titulo", "A N T E C E D E N T E S")
    ant = []
    presente = "la persona solicitante presentó" if hay_representante(r) else "presenté"
    cuando = f"Con fecha {fecha_texto(fecha_solicitud)} {presente}" if fecha_solicitud else presente[0].upper() + presente[1:]
    ant.append(f"{cuando} ante ese Instituto la solicitud de registro de la marca {denominacion}, a la que "
               f"correspondió el expediente citado al rubro.")
    ant.append(T(f"Mediante el {oficio}, esa H. Autoridad me comunicó lo señalado en el proemio y me concedió plazo "
                 f"para manifestar lo que a mi derecho convenga."))
    for i, a in enumerate(ant):
        B("parrafo", f"{ROMANOS[i]}. {a}")
    # Manifestaciones
    B("titulo", "M A N I F E S T A C I O N E S")
    for i, s in enumerate(selecciones):
        B("subtitulo", f"{ORDINALES[i]}. RESPECTO DE: {s.req.nombre_tecnico.upper()}.")
        for parrafo in parrafos(s.ruta.plantilla, s.ruta.huecos, r):
            B("parrafo", parrafo)
    paga_aparte = "falta_pago" in ids
    if not paga_aparte:  # toda promoción va pagada (art. 11, fr. VII, del Reglamento)
        B("parrafo", "Asimismo, a efecto de dar cumplimiento integral a lo requerido, y en términos del artículo 11, "
                     "fracción VII, del Reglamento de la Ley Federal de Protección a la Propiedad Industrial, "
                     "acompaño al presente el comprobante de pago de la tarifa correspondiente.")
    # Pruebas
    pruebas = list(dict.fromkeys(x for s in selecciones for p in s.ruta.pruebas
                                 for x in parrafos(p, s.ruta.huecos, r)))
    if pruebas:
        B("titulo", "P R U E B A S")
        for i, p in enumerate(pruebas):
            B("parrafo", f"{ORDINALES_F[i]}. {p}")
    # Derecho
    B("titulo", "D E R E C H O")
    B("parrafo", _derecho(selecciones, r, con_pago=not paga_aparte))
    # Petitorios
    B("parrafo", "Por lo anteriormente expuesto,")
    B("titulo", "P I D O")
    solo_alegatos = ids == {"alegatos_229"}
    petitorios = [f"Tener por presentado en tiempo y forma este escrito, desahogando el {oficio}."]
    if solo_alegatos:
        petitorios.append("Tener por formulados los alegatos contenidos en el presente escrito.")
    else:
        petitorios.append("Tener por formuladas las manifestaciones contenidas en el presente escrito y, en su caso, por "
                          "subsanados los requisitos señalados.")
    if "limitar_productos" in rutas:
        petitorios.append(T("Tener por limitados los productos de la solicitud a los que expresamente se conservan."))
    if "oposicion" in ids:
        petitorios.append("Tomar en cuenta lo manifestado y las pruebas ofrecidas al dictar la resolución que corresponda a "
                          "la oposición, en términos del artículo 230 de la Ley Federal de Protección a la Propiedad "
                          "Industrial.")
    if pruebas:
        petitorios.append("Tener por ofrecidas y, en su caso, exhibidas las pruebas relacionadas en el presente escrito.")
    # El comprobante por contestar tiene su propio petitorio: no se pide dos veces.
    if [d for d in documentos(selecciones, r) if paga_aparte or not d.startswith("Comprobante de pago")]:
        petitorios.append("Tener por exhibidos los documentos que se acompañan al presente escrito.")
    if not paga_aparte:
        petitorios.append("Tener por exhibido el comprobante de pago de la tarifa correspondiente al análisis del "
                          "presente escrito.")
    if "suspension_228" in rutas:
        petitorios.append(f"Suspender el trámite de la solicitud de registro de la marca {denominacion}, en términos del "
                          f"artículo 228, fracción I, de la Ley Federal de Protección a la Propiedad Industrial.")
    elif solo_alegatos:
        petitorios.append(f"Tomar en cuenta dichos alegatos y conceder el registro de la marca {denominacion}, en términos "
                          f"del artículo 229 de la Ley Federal de Protección a la Propiedad Industrial.")
    else:
        petitorios.append(f"Continuar con el trámite de registro de la marca {denominacion}, en términos del artículo "
                          f"225 de la Ley Federal de Protección a la Propiedad Industrial.")
    for i, p in enumerate(petitorios):
        B("parrafo", f"{ORDINALES[i]}.- {p}")
    B("centrado", "A T E N T A M E N T E")
    B("centrado", rellenar("[[lugar_firma]], a la fecha de su presentación.", r))
    B("firma", rellenar("[[nombre_representante]], en representación de [[nombre_promovente]]"
                        if hay_representante(r) else "[[nombre_promovente]]", r))
    marcar_pendientes(e, r)
    return e


def pasos_visibles(plazo: ResultadoPlazo) -> list:
    """Cadena del cómputo sin el plazo adicional (decisión de Daniel, 11-dic: sólo se muestran los 2 meses)."""
    return [p for p in plazo.cadena if "adicional" not in p.texto.lower()]


def agregar_instrucciones(e: Escrito, selecciones: list[Seleccion], plazo: Optional[ResultadoPlazo],
                          pide_pago: bool = False, respuestas: Optional[dict[str, str]] = None,
                          alertas: Optional[list[str]] = None) -> None:
    S = "instrucciones"
    e.bloques.append(Bloque("salto", "", S))
    e.bloques.append(Bloque("titulo", "CÓMO PRESENTAR ESTE ESCRITO", S))
    pasos = ["Lee todo el escrito. Si algo no es cierto, no lo firmes.",
             "Fírmalo. Si lo presentas en papel, firma a mano en todos los ejemplares. Si lo presentas en línea, "
             "usa una firma electrónica que acepte el IMPI.",
             "Si lo presentas en papel, lleva dos tantos (original y copia)."]
    docs = documentos(selecciones, respuestas or {})
    if pide_pago:
        docs = [d for d in docs if not d.startswith("Comprobante de pago")]
        docs.append("el comprobante de pago de la tarifa por contestar el oficio (consulta la vigente en el IMPI y págala antes de presentar)")
    if docs:
        pasos.append("Anexa: " + "; ".join(dict.fromkeys(docs)) + ".")
    if plazo:
        pasos.append(f"Preséntalo a más tardar el {fecha_texto(plazo.vence)}.")
    pasos.append("Consulta en el IMPI la tarifa vigente de cualquier pago que necesites.")
    pasos += [f"Ojo: {a}" for a in alertas or []]
    for i, p in enumerate(pasos, 1):
        e.bloques.append(Bloque("parrafo", f"{i}. {p}", S))


def agregar_paquete_abogado(e: Escrito, lectura: Lectura, selecciones: list[Seleccion],
                            plazo: Optional[ResultadoPlazo], rutas_posibles: dict[str, list[Ruta]],
                            impide: Optional[list[str]] = None, alertas: Optional[list[str]] = None) -> None:
    S = "abogado"
    A = lambda tipo, texto="": e.bloques.append(Bloque(tipo, texto, S))
    A("salto")
    A("titulo", "PAQUETE PARA TU ABOGADO")
    A("parrafo", f"Semáforo: {e.color.upper()}. Expediente {lectura.expediente or 'no identificado'}; "
                 f"marca {lectura.denominacion or 'no identificada'}; oficio {lectura.numero_oficio or 'sin número'}"
                 + (f" de fecha {fecha_texto(lectura.fecha_oficio)}" if lectura.fecha_oficio else "") + ".")
    A("subtitulo", "Requerimientos detectados")
    for s in selecciones:
        fund = "; ".join(c.referencia() for c in s.req.fundamento) or "sin fundamento localizado"
        A("parrafo", f"[{s.req.id}] {s.req.nombre_tecnico}. Fundamento: {fund}. Semáforo: {s.req.semaforo.color} "
                     f"({s.req.semaforo.regla})")
        posibles = ", ".join(x.nombre for x in rutas_posibles.get(s.req.id, []))
        A("parrafo", f"Rutas posibles: {posibles}. Ruta elegida: {s.ruta.nombre}.")
    if impide or alertas:
        A("subtitulo", "Puntos por resolver según las respuestas")
        for x in impide or []:
            A("parrafo", f"PENDIENTE: {x}")
        for x in alertas or []:
            A("parrafo", f"ALERTA: {x}")
    if plazo:
        A("subtitulo", "Cómputo del plazo")
        for p in pasos_visibles(plazo):
            A("parrafo", f"{fecha_corta(p.fecha)} — {p.texto} [{p.fundamento}]")
        for al in plazo.alertas:
            A("parrafo", f"ALERTA: {al}")
    if lectura.anterioridades:
        A("subtitulo", "Anterioridades citadas en el oficio")
        for an in lectura.anterioridades:
            A("parrafo", f"{an.tipo.capitalize()} {an.numero}: {an.denominacion}")


# ---------------------------------------------------------------- .docx

def a_docx(e: Escrito) -> bytes:
    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Arial"
    estilo.font.size = Pt(11)
    sec = doc.sections[0]
    if e.borrador:
        p = sec.header.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(MARCA_AGUA)
        run.bold = True
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
    pie = sec.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rp = pie.add_run(AVISO)
    rp.font.size = Pt(8)
    rp.italic = True

    if e.borrador:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(MARCA_AGUA)
        run.bold = True
        run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
        for m in e.motivos_borrador:
            doc.add_paragraph(f"• {m}").runs[0].font.color.rgb = RGBColor(0xC0, 0x00, 0x00)

    for b in e.bloques:
        if b.tipo == "salto":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        elif b.tipo == "titulo":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(b.texto).bold = True
        elif b.tipo in ("subtitulo", "negrita"):
            doc.add_paragraph().add_run(b.texto).bold = True
        elif b.tipo == "centrado":
            p = doc.add_paragraph(b.texto)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif b.tipo == "derecha":
            p = doc.add_paragraph(b.texto)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        elif b.tipo == "firma":
            for t in ("", "", "_______________________________", b.texto):
                p = doc.add_paragraph(t)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            p = doc.add_paragraph(b.texto)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def texto_plano(e: Escrito) -> str:
    """Todo lo que va en el .docx, incluidos aviso y marca de agua (para pruebas)."""
    extra = [AVISO] + ([MARCA_AGUA] + e.motivos_borrador if e.borrador else [])
    return "\n".join(extra + [b.texto for b in e.bloques])


def quedan_huecos(texto: str) -> list[str]:
    return sorted(set(RE_HUECO.findall(texto)))
