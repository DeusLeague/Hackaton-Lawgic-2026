"""Motor de plazos. Código puro: sin IA y sin fechas fijas (los inhábiles viven en catalogo/inhabiles.json).

Definiciones (ver docs/estado.md y el catálogo para la cita textual):
- Surtimiento de efectos: arts. 25, 26 y 27 del Reglamento.
- Día de inicio: día hábil siguiente al surtimiento (art. 28 del Reglamento).
- Cómputo por meses de fecha a fecha, contando inhábiles (art. 21 de la Ley).
- Ajuste (art. 7 del Reglamento): si el día no existe en el mes de llegada, vence el primer
  hábil del mes siguiente; si vence en inhábil, se recorre al siguiente hábil.
- Plazo adicional (art. 8 del Reglamento): dos meses desde el hábil siguiente al vencimiento inicial.

Se calculan dos lecturas (A y B) y la fecha operativa es la más temprana.
"""
from __future__ import annotations

import calendar
import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

RUTA_INHABILES = Path(__file__).resolve().parent.parent / "catalogo" / "inhabiles.json"
FECHA_TRANSITORIO = date(2026, 4, 4)  # solicitudes presentadas antes de esta fecha
PUBLICACION_REGLAMENTO = date(2026, 4, 28)  # DOF; en vigor "a los sesenta días hábiles siguientes" (transitorio primero)

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def fecha_larga(d: date) -> str:
    """'jueves 7 de enero de 2027'."""
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]} de {d.year}"


def fecha_corta(d: date) -> str:
    """'07-ene-2027'."""
    return f"{d.day:02d}-{MESES[d.month - 1][:3]}-{d.year}"


@lru_cache(maxsize=1)
def _cargar_inhabiles() -> tuple[frozenset[date], tuple[int, ...]]:
    datos = json.loads(RUTA_INHABILES.read_text(encoding="utf-8"))
    dias: set[date] = {date.fromisoformat(d["fecha"]) for d in datos["dias"]}
    for p in datos["periodos"]:
        d, hasta = date.fromisoformat(p["desde"]), date.fromisoformat(p["hasta"])
        while d <= hasta:
            dias.add(d)
            d += timedelta(days=1)
    return frozenset(dias), tuple(datos["anios_con_acuerdo"])


def es_habil(d: date) -> bool:
    inhabiles, _ = _cargar_inhabiles()
    return d.weekday() < 5 and d not in inhabiles


def habil_siguiente(d: date) -> date:
    """Primer día hábil estrictamente posterior a d."""
    d += timedelta(days=1)
    while not es_habil(d):
        d += timedelta(days=1)
    return d


def recorrer_a_habil(d: date) -> date:
    """d si es hábil; si no, el siguiente hábil."""
    return d if es_habil(d) else habil_siguiente(d)


def sumar_meses(desde: date, meses: int) -> tuple[date, str]:
    """Meses de fecha a fecha con el ajuste del art. 7 del Reglamento.

    Devuelve la fecha de vencimiento y una nota que explica el ajuste aplicado.
    """
    total = desde.month - 1 + meses
    anio, mes = desde.year + total // 12, total % 12 + 1
    ultimo = calendar.monthrange(anio, mes)[1]
    if desde.day > ultimo:
        primero_sig = date(anio + (mes == 12), mes % 12 + 1, 1)
        venc = recorrer_a_habil(primero_sig)
        return venc, (f"el {desde.day} de {MESES[mes - 1]} de {anio} no existe; "
                      f"vence el primer día hábil del mes siguiente")
    llegada = date(anio, mes, desde.day)
    venc = recorrer_a_habil(llegada)
    if venc != llegada:
        return venc, f"el {fecha_corta(llegada)} es inhábil; se recorre al siguiente día hábil"
    return venc, ""


