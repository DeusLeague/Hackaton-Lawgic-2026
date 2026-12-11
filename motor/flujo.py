"""Orquesta el flujo completo sin interfaz: oficio → plazo → escrito → verificación → .docx.

La app (app.py) y las pruebas usan estas mismas funciones.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from motor import escrito as E
from motor.catalogo import Cita, Hueco, Requerimiento, cargar_catalogo, cargar_escrito_base, color_mayor
from motor.lector import Lectura
from motor.plazos import ResultadoPlazo, calcular_plazo, calcular_plazo_dias
from motor.revision import (Bloqueo, Datos, ajustar_por_vencimiento, bloqueos, docx_fiel,
                            quitar_afirmaciones_sin_respaldo)
from motor.verificador import Resultado, verificar


def plazo_para(reqs: list[Requerimiento], surte: date, fecha_solicitud: Optional[date]) -> Optional[ResultadoPlazo]:
    """El plazo más corto entre los requerimientos que piden respuesta."""
    candidatos = []
    for r in reqs:
        if not (r.pide_respuesta and r.plazo):
            continue
        if r.plazo.meses:
            candidatos.append(calcular_plazo(surte, r.plazo.meses, fecha_solicitud))
        elif r.plazo.dias_habiles:
            candidatos.append(calcular_plazo_dias(surte, r.plazo.dias_habiles, fecha_solicitud))
    return min(candidatos, key=lambda p: p.vence) if candidatos else None


def respuestas_automaticas(lectura: Lectura) -> dict[str, str]:
    """Lo que el lector ya sabe y prellena (la persona lo puede corregir)."""
    out = {}
    if lectura.expediente:
        out["numero_expediente"] = lectura.expediente
    if lectura.titular:
        out["nombre_promovente"] = lectura.titular
    if lectura.clase:
        out["tipo_oferta"] = "productos" if lectura.clase <= 34 else "servicios"
    if lectura.titular and E.RE_EMPRESA.search(lectura.titular):
        out["quien_firma"] = "rep_moral"
    if re.search(r"\bdise[ñn]o\b", lectura.denominacion or "", re.I):
        out["tiene_diseno"] = "si"
    if lectura.anterioridades:
        art = {"registro": "el", "solicitud": "la", "expediente": "el"}
        partes = [f"{art.get(a.tipo, 'el')} {a.tipo} {a.numero} de la marca «{a.denominacion}»"
                  for a in lectura.anterioridades]
        out["anterioridades_citadas"] = (", ".join(partes[:-1]) + " y " + partes[-1]) if len(partes) > 1 else partes[0]
        out["anterioridad_consentida"] = partes[0]
        out["anterioridad_atacada"] = partes[0]
    return out


def textos_guia(sel: list[E.Seleccion], plazo: Optional[ResultadoPlazo]) -> list[str]:
    out = []
    for s in sel:
        r = s.req
        out += [r.nombre_claro, r.nombre_tecnico, r.que_te_piden, r.consecuencia, r.semaforo.regla] + r.documentos
        for ru in r.rutas:
            out += [ru.nombre, ru.explicacion, ru.regla_semaforo or ""] + ru.documentos
            for h in ru.huecos:
                out += [h.pregunta, h.ayuda or ""]
                out += [x for o in h.opciones for x in [o.alerta or "", o.impide or ""] + o.documentos]
    if plazo:
        out += [p.fundamento for p in plazo.cadena] + plazo.alertas
    return out


def fechas_declaradas(sel: list[E.Seleccion], respuestas: dict[str, str]) -> set[date]:
    from motor.verificador import fechas_en
    out = set()
    for h in E.huecos_requeridos(sel, respuestas=respuestas):
        if (h.tipo == "fecha" or h.id == "dato_corregido") and respuestas.get(h.id):
            out |= set(fechas_en(respuestas[h.id]))
    return out


@dataclass
class Salida:
    escrito: E.Escrito
    verificacion: Resultado
    docx: bytes
    listo_para_firmar: bool
    faltantes: list[Hueco] = field(default_factory=list)
    impide: list[str] = field(default_factory=list)   # por qué no puede salir para firma, según las respuestas
    alertas: list[str] = field(default_factory=list)
    bloqueos: list[Bloqueo] = field(default_factory=list)  # todo lo que impide firmar, incluido lo de `impide`
    color: str = "verde"


def articulos_aplicables(sel: list[E.Seleccion]) -> set[tuple[str, str, Optional[str]]]:
    """Artículos que el escrito puede citar: los de lo que se contesta, los de todo escrito y los del examen (225)."""
    citas: list[Cita] = list(cargar_escrito_base().citas())
    for s in sel:
        citas += s.req.fundamento + s.req.consecuencia_fundamento + (s.req.plazo.fundamento if s.req.plazo else [])
        citas += s.ruta.citas()
    return {(c.fuente, c.articulo, c.fraccion) for c in citas} | {("LFPPI", "225", None)}


def generar(lectura: Lectura, sel: list[E.Seleccion], respuestas: dict[str, str],
            plazo: Optional[ResultadoPlazo], hoy: date, color: str,
            fecha_notificacion: Optional[date] = None, fecha_solicitud: Optional[date] = None,
            datos: Optional[Datos] = None) -> Salida:
    """Arma, revisa y exporta. Sin `datos` (lo que la persona confirma en la app) nunca sale listo para firmar."""
    if datos is None:
        datos = Datos(medio=medio_sugerido(lectura), fecha_medio=fecha_notificacion or lectura.fecha_notificacion,
                      fecha_solicitud=fecha_solicitud or lectura.fecha_solicitud)
    e = E.construir(lectura, sel, respuestas, plazo, hoy, color, fecha_notificacion, fecha_solicitud)
    ajustar_por_vencimiento(e, plazo, hoy)
    quitar_afirmaciones_sin_respaldo(e, sel, respuestas, datos)
    impide, alertas = E.avisos(sel, respuestas, fecha_solicitud or lectura.fecha_solicitud)
    impiden = bloqueos(lectura, sel, respuestas, plazo, hoy, datos, e) + [Bloqueo(x) for x in impide]
    color = e.color = color_mayor([color] + [b.color for b in impiden])
    E.agregar_instrucciones(e, sel, plazo, not any(x.req.id == 'falta_pago' for x in sel), respuestas, alertas)
    if color in ("amarillo", "rojo"):
        E.agregar_paquete_abogado(e, lectura, sel, plazo, {s.req.id: s.req.rutas for s in sel},
                                  [b.texto for b in impiden], alertas)
    ajustar_por_vencimiento(e, plazo, hoy)
    citas = [c for s in sel for c in s.req.citas()] + cargar_escrito_base().citas()
    declaradas = {d for d in (fecha_notificacion, fecha_solicitud) if d}
    permitidas = {hoy} | declaradas | lectura.fechas() | (plazo.fechas() if plazo else set()) | fechas_declaradas(sel, respuestas)
    ver = verificar(E.texto_plano(e), textos_guia(sel, plazo), citas, permitidas, e.texto("escrito"),
                    articulos_aplicables(sel))
    faltantes = E.huecos_faltantes(sel, respuestas)
    listo = (color == "verde" and ver.ok and not faltantes and not impiden and "[PENDIENTE" not in e.texto("escrito"))
    e.borrador = not listo
    if color in ("amarillo", "rojo"):
        e.motivos_borrador.append(f"Semáforo {color}: revisa este escrito con un abogado antes de presentarlo.")
    e.motivos_borrador += [b.texto for b in impiden] + ver.motivos()
    if faltantes:
        e.motivos_borrador.append("Faltan respuestas: " + " ".join(h.pregunta for h in faltantes))
    docx = E.a_docx(e)
    if listo and not docx_fiel(docx, e):  # última barrera: se revisa el archivo, no sólo el modelo
        listo, e.borrador = False, True
        e.motivos_borrador.append("El archivo generado no coincide con el escrito revisado.")
        docx = E.a_docx(e)
    return Salida(e, ver, docx, listo, faltantes, impide, alertas, impiden, color)


def medio_sugerido(lectura: Lectura) -> str:
    """Medio de notificación para prellenar la pregunta (la persona lo confirma)."""
    return {"electronica": "electronica_consultada", "gaceta": "gaceta", "personal": "personal",
            "correo": "correo"}.get(lectura.medio_notificacion or "", "electronica_consultada")
