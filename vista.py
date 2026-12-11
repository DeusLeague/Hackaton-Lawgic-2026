"""Piezas visuales de la app: HTML propio para lo que Streamlit no trae (encabezado, semáforo, plazo y ficha del caso).

Sólo presentan datos ya calculados por el motor. Todo texto que viene del documento se escapa antes de pintarse.
"""
from datetime import date
from html import escape
from pathlib import Path

import streamlit as st

from motor.plazos import ResultadoPlazo, fecha_corta, fecha_larga

SEMAFORO = {"verde": "Puedes hacerlo tú", "amarillo": "Conviene asesoría", "rojo": "Busca abogado ya"}


def estilos() -> None:
    st.html(Path(__file__).resolve().parent / "estilo.css")


def encabezado(titulo: str, realce: str, bajada: str, privacidad: str, aviso: str) -> None:
    with st.container(key="encabezado"):
        st.html(f'<div class="marca"><span class="escudo"></span><h1>{escape(titulo)} <mark>{escape(realce)}</mark></h1>'
                f'<p class="bajada">{escape(bajada)}</p>'
                f'<p class="privacidad"><span>{escape(privacidad)} <strong>{escape(aviso)}</strong></span></p></div>')


def luces(color: str) -> str:
    focos = "".join(f'<i class="{c}{" on" if c == color else ""}"></i>' for c in ("rojo", "amarillo", "verde"))
    return f'<span class="luces" aria-hidden="true">{focos}</span>'


def semaforo(color: str, regla: str) -> None:
    st.html(f'<div class="semaforo {color}">{luces(color)}<div><strong>{SEMAFORO[color]}</strong>'
            f'<p>{escape(regla)}</p></div></div>')


def _restan(p: ResultadoPlazo, hoy: date) -> str:
    d = p.dias_restantes(hoy)
    if d < 0:
        return "el plazo ya venció"
    return "vence hoy" if d == 0 else "te queda 1 día" if d == 1 else f"te quedan {d} días"


def plazo(p: ResultadoPlazo, surte: date, hoy: date) -> None:
    """La fecha límite y en qué punto del plazo estás hoy."""
    total = max((p.vence - surte).days, 1)
    avance = min(max((hoy - surte).days / total, 0), 1) * 100
    vencido = p.dias_restantes(hoy) < 0
    lado = "der" if avance > 80 else "izq" if avance < 20 else ""
    st.html(
        f'<div class="plazo{" vencido" if vencido else ""}">'
        f'<p class="limite">Tienes hasta el <strong>{fecha_larga(p.vence)}</strong> <span>({_restan(p, hoy)})</span></p>'
        f'<div class="linea" aria-hidden="true"><div class="hoy {lado}" style="left:{avance:.1f}%">Hoy</div>'
        f'<div class="riel"><div class="avance" style="width:{avance:.1f}%"></div></div></div>'
        f'<div class="extremos"><span>Surtió efectos<br><b>{fecha_larga(surte)}</b></span>'
        f'<span>Vence<br><b>{fecha_larga(p.vence)}</b></span></div></div>')


def ficha(lugar, lec, hoy: date, p: ResultadoPlazo | None = None, color: str | None = None,
          faltan: int | None = None, listo: bool = False) -> None:
    """Ficha del caso: queda a la vista mientras la persona avanza."""
    filas = [("Expediente", escape(lec.expediente or "No lo encontramos")),
             ("Oficio", escape(lec.numero_oficio or "No lo encontramos")
              + (f"<small>del {fecha_corta(lec.fecha_oficio)}</small>" if lec.fecha_oficio else ""))]
    if lec.anterioridades:
        filas.append(("Marcas citadas", "".join(
            f"«{escape(a.denominacion)}»<small>{escape(a.tipo)} {escape(a.numero)}</small>" for a in lec.anterioridades)))
    html = f'<h2>{escape(lec.denominacion) if lec.denominacion else "Tu oficio"}</h2><dl>'
    html += "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in filas) + "</dl>"
    if p:
        venc = " vencido" if p.dias_restantes(hoy) < 0 else ""
        html += f'<p class="vence{venc}">Vence el<strong>{fecha_larga(p.vence)}</strong><span>{_restan(p, hoy)}</span></p>'
    if color:
        html += f'<p class="luz">{luces(color)}<strong>{SEMAFORO[color]}</strong></p>'
    if faltan is not None:
        estado = ("Escrito listo para firmar" if listo else
                  (f"Te falta{'n' if faltan > 1 else ''} {faltan} dato{'s' if faltan > 1 else ''} para tu escrito"
                   if faltan else "Datos completos; sale como borrador"))
        html += f'<p class="estado">{estado}</p>'
    lugar.html(f'<aside class="ficha" aria-label="Resumen de tu caso">{html}</aside>')
