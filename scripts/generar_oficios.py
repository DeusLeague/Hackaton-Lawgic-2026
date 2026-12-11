"""Genera los 5 oficios FICTICIOS de ejemplo en ejemplos/*.pdf.

Todo es inventado: denominaciones, titulares, números de expediente (serie 99xxxxx, que no corresponde a
expedientes reales) y de oficio. Sin logos, firmas, sellos ni QR. Cada página lleva la leyenda de documento ficticio.
La redacción imita el estilo de un oficio pero NO copia las frases del catálogo, para probar que el lector
reconoce variantes. Uso: python scripts/generar_oficios.py
"""
from pathlib import Path

from fpdf import FPDF

RAIZ = Path(__file__).resolve().parent.parent
LEYENDA = "DOCUMENTO FICTICIO — NO EMITIDO POR EL IMPI"
FUENTE = "C:/Windows/Fonts/arial.ttf"
FUENTE_B = "C:/Windows/Fonts/arialbd.ttf"


class Oficio(FPDF):
    def header(self):
        self.set_font("A", "B", 10)
        self.set_text_color(190, 0, 0)
        self.cell(0, 6, LEYENDA, align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font("A", "B", 9)
        self.set_text_color(190, 0, 0)
        self.cell(0, 5, f"{LEYENDA} · Ejemplo para la app «Del oficio a la contestación» · pág. {self.page_no()}",
                  align="C", new_x="LMARGIN", new_y="NEXT")


def generar(nombre: str, encabezado: list[str], cuerpo: list[str]) -> Path:
    pdf = Oficio(format="Letter")
    pdf.add_font("A", "", FUENTE)
    pdf.add_font("A", "B", FUENTE_B)
    pdf.set_auto_page_break(True, margin=20)
    pdf.add_page()
    pdf.set_font("A", "B", 11)
    pdf.multi_cell(0, 6, "Área de examen de marcas (ejemplo ficticio)", align="L", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("A", "", 10)
    for linea in encabezado:
        pdf.multi_cell(0, 5.5, linea, align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("A", "", 11)
    for p in cuerpo:
        pdf.multi_cell(0, 6, p, align="J", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)
    pdf.ln(6)
    pdf.set_font("A", "B", 10)
    pdf.multi_cell(0, 6, "[Sin firma, sello ni código: documento ficticio de demostración]", align="C", new_x="LMARGIN", new_y="NEXT")
    destino = RAIZ / "ejemplos" / nombre
    pdf.output(str(destino))
    return destino


PLAZO = ("Con fundamento en los artículos 225 y 226 de la Ley Federal de Protección a la Propiedad Industrial, se le "
         "concede un plazo de dos meses, contado a partir del día hábil siguiente a aquel en que surta efectos la "
         "notificación del presente, para que manifieste lo que a su derecho convenga, apercibido de que, de no "
         "hacerlo, la solicitud se tendrá por abandonada. Podrá dar respuesta dentro del plazo adicional que prevé "
         "el citado artículo 226, cubriendo la tarifa vigente.")

OFICIOS = {
    "oficio_1_forma.pdf": (
        ["Expediente: 9902281", "Signo solicitado: «LA ESPIGA DE ROSA»", "Clase: 30",
         "Titular: Rosa María Treviño Alcántara (persona ficticia)", "Oficio núm.: FIC-MA-2026-098731",
         "Fecha de presentación de la solicitud: 12 de mayo de 2026",
         "Notificado por medio del tablero electrónico el 9 de septiembre de 2026"],
        ["Ciudad de México, a 2 de septiembre de 2026.",
         "Asunto: Se comunica resultado del examen de forma.",
         "Del examen de forma practicado a la solicitud citada al rubro, esta autoridad advierte que la indicación "
         "«productos de panadería y demás artículos relacionados» resulta imprecisa, pues no permite identificar con "
         "claridad cuáles son los productos que se pretende distinguir conforme a la Clasificación Internacional de "
         "Productos y Servicios.",
         "En tal virtud, deberá precisar los productos de su interés, empleando para ello las denominaciones que "
         "figuran en la Lista Alfabética de la clase correspondiente, o bien descripciones análogas a éstas.",
         PLAZO]),
    "oficio_2_anterioridad.pdf": (
        ["Expediente: 9904512", "Signo solicitado: «MIGA DORADA»", "Clase: 30",
         "Titular: Rosa María Treviño Alcántara (persona ficticia)", "Oficio núm.: FIC-MA-2026-104512",
         "Fecha de presentación de la solicitud: 3 de junio de 2026",
         "Notificado por medio del tablero electrónico el 21 de octubre de 2026"],
        ["Ciudad de México, a 14 de octubre de 2026.",
         "Asunto: Se comunica resultado del examen de fondo.",
         "Del estudio practicado a la solicitud citada al rubro, se advierte que el signo propuesto guarda semejanza "
         "en grado de confusión, en sus aspectos fonético, gráfico y conceptual, con las marcas que a continuación "
         "se indican, las cuales amparan productos iguales o similares a los solicitados:",
         "1. Registro 9901234, de la marca «MIGADORA», en clase 30, vigente.",
         "2. Solicitud 9903377, de la marca «MIGA D'ORO», en clase 30, presentada con fecha anterior a la de "
         "su solicitud.",
         "Por lo anterior, se actualiza el supuesto previsto en el artículo 173, fracción XVIII, de la Ley Federal "
         "de Protección a la Propiedad Industrial, lo cual impide continuar con el registro solicitado.",
         PLAZO]),
    "oficio_3_impedimento_absoluto.pdf": (
        ["Expediente: 9905530", "Signo solicitado: «CONCHAS SUAVECITAS»", "Clase: 30",
         "Titular: Rosa María Treviño Alcántara (persona ficticia)", "Oficio núm.: FIC-MA-2026-111208",
         "Fecha de presentación de la solicitud: 20 de julio de 2026",
         "Notificado por medio del tablero electrónico el 17 de noviembre de 2026"],
        ["Ciudad de México, a 4 de noviembre de 2026.",
         "Asunto: Se comunica resultado del examen de fondo.",
         "Del análisis efectuado al signo propuesto para amparar «pan dulce», esta autoridad estima que, apreciado "
         "en su conjunto, se limita a informar al público consumidor sobre la clase de producto de que se trata y "
         "sobre una de sus cualidades, sin aportar elemento alguno que permita distinguirlo de los de otros "
         "comerciantes del mismo ramo.",
         "En consecuencia, el signo resulta descriptivo de los productos que pretende distinguir, actualizándose el "
         "impedimento contenido en la fracción IV del artículo 173 de la Ley Federal de Protección a la Propiedad "
         "Industrial.",
         PLAZO]),
    "oficio_4_mixto.pdf": (
        ["Expediente: 9906004", "Signo solicitado: «ABUELA TOÑA»", "Clase: 30",
         "Titular: Antonia Ruelas Paz (persona ficticia)", "Oficio núm.: FIC-MA-2026-120455",
         "Fecha de presentación de la solicitud: 1 de agosto de 2026",
         "Notificado por medio del tablero electrónico el 9 de diciembre de 2026"],
        ["Ciudad de México, a 26 de noviembre de 2026.",
         "Asunto: Se comunican resultados del examen de forma y de fondo.",
         "I. Examen de forma. La persona solicitante manifestó una fecha de primer uso del signo; sin embargo, omitió "
         "señalar la ubicación del establecimiento o negociación relacionado con la marca, por lo que deberá indicarla.",
         "Asimismo, la expresión «tamales, atoles y similares» resulta imprecisa, toda vez que el término «similares» "
         "no permite identificar los productos de que se trata; deberá precisarlos conforme a la Lista Alfabética "
         "de la clase 30.",
         "II. Examen de fondo. Se advierte que el signo propuesto guarda semejanza en grado de confusión con el "
         "Registro 9908810, de la marca «TOÑITA», que ampara productos similares en la misma clase, por lo que se "
         "actualiza el supuesto del artículo 173, fracción XVIII, de la Ley Federal de Protección a la Propiedad "
         "Industrial.",
         PLAZO]),
    # Igual que el 1, pero con plazo vigente y solicitud posterior a la entrada en vigor del Reglamento de 2026: es el
    # caso que puede salir listo para firmar. El 1 se conserva para mostrar qué pasa cuando el plazo ya venció.
    "oficio_5_forma_vigente.pdf": (
        ["Expediente: 9907315", "Signo solicitado: «HORNO DE ROSA»", "Clase: 30",
         "Titular: Rosa María Treviño Alcántara (persona ficticia)", "Oficio núm.: FIC-MA-2026-118204",
         "Fecha de presentación de la solicitud: 3 de agosto de 2026",
         "Notificado por medio del tablero electrónico el 24 de noviembre de 2026"],
        ["Ciudad de México, a 12 de noviembre de 2026.",
         "Asunto: Se comunica resultado del examen de forma.",
         "Del examen de forma practicado a la solicitud citada al rubro, esta autoridad advierte que la indicación "
         "«productos de panadería y demás artículos relacionados» resulta imprecisa, pues no permite identificar con "
         "claridad cuáles son los productos que se pretende distinguir conforme a la Clasificación Internacional de "
         "Productos y Servicios.",
         "En tal virtud, deberá precisar los productos de su interés, empleando para ello las denominaciones que "
         "figuran en la Lista Alfabética de la clase correspondiente, o bien descripciones análogas a éstas.",
         PLAZO]),
}

if __name__ == "__main__":
    (RAIZ / "ejemplos").mkdir(exist_ok=True)
    import sys  # sin argumentos, todos; con nombres, sólo ésos
    for nombre, (enc, cuerpo) in ((n, c) for n, c in OFICIOS.items() if not sys.argv[1:] or n in sys.argv[1:]):
        print(generar(nombre, enc, cuerpo).name)