@lru_cache(maxsize=1)
def inicio_reglamento() -> date:
    """Entrada en vigor del Reglamento de 2026: sexagésimo día hábil posterior a su publicación (transitorio primero).

    Se cuenta con los inhábiles del IMPI, que da la fecha más tardía de las lecturas posibles (la prudente aquí).
    Pendiente de validar por Daniel.
    """
    d = PUBLICACION_REGLAMENTO
    for _ in range(60):
        d = habil_siguiente(d)
    return d


MEDIOS = {
    "electronica_consultada": "Por el portal del IMPI, y lo abriste",
    "electronica_no_consultada": "Por el portal del IMPI, pero no lo has abierto",
    "gaceta": "Por la Gaceta del IMPI",
    "personal": "Te lo entregaron en persona",
    "correo": "Por correo certificado o mensajería",
}


def calcular_surtimiento(medio: str, fecha: date, fecha_indicada_gaceta: date | None = None) -> tuple[date, str, str]:
    """Fecha en que surte efectos la notificación. Devuelve (fecha, explicación, fundamento).

    - electronica_consultada: `fecha` = día en que la persona abrió el oficio en el portal (art. 26).
    - electronica_no_consultada: `fecha` = día en que el oficio apareció en el tablero; se tiene por
      hecha el día hábil siguiente al corte del 15 o del último día del mes (art. 26).
    - gaceta: `fecha` = día de circulación; surte en la fecha que indique la Gaceta o al hábil siguiente (art. 25).
    - personal / correo: `fecha` = día en que se practicó (art. 27).
    """
    if medio == "electronica_consultada":
        return fecha, "Surte efectos el mismo día en que abriste el oficio en el portal.", "art. 26 del Reglamento"
    if medio == "electronica_no_consultada":
        ultimo = calendar.monthrange(fecha.year, fecha.month)[1]
        corte = date(fecha.year, fecha.month, 15 if fecha.day <= 15 else ultimo)
        corte = recorrer_a_habil(corte)
        surte = habil_siguiente(corte)
        return (surte, f"Como no lo abriste, se tiene por notificado el día hábil siguiente al corte del "
                       f"{fecha_corta(corte)}.", "art. 26 del Reglamento")
    if medio == "gaceta":
        if fecha_indicada_gaceta:
            return fecha_indicada_gaceta, "Surte efectos en la fecha que indica la Gaceta.", "art. 25 del Reglamento"
        return (habil_siguiente(fecha), "Surte efectos el día hábil siguiente a que circuló la Gaceta.",
                "art. 25 del Reglamento")
    if medio in ("personal", "correo"):
        return fecha, "Surte efectos el mismo día en que te lo entregaron.", "art. 27 del Reglamento"
    raise ValueError(f"Medio de notificación desconocido: {medio}")


@dataclass
class Paso:
    texto: str
    fecha: date
    fundamento: str


@dataclass
class ResultadoPlazo:
    surte: date
    inicio: date
    meses: int
    inicial_a: date
    inicial_b: date
    adicional_a: date
    adicional_b: date
    cadena: list[Paso] = field(default_factory=list)
    alertas: list[str] = field(default_factory=list)

    @property
    def vence(self) -> date:
        return min(self.inicial_a, self.inicial_b)

    @property
    def vence_adicional(self) -> date:
        return min(self.adicional_a, self.adicional_b)

    def dias_restantes(self, hoy: date) -> int:
        return (self.vence - hoy).days

    def fechas(self) -> set[date]:
        """Todas las fechas que produce el motor (para el verificador)."""
        from motor.verificador import fechas_en  # fechas que el propio motor escribe en sus notas
        notas = {d for p in self.cadena for d in fechas_en(p.texto)}
        return {self.surte, self.inicio, self.inicial_a, self.inicial_b, self.adicional_a,
                self.adicional_b} | {p.fecha for p in self.cadena} | notas


