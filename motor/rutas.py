"""Rutas de respuesta: el código las elige por id de requerimiento, sólo del catálogo validado."""
from __future__ import annotations

from motor.catalogo import Catalogo, Requerimiento, Ruta, cargar_catalogo


def rutas_para(req_id: str, catalogo: Catalogo | None = None) -> list[Ruta]:
    return list((catalogo or cargar_catalogo()).por_id(req_id).rutas)


def ruta_por_id(req: Requerimiento, ruta_id: str) -> Ruta:
    for r in req.rutas:
        if r.id == ruta_id:
            return r
    raise KeyError(f"{req.id}: ruta {ruta_id} no existe en el catálogo")


def color_ruta(req: Requerimiento, ruta: Ruta) -> str:
    """El color de la ruta sólo puede subir el del requerimiento, nunca bajarlo."""
    from motor.catalogo import color_mayor
    return color_mayor([req.semaforo.color] + ([ruta.semaforo] if ruta.semaforo else []))
