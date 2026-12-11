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


class Hueco(BaseModel):
    id: str
    pregunta: str                     # en lenguaje claro, de "tú"
    ayuda: Optional[str] = None
    tipo: Literal["texto", "texto_largo", "fecha"] = "texto"
    ejemplo: Optional[str] = None     # respuesta de ejemplo para la demo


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
        usados = set(RE_HUECO.findall(self.plantilla + " ".join(self.pruebas)))
        declarados = {h.id for h in self.huecos}
        if usados - declarados:
            raise ValueError(f"Ruta {self.id}: huecos sin pregunta {sorted(usados - declarados)}")
        return self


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
            out += r.fundamento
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


class EscritoBase(BaseModel):
    requisitos: list[Requisito]

    def huecos(self) -> list[Hueco]:
        return [r.hueco for r in self.requisitos if r.hueco]

    def citas(self) -> list[Cita]:
        return [c for r in self.requisitos for c in r.fundamento]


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
