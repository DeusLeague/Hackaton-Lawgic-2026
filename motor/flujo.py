"""Orquesta el flujo completo sin interfaz: oficio → plazo → escrito → verificación → .docx.

La app (app.py) y las pruebas usan estas mismas funciones.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from motor import escrito as E
from motor.catalogo import Catalogo, Hueco, Requerimiento, cargar_catalogo, cargar_escrito_base
from motor.lector import Lectura
from motor.plazos import ResultadoPlazo, calcular_plazo, calcular_plazo_dias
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
    if plazo:
        out += [p.fundamento for p in plazo.cadena] + plazo.alertas
    return out


def fechas_declaradas(sel: list[E.Seleccion], respuestas: dict[str, str]) -> set[date]:
    from motor.verificador import fechas_en
    out = set()
    for h in E.huecos_requeridos(sel):
        if h.tipo == "fecha" and respuestas.get(h.id):
            out |= set(fechas_en(respuestas[h.id]))
    return out


@dataclass
class Salida:
    escrito: E.Escrito
    verificacion: Resultado
    docx: bytes
    listo_para_firmar: bool
    faltantes: list[Hueco] = field(default_factory=list)


def generar(lectura: Lectura, sel: list[E.Seleccion], respuestas: dict[str, str],
            plazo: Optional[ResultadoPlazo], hoy: date, color: str,
            fecha_notificacion: Optional[date] = None, fecha_solicitud: Optional[date] = None) -> Salida:
    e = E.construir(lectura, sel, respuestas, plazo, hoy, color, fecha_notificacion, fecha_solicitud)
    E.agregar_instrucciones(e, sel, plazo, not any(x.req.id == 'falta_pago' for x in sel))
    if color in ("amarillo", "rojo"):
        E.agregar_paquete_abogado(e, lectura, sel, plazo, {s.req.id: s.req.rutas for s in sel})
    citas = [c for s in sel for c in s.req.citas()] + cargar_escrito_base().citas()
    declaradas = {d for d in (fecha_notificacion, fecha_solicitud) if d}
    permitidas = {hoy} | declaradas | lectura.fechas() | (plazo.fechas() if plazo else set()) | fechas_declaradas(sel, respuestas)
    ver = verificar(E.texto_plano(e), textos_guia(sel, plazo), citas, permitidas)
    faltantes = E.huecos_faltantes(sel, respuestas)
    e.borrador = color in ("amarillo", "rojo") or not ver.ok or bool(faltantes)
    if color in ("amarillo", "rojo"):
        e.motivos_borrador.append(f"Semáforo {color}: revisa este escrito con un abogado antes de presentarlo.")
    e.motivos_borrador += ver.motivos()
    listo = color == "verde" and ver.ok and not faltantes
    return Salida(e, ver, E.a_docx(e), listo, faltantes)


def medio_sugerido(lectura: Lectura) -> str:
    """Medio de notificación para prellenar la pregunta (la persona lo confirma)."""
    return {"electronica": "electronica_consultada", "gaceta": "gaceta", "personal": "personal",
            "correo": "correo"}.get(lectura.medio_notificacion or "", "electronica_consultada")