def calcular_plazo(surte: date, meses: int, fecha_solicitud: date | None = None) -> ResultadoPlazo:
    inicio = habil_siguiente(surte)
    ini_a, nota_ia = sumar_meses(inicio, meses)
    ini_b, nota_ib = sumar_meses(surte, meses)
    sig_a = habil_siguiente(ini_a)
    adic_a, nota_aa = sumar_meses(sig_a, 2)
    adic_b, nota_ab = sumar_meses(ini_b, 2)

    def con_nota(t: str, n: str) -> str:
        return f"{t} ({n})" if n else t

    cadena = [
        Paso("La notificación surte efectos", surte, "arts. 25, 26 y 27 del Reglamento"),
        Paso("El plazo empieza a correr el día hábil siguiente", inicio, "art. 28 del Reglamento"),
        Paso(con_nota(f"Lectura A: inicio + {meses} meses de fecha a fecha", nota_ia), ini_a,
             "art. 21 de la Ley y art. 7 del Reglamento"),
        Paso(con_nota(f"Lectura B: surtimiento + {meses} meses de fecha a fecha", nota_ib), ini_b,
             "art. 21 de la Ley y art. 7 del Reglamento"),
        Paso("Plazo adicional A: corre desde el hábil siguiente al vencimiento inicial A", sig_a,
             "art. 8 del Reglamento"),
        Paso(con_nota("Plazo adicional A: + 2 meses", nota_aa), adic_a, "arts. 7 y 8 del Reglamento"),
        Paso(con_nota("Plazo adicional B: vencimiento inicial B + 2 meses", nota_ab), adic_b,
             "arts. 7 y 8 del Reglamento"),
        Paso("Fecha que te damos (la más temprana de A y B)", min(ini_a, ini_b), "Criterio prudente"),
        Paso("Fecha con plazo adicional (la más temprana de A y B)", min(adic_a, adic_b),
             "Criterio prudente"),
    ]

    alertas = _alertas((surte, inicio, ini_a, ini_b, adic_a, adic_b), fecha_solicitud)
    return ResultadoPlazo(surte, inicio, meses, ini_a, ini_b, adic_a, adic_b, cadena, alertas)


def _alertas(fechas, fecha_solicitud: date | None) -> list[str]:
    _, anios = _cargar_inhabiles()
    alertas = []
    fuera = sorted({d.year for d in fechas} - set(anios))
    if fuera:
        alertas.append(
            "El cómputo toca " + ", ".join(map(str, fuera)) +
            ": no hay acuerdo de días inhábiles del IMPI cargado para ese año. Revisa la fecha con un abogado.")
    if fecha_solicitud is not None and fecha_solicitud < FECHA_TRANSITORIO:
        alertas.append(
            "Tu solicitud se presentó antes del 4 de abril de 2026. Puede aplicarle el régimen anterior "
            "(transitorio segundo del decreto DOF 03-04-2026). Revisa el plazo con un abogado.")
    if fecha_solicitud is not None and fecha_solicitud < inicio_reglamento():
        d = inicio_reglamento()
        alertas.append(
            f"Tu solicitud se presentó antes del {d.day} de {MESES[d.month - 1]} de {d.year}, cuando entró en vigor el "
            "Reglamento de 2026. Sus transitorios dicen que los asuntos en trámite siguen con las reglas de cuando se "
            "presentaron, y esta app usa las nuevas. Pide a un abogado que confirme el plazo y los artículos.")
    return alertas


def calcular_plazo_dias(surte: date, dias: int, fecha_solicitud: date | None = None) -> ResultadoPlazo:
    """Plazos en días: sólo cuentan los hábiles (art. 21 de la Ley). No admiten plazo adicional."""
    inicio = habil_siguiente(surte)
    vence, contados = inicio, 1
    while contados < dias:
        vence = habil_siguiente(vence)
        contados += 1
    cadena = [
        Paso("La notificación surte efectos", surte, "arts. 25, 26 y 27 del Reglamento"),
        Paso("El plazo empieza a correr el día hábil siguiente (día 1)", inicio, "art. 28 del Reglamento"),
        Paso(f"Día hábil número {dias}: vence el plazo", vence, "art. 21 de la Ley"),
    ]
    alertas = _alertas((surte, inicio, vence), fecha_solicitud)
    return ResultadoPlazo(surte, inicio, 0, vence, vence, vence, vence, cadena, alertas)
