"""Arma el prompt para que la persona mejore sus respuestas en la IA de su preferencia, y lee lo que le devuelve.

La app no llama a ningún servicio: la persona copia el prompt, lo pega donde quiera y regresa con el texto. El prompt
no lleva nombres, domicilio, correo, expediente ni folios. Lo que vuelve pasa por el mismo verificador que todo lo demás.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from motor import escrito as E
from motor.catalogo import RE_HUECO, Hueco, condicion_de, cumple
from motor.lector import Lectura

DIR = Path(__file__).resolve().parent.parent / "prompts"
# Datos que identifican a la persona: se escriben en la app, nunca en el prompt.
PERSONALES = {"nombre_promovente", "numero_expediente", "domicilio_notificaciones", "correo_electronico", "lugar_firma",
              "nombre_representante", "otorgante_poder", "instrumento_facultades", "titular_anterioridad",
              "nombre_oponente", "referencia_pago", "expediente_accion", "numero_prioridad"}
# Tolera lo que suelen agregar las IA: negritas o comillas invertidas en la marca, espacios y todo en una línea.
RE_CAMPO = re.compile(r"[*`]*\[\[\s*([a-z0-9_]+)\s*\]\][*`]*(.*?)[*`]*\[\[\s*/\s*\1\s*\]\]", re.S)


def _guias() -> dict[str, str]:
    partes = re.split(r"(?m)^## (\w+)\s*$", (DIR / "guias_por_opcion.md").read_text(encoding="utf-8"))
    return {k: v.strip() for k, v in zip(partes[1::2], partes[2::2])}


def campos_llm(sel: E.Seleccion, respuestas: dict[str, str]) -> list[Hueco]:
    """Campos abiertos de la ruta que sirve trabajar con una IA: sin opciones ni datos personales."""
    return [h for h in E.huecos_activos(sel.ruta.huecos, respuestas)
            if h.tipo != "opcion" and h.id not in PERSONALES]


def _tapar(texto: str, respuestas: dict[str, str], lectura: Lectura) -> str:
    """Quita del texto libre los datos personales que la app conoce."""
    datos = {respuestas.get(k) for k in PERSONALES} | {lectura.expediente, lectura.titular, lectura.numero_oficio}
    for d in sorted({(d or "").strip() for d in datos}, key=len, reverse=True):
        if len(d) >= 5:
            texto = re.sub(re.escape(d), "[DATO PERSONAL]", texto, flags=re.I)
    return re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[CORREO]", texto)


def _plantilla(sel: E.Seleccion, respuestas: dict[str, str]) -> str:
    opciones = {h.id: h.opcion(respuestas.get(h.id)) for h in sel.ruta.huecos if h.tipo == "opcion"}

    def poner(m):
        if m.group(1) in PERSONALES:
            return "[DATO PERSONAL]"
        o = opciones.get(m.group(1))
        return o.texto if o else m.group(0)
    out = []
    for p in sel.ruta.plantilla.split("\n\n"):
        si, texto = condicion_de(p)
        if cumple(si, respuestas):
            out.append("> " + RE_HUECO.sub(poner, E.adaptar(RE_HUECO.sub(poner, texto), respuestas)))
    return "\n>\n".join(out)


def armar_prompt(sel: E.Seleccion, respuestas: dict[str, str], lectura: Lectura,
                 pendientes: Optional[list[str]] = None) -> str:
    """Prompt completo y listo para pegar, con el caso, la plantilla, los fundamentos y las respuestas actuales."""
    r, ruta = respuestas, sel.ruta
    tapar = lambda t: _tapar(t, r, lectura)
    citas = {(c.referencia(), c.texto): c for c in sel.req.fundamento + ruta.fundamento
             + [c for o in E.opciones_elegidas([sel], r) for c in o.fundamento]}
    confirmado = [f"- {E.a_servicios(h.pregunta, r)} {h.opcion(r.get(h.id)).etiqueta}."
                  for h in E.huecos_activos(ruta.huecos, r) if h.tipo == "opcion" and h.opcion(r.get(h.id))]
    campos = campos_llm(sel, r)
    fichas = []
    for h in campos:
        actual = tapar((r.get(h.id) or "").strip())
        fichas.append(f"### `{h.id}`\n- Pregunta que contesta: {E.a_servicios(h.pregunta, r)}\n"
                      + (f"- Ayuda: {E.a_servicios(h.ayuda, r)}\n" if h.ayuda else "")
                      + (f"- Respuesta actual de la persona (mejórala, no la descartes):\n\n{actual}" if actual
                         else "- Respuesta actual: está vacía. Elabórala con la información disponible o pregunta lo que falte."))
    valores = {
        "requerimiento": sel.req.nombre_tecnico,
        "que_piden": sel.req.que_te_piden,
        "ruta": f"{ruta.nombre}. {ruta.explicacion}",
        "marca": lectura.denominacion or "[la persona debe indicarla]",
        "tipo_oferta": r.get("tipo_oferta") or "productos o servicios",
        "firma": ("un representante; escribe sobre la persona solicitante en tercera persona" if E.hay_representante(r)
                  else "la propia persona solicitante; escribe en primera persona del singular"),
        "consecuencia": sel.req.consecuencia,
        "confirmaciones": "\n".join(confirmado) or "- Nada todavía.",
        "pendientes": "\n".join(f"- {p}" for p in pendientes or []) or "- Ninguno.",
        "plantilla": _plantilla(sel, r),
        "fundamentos": "\n".join(f"- **{c.referencia()}:** «{c.texto}»" for c in citas.values()),
        "campos": "\n\n".join(fichas),
        "guia": _guias().get(ruta.id, "- Sin guía específica: aplica las reglas generales."),
        "formato": "\n\n".join(f"[[{h.id}]]\n(texto del campo)\n[[/{h.id}]]" for h in campos),
    }
    base = (DIR / "asistente_contestacion.md").read_text(encoding="utf-8").split("\n---\n", 1)[1].strip()
    return re.sub(r"\{\{(\w+)\}\}", lambda m: valores[m.group(1)], base) + "\n"


def leer_respuesta(texto: str, permitidos: set[str]) -> tuple[dict[str, str], list[str]]:
    """Extrae los campos [[id]]…[[/id]]. Devuelve (respuestas, avisos) y descarta lo que no se pidió."""
    out, avisos = {}, []
    for k, v in RE_CAMPO.findall(texto.replace("\r\n", "\n").replace("\\_", "_")):
        v = v.strip()
        if k not in permitidos:
            avisos.append(f"Se ignoró «{k}»: no es un campo de esta respuesta.")
        elif not v or v == "(texto del campo)":
            avisos.append(f"«{k}» llegó vacío.")
        elif RE_HUECO.search(v):
            avisos.append(f"«{k}» traía marcas [[ ]] adentro: cópialo a mano.")
        else:
            out[k] = v
            if "POR CONFIRMAR" in v.upper():
                avisos.append(f"«{k}» tiene datos por confirmar: complétalos antes de firmar.")
    if not out and not avisos:
        avisos.append("No encontramos el texto para la app. Copia completo el bloque que empieza con [[ y termina con ]].")
    return out, avisos
