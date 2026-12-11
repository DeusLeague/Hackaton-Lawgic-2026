"""Esquema (pydantic v2) y carga del catálogo validado de requerimientos del IMPI."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator

RAIZ = Path(__file__).resolve().parent.parent
DIR_CATALOGO = RAIZ / "catalogo"

Color = Literal["verde", "amarillo", "rojo"]
ORDEN_COLOR = {"verde": 0, "amarillo": 1, "rojo": 2}
RE_HUECO = re.compile(r"\[\[([a-z0-9_]+)\]\]")


class Cita(BaseModel):
    """Fundamento con cita textual copiada de fuentes/."""
    fuente: Literal["LFPPI", "Reg_LFPPI"]
    articulo: str                     # "173", "11"
    fraccion: Optional[str] = None    # "XVIII"
    parrafo: Optional[str] = None     # "penúltimo"
    texto: str                        # cita literal
    pagina: int                       # página del PDF (base 1)

    def referencia(self) -> str:
        ley = "de la Ley" if self.fuente == "LFPPI" else "del Reglamento"
        partes = [f"artículo {self.articulo}"]
        if self.fraccion:
            partes.append(f"fracción {self.fraccion}")
        if self.parrafo:
            partes.append(f"párrafo {self.parrafo}")
        return ", ".join(partes) + f" {ley} (pág. {self.pagina})"


class Opcion(BaseModel):
    """Respuesta cerrada. Decide qué texto, qué fundamento y qué anexos entran al escrito."""
    valor: str
    etiqueta: str
    texto: str = ""                   # lo que sustituye a [[hueco]] en la plantilla (puede traer otros [[huecos]])
    fundamento: list[Cita] = Field(default_factory=list)
    documentos: list[str] = Field(default_factory=list)
    alerta: Optional[str] = None      # aviso que no impide firmar
    impide: Optional[str] = None      # motivo por el que el escrito no puede salir listo para firmar


class Hueco(BaseModel):
    id: str
    pregunta: str                     # en lenguaje claro, de "tú"
    ayuda: Optional[str] = None
    tipo: Literal["texto", "texto_largo", "fecha", "opcion"] = "texto"
    ejemplo: Optional[str] = None     # respuesta de ejemplo para la demo (en "opcion": su valor)
    opciones: list[Opcion] = Field(default_factory=list)
    si: dict[str, list[str]] = Field(default_factory=dict)  # sólo se pregunta si otro hueco tiene uno de estos valores

    @model_validator(mode="after")
    def _opciones_validas(self):
        if (self.tipo == "opcion") != bool(self.opciones):
            raise ValueError(f"Hueco {self.id}: 'opciones' sólo va, y siempre va, en el tipo 'opcion'")
        if self.tipo == "opcion" and self.ejemplo not in {o.valor for o in self.opciones}:
            raise ValueError(f"Hueco {self.id}: el ejemplo debe ser una de sus opciones")
        return self

    def opcion(self, valor: Optional[str]) -> Optional[Opcion]:
        return next((o for o in self.opciones if o.valor == valor), None)


def cumple(si: dict[str, list[str]], respuestas: dict[str, str]) -> bool:
    return all(respuestas.get(k) in v for k, v in si.items())


# Párrafo condicionado: «{{si base_argumento=ambos|signos}}Texto…». Varias condiciones se separan con «;».
RE_SI = re.compile(r"^\{\{si ([^}]+)\}\}")


def condicion_de(parrafo: str) -> tuple[dict[str, list[str]], str]:
    m = RE_SI.match(parrafo)
    if not m:
        return {}, parrafo
    si = {}
    for c in m.group(1).split(";"):
        k, v = c.split("=")
        si[k.strip()] = [x.strip() for x in v.split("|")]
    return si, parrafo[m.end():]


# Datos de todo escrito (catalogo/escrito_base.json) que una ruta puede usar sin volver a preguntarlos.
HUECOS_BASE = {"nombre_promovente", "nombre_representante", "quien_firma"}


class Ruta(BaseModel):
    id: str
    nombre: str
    explicacion: str
    fundamento: list[Cita] = Field(default_factory=list)
    documentos: list[str] = Field(default_factory=list)
    plantilla: str                    # párrafo de manifestaciones con [[huecos]]
    huecos: list[Hueco] = Field(default_factory=list)
    semaforo: Optional[Color] = None  # si la ruta sube el color del requerimiento
    regla_semaforo: Optional[str] = None
    pruebas: list[str] = Field(default_factory=list)  # pruebas que se ofrecen (pueden llevar [[huecos]])

    @model_validator(mode="after")
    def _huecos_declarados(self):
        partes = self.plantilla.split("\n\n") + self.pruebas
        usados = set(RE_HUECO.findall(" ".join(partes + [o.texto for h in self.huecos for o in h.opciones])))
        condiciones = [condicion_de(p)[0] for p in partes] + [h.si for h in self.huecos]
        opciones = {h.id: {o.valor for o in h.opciones} for h in self.huecos}
        for si in condiciones:
            usados |= set(si)
            for k, v in si.items():
                if k in opciones and set(v) - opciones[k]:
                    raise ValueError(f"Ruta {self.id}: condición con valor inexistente {k}={v}")
        declarados = {h.id for h in self.huecos} | HUECOS_BASE
        if usados - declarados:
            raise ValueError(f"Ruta {self.id}: huecos sin pregunta {sorted(usados - declarados)}")
        return self

    def citas(self) -> list[Cita]:
        return list(self.fundamento) + [c for h in self.huecos for o in h.opciones for c in o.fundamento]


class Plazo(BaseModel):
    meses: Optional[int] = None
    dias_habiles: Optional[int] = None
    desde: str
    admite_adicional: bool
    fundamento: list[Cita] = Field(default_factory=list)
    fundamento_adicional: list[Cita] = Field(default_factory=list)


class Semaforo(BaseModel):
    color: Color
    regla: str


class Requerimiento(BaseModel):
    id: str
    nombre_claro: str
    nombre_tecnico: str
    momento: str
    que_te_piden: str
    pide_respuesta: bool = True
    fundamento: list[Cita] = Field(default_factory=list)
    sin_fundamento_localizado: list[str] = Field(default_factory=list)
    plazo: Optional[Plazo] = None
    consecuencia: str
    consecuencia_fundamento: list[Cita] = Field(default_factory=list)
    documentos: list[str] = Field(default_factory=list)
    frases: list[str]                 # cómo suele aparecer en un oficio (con variantes)
    semaforo: Semaforo
    rutas: list[Ruta] = Field(default_factory=list)
    en_ejemplos: bool = False
    dudoso: Optional[str] = None
    validado: bool = False

    def citas(self) -> list[Cita]:
        out = list(self.fundamento) + list(self.consecuencia_fundamento)
        if self.plazo:
            out += self.plazo.fundamento + self.plazo.fundamento_adicional
        for r in self.rutas:
            out += r.citas()
        return out


class FueraDeAlcance(BaseModel):
    tema: str
    nota: str
    fundamento: list[Cita] = Field(default_factory=list)


class Catalogo(BaseModel):
    version: str
    estado_validacion: str
    requerimientos: list[Requerimiento]
    fundamentos_generales: dict[str, list[Cita]] = Field(default_factory=dict)  # plazos, notificaciones, transitorio
    fuera_de_alcance: list[FueraDeAlcance] = Field(default_factory=list)
    dudas: list[str] = Field(default_factory=list)

    def por_id(self, rid: str) -> Requerimiento:
        for r in self.requerimientos:
            if r.id == rid:
                return r
        raise KeyError(rid)

    def citas(self) -> list[Cita]:
        out = []
        for r in self.requerimientos:
            out += r.citas()
        for f in self.fuera_de_alcance:
            out += f.fundamento
        for lista in self.fundamentos_generales.values():
            out += lista
        return out


class Requisito(BaseModel):
    id: str
    descripcion: str
    fundamento: list[Cita]
    hueco: Optional[Hueco] = None
    otros_huecos: list[Hueco] = Field(default_factory=list)


class EscritoBase(BaseModel):
    requisitos: list[Requisito]

    def huecos(self) -> list[Hueco]:
        return [h for r in self.requisitos for h in ([r.hueco] if r.hueco else []) + r.otros_huecos]

    def citas(self) -> list[Cita]:
        return ([c for r in self.requisitos for c in r.fundamento]
                + [c for h in self.huecos() for o in h.opciones for c in o.fundamento])


@lru_cache(maxsize=1)
def cargar_catalogo() -> Catalogo:
    return Catalogo.model_validate_json((DIR_CATALOGO / "requerimientos.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def cargar_escrito_base() -> EscritoBase:
    return EscritoBase.model_validate_json((DIR_CATALOGO / "escrito_base.json").read_text(encoding="utf-8"))


def color_mayor(colores: list[str]) -> str:
    return max(colores, key=lambda c: ORDEN_COLOR[c]) if colores else "verde"


def articulos_citables() -> set[tuple[str, str, Optional[str]]]:
    """(fuente, artículo, fracción) presentes en el catálogo y en el escrito base."""
    citas = cargar_catalogo().citas() + cargar_escrito_base().citas()
    return {(c.fuente, c.articulo, c.fraccion) for c in citas}


def exportar_json(cat: Catalogo, ruta: Path) -> None:
    ruta.write_text(json.dumps(cat.model_dump(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
