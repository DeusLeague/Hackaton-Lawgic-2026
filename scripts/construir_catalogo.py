"""Fuente de edición del catálogo de requerimientos. Genera catalogo/requerimientos.json y .md.

Cada cita se copia LITERAL de fuentes/*.txt. La página NO se escribe a mano: la calcula el código
buscando la cita en la fuente. Si una cita no aparece literal, este script falla.
Uso: python scripts/construir_catalogo.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from motor.catalogo import (Catalogo, Cita, FueraDeAlcance, Hueco, Opcion, Plazo, Requerimiento, Ruta,  # noqa: E402
                            Semaforo, exportar_json)
from motor.fuentes import cargar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
LEY_TXT = "de la Ley Federal de Protección a la Propiedad Industrial"
REG_TXT = "del Reglamento de la Ley Federal de Protección a la Propiedad Industrial"


def C(fuente, articulo, texto, fraccion=None, parrafo=None, pagina=None):
    paginas = cargar(fuente).buscar(texto)
    if not paginas:
        raise SystemExit(f"CITA NO ENCONTRADA ({fuente} art. {articulo}): {texto[:90]}")
    return Cita(fuente=fuente, articulo=articulo, fraccion=fraccion, parrafo=parrafo, texto=texto,
                pagina=pagina if pagina in paginas else paginas[0])


L = lambda *a, **k: C("LFPPI", *a, **k)
R = lambda *a, **k: C("Reg_LFPPI", *a, **k)

# ------------------------------------------------------------------ citas reutilizables
L225_COMUNICA = L("225", "Si la solicitud o la documentación exhibida no cumple con los requisitos legales o "
                  "reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de "
                  "presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona "
                  "solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime "
                  "convenientes.", parrafo="tercero")
L225_PLAZO = L("225", "El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo "
               "que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.", parrafo="cuarto")
L225_ABANDONO = L("225", "Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada "
                  "su solicitud.", parrafo="quinto")
L226_ADICIONAL = L("226", "La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a "
                   "los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie "
                   "solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.",
                   parrafo="primero")
L226_DESDE = L("226", "El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo "
               "de dos meses previsto en el artículo 225 anterior.", parrafo="segundo")
L226_ABANDONO = L("226", "La solicitud se tendrá por abandonada si la persona solicitante no da cumplimiento a los "
                  "requerimientos formulados dentro del plazo inicial o en el adicional a que se refiere este "
                  "artículo, o no presenta el comprobante de pago de las tarifas correspondientes.", parrafo="tercero")
L227 = L("227", "Si la persona solicitante, a efecto de subsanar los requisitos, impedimentos o anterioridades, o de "
         "forma voluntaria modifica la marca; aumenta el número de productos o servicios para los que se solicita el "
         "registro; o sustituye o cambia el producto o servicio señalado en la solicitud inicial, ésta se sujetará a "
         "un nuevo trámite.", parrafo="primero")
L230_NIEGA = L("230", "En caso de que el Instituto niegue el registro de la marca, lo comunicará por escrito a la "
               "persona solicitante, expresando los motivos y fundamentos legales de su resolución.", parrafo="segundo")
R8 = R("8", "El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, "
       "empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.")
R115 = R("115", "consistirá en un examen de forma de la solicitud, en donde el Instituto analizará si ésta y la "
         "documentación exhibida cumplen con los requisitos legales y reglamentarios.")
R116 = R("116", "Si la marca no es registrable, existe algún impedimento legal o bien, en caso de presentarse "
         "oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante, para que "
         "manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.")
R11_FINAL = R("11", "Cuando una solicitud o promoción no cumpla con cualquiera de las fracciones II, III, IV, V, VI, "
              "VIII, IX, X y XI de este artículo, el Instituto requerirá a la persona solicitante para que subsane la "
              "omisión en que incurrió o haga las aclaraciones que correspondan, dentro de un plazo de dos meses, "
              "contados a partir del día hábil siguiente al que surta efectos la notificación.", parrafo="penúltimo")
L173_XVIII = L("173", "Los signos idénticos o semejantes en grado de confusión, a una marca o aviso comercial en "
               "trámite de registro presentada con anterioridad, o a una registrada y vigente, aplicada a los mismos "
               "o similares productos o servicios.", fraccion="XVIII")
L173_CONSENT = L("173", "Lo dispuesto por las fracciones XVIII, XIX y XX del presente artículo no resultará aplicable "
                 "respecto a las marcas semejantes en grado de confusión o idénticas para productos o servicios "
                 "similares, cuando se exhiba el consentimiento expreso y por escrito, en términos del Reglamento de "
                 "esta Ley.", parrafo="penúltimo")
L173_IV = L("173", "Los signos que considerando el conjunto de sus características sean descriptivos de los "
            "productos o servicios que pretenden distinguir. Quedan incluidos en este supuesto, los signos que en el "
            "comercio sirvan para designar la especie, calidad, cantidad, composición, destino, valor, lugar de origen "
            "o la época de producción de los productos o servicios;", fraccion="IV")
L173_IV_B = L("173", "Quedan incluidos en este supuesto, los signos que en el comercio sirvan para designar la "
              "especie, calidad, cantidad, composición, destino, valor, lugar de origen o la época de producción de "
              "los productos o servicios;", fraccion="IV")
L173_ADQUIRIDA = L("173", "Lo dispuesto por las fracciones I, II, III, IV, V y VI del presente artículo no resultará "
                   "aplicable, cuando derivado del uso que se hubiese hecho en el comercio en los productos o "
                   "servicios para los cuales se solicita la marca, ésta haya adquirido un carácter distintivo en "
                   "territorio nacional, de conformidad con lo dispuesto por el Reglamento de esta Ley.",
                   parrafo="antepenúltimo")

L214 = lambda fr, texto: L("214", texto, fraccion=fr)
R105 = lambda fr, texto: R("105", texto, fraccion=fr)
R105_IV = R105("IV", "En caso de que la marca solicitada haya adquirido un carácter distintivo derivado del uso en el "
                     "comercio en México, deberá señalarlo expresamente en la solicitud, acompañando las pruebas que lo "
                     "acrediten;")
R107 = R("107", "podrá señalarse un sitio de Internet, siempre y cuando se manifieste bajo protesta de decir verdad "
                "por escrito que no se cuenta con un establecimiento físico.")
R108_II = R("108", "Referirse a los productos o servicios con los nombres o denominaciones con que aparecen en "
                   "la Lista Alfabética de la Clasificación Internacional Vigente, en la Lista Complementaria "
                   "de Productos y Servicios publicadas en la Gaceta o utilizar descripciones análogas a las "
                   "indicadas en la Lista Alfabética.", fraccion="II")
L27_I = L("27", "Mediante carta poder simple suscrita ante dos personas testigos, en México o en el extranjero, si la "
                "mandante es persona física nacional o extranjera;", fraccion="I")
L27_II = L("27", "En este caso, en la carta poder deberá manifestarse que quien la otorga cuenta con facultades para ello "
                 "y citarse el instrumento en el que consten dichas facultades.", fraccion="II")
L27_TESTIGOS = L("27", "deberá contener el nombre y firma de las personas testigos;", fraccion="II")

PLAZO_225 = Plazo(meses=2, desde="El día hábil siguiente a que surte efectos la notificación del oficio.",
                  admite_adicional=True, fundamento=[L225_PLAZO], fundamento_adicional=[L226_ADICIONAL, L226_DESDE, R8])
CONSEC_ABANDONO = "Si no contestas a tiempo, tu solicitud se da por abandonada (se pierde el trámite)."
CONSEC_FORMA = ("Si no contestas a tiempo, o contestas sólo una parte, tu solicitud se tiene por abandonada y se "
                "desecha de plano (se pierde el trámite).")
R11_DESECHA = R("11", "En caso de no cumplir con el requerimiento dentro del plazo señalado o efectuarlo de manera "
                "parcial, la solicitud o promoción será desechada de plano.", parrafo="penúltimo")
R11_PAGO = R("11", "Presentar el comprobante de pago de la tarifa correspondiente.", fraccion="VII")
L215_PAGO = L("215", "A la solicitud de registro de marca deberá acompañarse el comprobante del pago de la tarifa "
              "correspondiente.")


PRUEBAS_EXP = ["DOCUMENTAL PÚBLICA. Consistente en las constancias que integran el expediente citado al rubro, "
               "incluidas la solicitud y la representación del signo solicitado.",
               "INSTRUMENTAL DE ACTUACIONES. Consistente en todo lo actuado en el expediente citado al rubro, en cuanto "
               "favorezca mis intereses.",
               "PRESUNCIONAL LEGAL Y HUMANA. En todo lo que me beneficie y resulte de las constancias del expediente."]


def H(id, pregunta, ejemplo=None, ayuda=None, tipo="texto", si=None):
    return Hueco(id=id, pregunta=pregunta, ejemplo=ejemplo, ayuda=ayuda, tipo=tipo, si=si or {})


def O(valor, etiqueta, texto="", fundamento=(), documentos=(), alerta=None, impide=None):
    return Opcion(valor=valor, etiqueta=etiqueta, texto=texto, fundamento=list(fundamento),
                  documentos=list(documentos), alerta=alerta, impide=impide)


def HO(id, pregunta, *opciones, ayuda=None, si=None):
    """Pregunta cerrada: la opción elegida decide el texto del escrito."""
    return Hueco(id=id, pregunta=pregunta, ayuda=ayuda, tipo="opcion", opciones=list(opciones),
                 ejemplo=opciones[0].valor, si=si or {})


def HC(id, pregunta, si_es="Sí", no_es="No", impide=None, alerta=None, ayuda=None):
    """Confirmación de un hecho que el escrito afirma. Con «impide», si la respuesta es «no» no sale para firma."""
    return HO(id, pregunta, O("si", si_es), O("no", no_es, impide=impide, alerta=alerta), ayuda=ayuda)


# ------------------------------------------------------------------ requerimientos
REQS = []

# 1 · Forma: productos o servicios imprecisos ---------------------------------------------
REQS.append(Requerimiento(
    id="forma_productos_servicios",
    nombre_claro="Te pidieron aclarar qué productos o servicios cubre tu marca",
    nombre_tecnico="Requerimiento de forma: precisión de productos o servicios",
    momento="Examen de forma, después del mes de publicación de la solicitud.",
    que_te_piden=("Te pidieron corregir datos (requerimiento de forma). Algunos productos o servicios de tu "
                  "solicitud son muy generales. Debes nombrarlos de forma concreta, como en la lista oficial de Niza."),
    fundamento=[L225_COMUNICA, R115,
                L("214", "Los productos o servicios específicos en los que se aplicará la marca;", fraccion="IV"),
                L215_PAGO, R11_PAGO,
                L("176", "Las marcas se registrarán en relación con productos o servicios específicos determinados "
                         "conforme a la clasificación y reglas que establezca el Reglamento de esta Ley."),
                R("108", "Indicar los productos o servicios específicos pertenecientes a una misma clase",
                  fraccion="I"),
                R("108", "Referirse a los productos o servicios con los nombres o denominaciones con que aparecen en "
                         "la Lista Alfabética de la Clasificación Internacional Vigente, en la Lista Complementaria "
                         "de Productos y Servicios publicadas en la Gaceta o utilizar descripciones análogas a las "
                         "indicadas en la Lista Alfabética.", fraccion="II")],
    plazo=PLAZO_225,
    consecuencia=CONSEC_FORMA,
    consecuencia_fundamento=[L225_ABANDONO, R11_DESECHA],
    documentos=["Comprobante de pago de la tarifa por contestar el oficio"],
    frases=["productos especificos", "no son especificos", "imprecis", "lista alfabetica",
            "clasificacion internacional … precis", "terminos vagos", "no permite identificar … productos",
            "articulo 108 del reglamento", "descripcion de los productos … no"],
    semaforo=Semaforo(color="verde", regla="Sólo aclaras o reduces tu lista, sin agregar ni cambiar productos. "
                                          "Si necesitas agregar o cambiar productos, es un nuevo trámite: pide asesoría."),
    rutas=[Ruta(
        id="precisar_productos",
        nombre="Precisar tus productos o servicios",
        explicacion=("Escribe tu lista con nombres concretos de la lista de Niza. Sólo puedes aclarar o quitar. "
                     "Si agregas o cambias productos, el IMPI lo trata como un trámite nuevo. "
                     "Busca los nombres exactos en ClasNiza, la herramienta gratuita del IMPI: "
                     "https://clasniza.impi.gob.mx/clases. Reúne los términos de la Clasificación de Niza y de la Lista "
                     "Complementaria del IMPI. Tiene tres formas de buscar: «Buscador» (por palabra, por ejemplo "
                     "«pan»), «Clases» (los términos de cada clase) y «Alfabética» (de la A a la Z). Copia el término "
                     "tal como aparece. "
                     "Ojo: el IMPI anuncia que ClasNiza deja de operar el 31 de diciembre de 2026; después, la "
                     "búsqueda se hace en Marcanet 2.0 (https://marcanet2.impi.gob.mx)."),
        fundamento=[R("108", "Indicar los productos o servicios específicos pertenecientes a una misma clase",
                      fraccion="I"), R108_II, L227],
        plantilla=("En atención al requerimiento formulado respecto de los productos señalados en la solicitud, con "
                   "fundamento en el artículo 225 " + LEY_TXT + " y en el artículo 108 " + REG_TXT + ", preciso que "
                   "los productos para los que solicito el registro son los siguientes: "
                   "[[descripcion_correcta_productos]].\n\n"
                   "Manifiesto que esta precisión no aumenta el número de productos ni sustituye los señalados en la "
                   "solicitud inicial, por lo que no implica un nuevo trámite en términos del artículo 227 " + LEY_TXT + "."),
        huecos=[H("descripcion_correcta_productos",
                  "Escribe tus productos con nombres concretos, separados por punto y coma.",
                  ejemplo="pan; pasteles; galletas; bollería; tortillas de harina",
                  ayuda="Copia los nombres tal como aparecen en ClasNiza (https://clasniza.impi.gob.mx/clases): "
                        "busca por palabra en «Buscador» o revisa la lista de tu clase en «Clases». No agregues productos "
                        "nuevos.", tipo="texto_largo"),
                HC("solo_precisa", "¿Todo lo que escribiste ya estaba cubierto por la lista de tu solicitud?",
                   "Sí, sólo aclaré o quité", "No, agregué o cambié algo",
                   impide="Agregaste o cambiaste productos o servicios: eso es un trámite nuevo, con nueva fecha y nuevo "
                          "pago (art. 227 de la Ley). Quítalos o consulta a un abogado.")])],
    en_ejemplos=True))

# 2 · Forma: otros datos de la solicitud -------------------------------------------------
REQS.append(Requerimiento(
    id="forma_datos_solicitud",
    nombre_claro="Te pidieron corregir o completar un dato de tu solicitud",
    nombre_tecnico="Requerimiento de forma: datos o documentos de la solicitud",
    momento="Examen de forma, después del mes de publicación de la solicitud.",
    que_te_piden=("Te pidieron corregir datos (requerimiento de forma). A tu solicitud le falta un dato o un "
                  "documento, o alguno está mal. Debes darlo o corregirlo."),
    fundamento=[L225_COMUNICA, R115, R11_FINAL,
                L("214", "La ubicación de uno o más establecimientos o negociaciones relacionados con la marca, "
                         "siempre y cuando, se haya señalado fecha de primer uso;", fraccion="VII")],
    plazo=PLAZO_225,
    consecuencia=CONSEC_FORMA,
    consecuencia_fundamento=[L225_ABANDONO, R11_DESECHA],
    documentos=[],
    frases=["ubicacion del establecimiento", "domicilio del establecimiento", "fecha de primer uso",
            "traduccion", "transliteracion", "idioma distinto",
            "caracteres estandar", "representacion del signo … legible", "datos de la persona solicitante",
            "traduccion del signo", "transliteracion"],
    semaforo=Semaforo(color="verde", regla="Es un dato que tú conoces o un documento que tú tienes."),
    rutas=[Ruta(
        id="subsanar_dato",
        nombre="Dar o corregir el dato que te piden",
        explicacion="Escribe el dato correcto, tal como te lo piden. Si te piden un documento, anéxalo.",
        fundamento=[L225_COMUNICA],
        plantilla=("{{si forma_entrega=dato}}En atención al requerimiento de forma contenido en el oficio que se "
                   "contesta, con fundamento en el artículo 225 " + LEY_TXT + " y en [[que_te_pidieron]], subsano la "
                   "omisión señalada en los siguientes términos: [[dato_corregido]].\n\n"
                   "{{si forma_entrega=documento}}En atención al requerimiento de forma contenido en el oficio que se "
                   "contesta, con fundamento en el artículo 225 " + LEY_TXT + " y en [[que_te_pidieron]], subsano la "
                   "omisión señalada mediante la exhibición del siguiente documento, que acompaño al presente: "
                   "[[documento_entregado]].\n\n"
                   "{{si forma_entrega=ambos}}En atención al requerimiento de forma contenido en el oficio que se "
                   "contesta, con fundamento en el artículo 225 " + LEY_TXT + " y en [[que_te_pidieron]], subsano la "
                   "omisión señalada en los siguientes términos: [[dato_corregido]]; y, para acreditarlo, acompaño al "
                   "presente el siguiente documento: [[documento_entregado]].\n\n"
                   "{{si que_te_pidieron=sitio_internet}}Al efecto, manifiesto bajo protesta de decir verdad que no se "
                   "cuenta con un establecimiento físico, por lo que se señala un sitio de Internet como ubicación de la "
                   "negociación relacionada con la marca, en términos del artículo 107 " + REG_TXT + "."),
        huecos=[HO("que_te_pidieron", "¿Qué te pidieron exactamente?",
                   O("establecimiento", "La dirección de tu establecimiento", "el artículo 214, fracción VII, " + LEY_TXT,
                     [L214("VII", "La ubicación de uno o más establecimientos o negociaciones relacionados con la marca")]),
                   O("sitio_internet", "La dirección de tu establecimiento, pero sólo vendes por internet",
                     "el artículo 214, fracción VII, " + LEY_TXT,
                     [L214("VII", "La ubicación de uno o más establecimientos o negociaciones relacionados con la marca"),
                      R107],
                     alerta="El escrito dirá, bajo protesta de decir verdad, que no tienes un establecimiento físico. "
                            "Si sí lo tienes, elige la opción anterior."),
                   O("traduccion_signo", "La traducción al español de palabras de tu marca",
                     "el artículo 105, fracción V, " + REG_TXT,
                     [R105("V", "La traducción, cuando el signo se presente en idioma o lengua indígena distinta al "
                                "español")]),
                   O("transliteracion", "Cómo se escriben en nuestro alfabeto los caracteres de tu marca",
                     "el artículo 105, fracción VI, " + REG_TXT,
                     [R105("VI", "La transliteración del signo cuando se indique en caracteres no latinos, glifos o "
                                 "números no arábigos.")]),
                   O("caracteres_estandar", "Decir que tu marca usa caracteres estándar",
                     "el artículo 214, fracción VIII, " + LEY_TXT,
                     [L214("VIII", "se deberá incluir la manifestación expresa de que en la representación del signo se "
                                   "han usado caracteres estándar.")]),
                   O("primer_uso", "La fecha en que usaste tu marca por primera vez",
                     "el artículo 214, fracción III, " + LEY_TXT,
                     [L214("III", "La fecha de primer uso de la marca, la que no podrá ser modificada ulteriormente, o en "
                                  "su caso, la mención de que no se ha usado.")],
                     alerta="Revisa bien la fecha: después no se puede modificar (art. 214, fracción III, de la Ley)."),
                   O("datos_solicitante", "El nombre, domicilio o correo del solicitante",
                     "el artículo 214, fracción I, " + LEY_TXT,
                     [L214("I", "El nombre, domicilio y correo electrónico de la persona solicitante;")]),
                   O("documento_traducido", "La traducción de un documento en otro idioma",
                     "el artículo 11, fracción VIII, " + REG_TXT,
                     [R("11", "Presentar la traducción de los documentos escritos en idioma distinto al español que se "
                              "acompañen con la solicitud o promoción respectiva.", fraccion="VIII")]),
                   O("otro", "Otro dato o documento", "el artículo 11 " + REG_TXT, [R11_FINAL]),
                   ayuda="Búscalo en el oficio. De esto depende el artículo que citará tu escrito."),
                HO("forma_entrega", "¿Cómo lo vas a responder?",
                   O("dato", "Escribo el dato"),
                   O("documento", "Entrego un documento", documentos=["El documento que pide el oficio"]),
                   O("ambos", "Escribo el dato y entrego un documento", documentos=["El documento que pide el oficio"])),
                H("dato_corregido", "Escribe el dato correcto que te piden.",
                  ejemplo="la ubicación del establecimiento relacionado con la marca es Calle Ficticia 123, "
                          "Col. Centro, C.P. 00000, Ciudad Ejemplo, Estado Ejemplo",
                  tipo="texto_largo", si={"forma_entrega": ["dato", "ambos"]}),
                H("documento_entregado", "¿Qué documento entregas? Descríbelo.",
                  ejemplo="traducción al español del documento presentado con la solicitud",
                  si={"forma_entrega": ["documento", "ambos"]})])],
    en_ejemplos=True))

# 3 · Impedimento relativo: anterioridad (art. 173 fr. XVIII) ------------------------------
REQS.append(Requerimiento(
    id="anterioridad_173_xviii",
    nombre_claro="Tu marca se parece a otra que ya está registrada o en trámite",
    nombre_tecnico="Impedimento relativo: anterioridad (art. 173, fracción XVIII, de la Ley)",
    momento="Examen de fondo, después del examen de forma.",
    que_te_piden=("El IMPI encontró marcas parecidas a la tuya (anterioridades). Dice que pueden confundir a la "
                  "gente. Puedes explicar por qué no se confunden o presentar un permiso del dueño."),
    fundamento=[L173_XVIII, L225_COMUNICA, R116],
    plazo=PLAZO_225,
    consecuencia=CONSEC_ABANDONO + " Si contestas y el IMPI no te da la razón, puede negar el registro.",
    consecuencia_fundamento=[L225_ABANDONO, L230_NIEGA],
    documentos=[],
    frases=["fraccion xviii", "anterioridad", "semejanza en grado de confusion", "previamente registrad",
            "riesgo de confusion … marca"],
    semaforo=Semaforo(color="amarillo", regla="Hay marcas de otras personas en juego. Conviene asesoría para "
                                              "argumentar o negociar un permiso."),
    rutas=[
        Ruta(id="argumentar_no_confusion",
             nombre="Explicar por qué tu marca no se confunde",
             explicacion=("Explicas en qué se distingue tu marca: cómo se ve, cómo suena, qué significa y a qué "
                          "productos se aplica."),
             fundamento=[L173_XVIII, L225_COMUNICA],
             plantilla=("En relación con el impedimento señalado con fundamento en el artículo 173, fracción XVIII, "
                        + LEY_TXT + ", respecto de [[anterioridades_citadas]], manifiesto que dicho impedimento no se "
                        "actualiza. Esa fracción exige que concurran dos elementos: que los signos sean idénticos o "
                        "semejantes en grado de confusión, y que se apliquen a los mismos o similares productos o "
                        "servicios. La apreciación debe ser global e interdependiente: atender a la impresión de "
                        "conjunto que los signos dejan en el consumidor y, a la vez, a la relación concreta entre los "
                        "productos. [[base_argumento]], como se expone a continuación.\n\n"
                        "{{si base_argumento=ambos}}I. Los signos, apreciados en su conjunto, producen impresiones "
                        "distintas.\n\n"
                        "{{si base_argumento=signos}}Los signos, apreciados en su conjunto, producen impresiones "
                        "distintas.\n\n"
                        "{{si base_argumento=ambos|signos}}a) Aspectos fonético y ortográfico. [[diferencias_escritura_sonido]]. Aun si existiera "
                        "alguna proximidad sonora, ésta no puede analizarse de forma aislada, sino junto con los demás "
                        "elementos del signo.\n\n"
                        "{{si base_argumento=ambos|signos;tiene_diseno=si}}b) Aspecto gráfico. "
                        "[[diferencias_graficas]].\n\n"
                        "{{si base_argumento=ambos|signos;tiene_diseno=no}}b) Aspecto gráfico. El signo solicitado se "
                        "integra únicamente por palabras, sin diseño, por lo que su comparación visual se limita a la "
                        "forma en que se escribe, conforme a lo expuesto en el inciso anterior.\n\n"
                        "{{si base_argumento=ambos|signos}}c) Aspecto conceptual. [[diferencias_conceptuales]]. Una evocación aproximada, en su caso, es "
                        "sólo uno de los componentes del cotejo y no basta por sí misma para concluir que existe "
                        "confusión.\n\n"
                        "{{si base_argumento=ambos}}II. Los productos no son iguales ni similares en grado de "
                        "generar confusión.\n\n"
                        "{{si base_argumento=productos}}Los productos no son iguales ni similares en grado de generar "
                        "confusión.\n\n"
                        "{{si base_argumento=ambos|productos}}La coincidencia en una misma clase no implica similitud automática: la comparación debe hacerse producto "
                        "contra producto, atendiendo a los productos expresamente señalados en cada solicitud o "
                        "registro.\n\n"
                        "{{si base_argumento=ambos|productos}}a) Naturaleza y finalidad. [[naturaleza_finalidad]].\n\n"
                        "{{si base_argumento=ambos|productos}}b) Sustituibilidad y complementariedad. "
                        "[[sustitucion_complementariedad]].\n\n"
                        "{{si base_argumento=ambos|productos}}c) Consumidor, mercado y canales de "
                        "comercialización. [[consumidor_canales]]. Estas "
                        "consideraciones se formulan a partir de las características objetivas de los productos y se "
                        "acreditarán, en su caso, con los elementos que obran en el expediente.\n\n"
                        "En consecuencia, valorados conjuntamente los elementos anteriores, no existe un riesgo de que "
                        "el público consumidor atribuya a los productos un mismo origen empresarial, por lo que "
                        "solicito que se reconsidere el impedimento comunicado y se continúe con el trámite, en "
                        "términos del artículo 225 " + LEY_TXT + "."),
             huecos=[H("anterioridades_citadas", "¿Qué marcas te citaron? (las llenamos con lo que leímos del oficio)",
                       ejemplo="las marcas citadas en el oficio", tipo="texto_largo"),
                     HO("base_argumento", "¿En qué te distingues de las marcas citadas?",
                        O("ambos", "En las dos cosas: la marca y lo que vendemos son distintos",
                          "Ninguno de los dos elementos concurre de manera suficiente en el caso"),
                        O("signos", "Sólo en la marca: vendemos cosas iguales o parecidas",
                          "Como la ley exige ambos elementos, basta que falte uno para que el impedimento no se actualice; "
                          "en el caso, no concurre el primero, porque los signos no son idénticos ni semejantes en grado "
                          "de confusión"),
                        O("productos", "Sólo en lo que vendemos: las marcas sí se parecen",
                          "Como la ley exige ambos elementos, basta que falte uno para que el impedimento no se actualice; "
                          "en el caso, no concurre el segundo, porque los signos no se aplican a los mismos o similares "
                          "productos o servicios"),
                        ayuda="Elige sólo lo que puedas sostener. Basta con uno de los dos, pero negar un parecido "
                              "evidente debilita tu respuesta."),
                     HO("tiene_diseno", "¿Cómo es tu marca?",
                        O("si", "Lleva dibujo, colores o un tipo de letra propio"), O("no", "Es sólo palabras"),
                        si={"base_argumento": ["ambos", "signos"]}),
                     H("diferencias_escritura_sonido",
                       "¿En qué se escribe y se pronuncia distinto tu marca frente a las citadas?",
                       ayuda="Fíjate en las palabras completas, cuántas sílabas tienen, con qué letras empiezan y "
                             "cómo suenan al decirlas en voz alta.",
                       ejemplo="Mi marca se integra por dos palabras que, leídas y pronunciadas en conjunto, tienen "
                               "una estructura, un número de sílabas y una terminación distintos a los de las marcas "
                               "citadas, que se integran por una sola palabra o por un término en otro idioma",
                       tipo="texto_largo", si={"base_argumento": ["ambos", "signos"]}),
                     H("diferencias_graficas", "¿En qué se ven distintas las marcas (dibujo, colores, tipo de letra)?",
                       ejemplo="Mi marca se presenta con una composición visual propia que no reproduce ni imita la "
                               "presentación de las marcas citadas",
                       tipo="texto_largo", si={"base_argumento": ["ambos", "signos"], "tiene_diseno": ["si"]}),
                     H("diferencias_conceptuales", "¿Qué idea transmite tu marca y qué idea transmiten las otras?",
                       ejemplo="Mi marca evoca la idea de un producto horneado y dorado, mientras que las marcas "
                               "citadas no transmiten esa misma idea en su conjunto",
                       tipo="texto_largo", si={"base_argumento": ["ambos", "signos"]}),
                     H("naturaleza_finalidad", "¿Qué son y para qué sirven tus productos, comparados con los de "
                                               "esas marcas?",
                       ejemplo="Mis productos son pan y repostería elaborados de forma artesanal para su consumo "
                               "inmediato, mientras que las marcas citadas amparan productos de distinta naturaleza "
                               "y finalidad",
                       tipo="texto_largo", si={"base_argumento": ["ambos", "productos"]}),
                     H("sustitucion_complementariedad", "¿Se puede comprar uno en lugar del otro? ¿Se usan o se "
                                                        "compran necesariamente juntos?",
                       ejemplo="Los productos no se sustituyen entre sí ni son necesariamente complementarios: quien "
                               "adquiere uno no satisface con él la necesidad que cubre el otro",
                       tipo="texto_largo", si={"base_argumento": ["ambos", "productos"]}),
                     H("consumidor_canales", "¿Quién compra tus productos, cómo los elige y dónde se venden?",
                       ayuda="Por ejemplo: público en general en tu tienda, empresas por pedido, tiendas en línea.",
                       ejemplo="Mis productos se venden al público en mi propio establecimiento, mientras que los "
                               "de las marcas citadas se comercializan por canales y a destinatarios distintos",
                       tipo="texto_largo", si={"base_argumento": ["ambos", "productos"]})],
             pruebas=PRUEBAS_EXP,
             semaforo="amarillo", regla_semaforo="Argumentar la confusión es técnico: conviene asesoría."),
        Ruta(id="limitar_productos",
             nombre="Quitar de tu solicitud los productos que chocan con la otra marca",
             explicacion=("Si sólo algunos de tus productos coinciden con los de la otra marca, puedes quitarlos "
                          "de tu solicitud y conservar los demás. Sólo puedes quitar: si agregas o cambias "
                          "productos, el IMPI lo trata como un trámite nuevo."),
             fundamento=[L173_XVIII, L227, L225_COMUNICA],
             plantilla=("En relación con el impedimento señalado con fundamento en el artículo 173, fracción XVIII, "
                        + LEY_TXT + ", respecto de [[anterioridades_citadas]], y a efecto de superarlo, limito los "
                        "productos de la presente solicitud a los siguientes: [[productos_que_conservas]]; por lo que "
                        "excluyo expresamente: [[productos_excluidos]].\n\n"
                        "Esta limitación no aumenta el número de productos ni sustituye o cambia los señalados en la "
                        "solicitud inicial, por lo que no se ubica en ninguno de los supuestos del artículo 227 "
                        + LEY_TXT + ". [[limitacion_basta]] y se continúe con el trámite respecto de los "
                        "productos que se conservan, en términos del artículo 225 " + LEY_TXT + "."),
             huecos=[H("anterioridades_citadas", "¿Qué marcas te citaron? (las llenamos con lo que leímos del oficio)",
                       ejemplo="las marcas citadas en el oficio", tipo="texto_largo"),
                     H("productos_que_conservas", "¿Qué productos quieres conservar en tu solicitud?",
                       ayuda="Sólo productos que ya estaban en tu solicitud. No agregues nuevos.",
                       ejemplo="pan; bollería; tortillas de harina", tipo="texto_largo"),
                     H("productos_excluidos", "¿Qué productos quitas para no chocar con la otra marca?",
                       ejemplo="pasteles; galletas", tipo="texto_largo"),
                     HC("limitacion_solo_quita", "¿Todo lo que conservas ya estaba en tu solicitud, tal cual?",
                        "Sí, sólo quité", "No, agregué o cambié algo",
                        impide="Agregaste o cambiaste productos o servicios: eso es un trámite nuevo (art. 227 de la "
                               "Ley)."),
                     HO("limitacion_basta", "Lo que conservas, ¿es distinto de lo que protege la marca citada?",
                        O("si", "Sí, ya no coincidimos en nada",
                          "Con ella desaparece la coincidencia de productos que sustentó el impedimento, por lo que "
                          "solicito que se tenga por superado"),
                        O("parcial", "No del todo, o no estoy seguro",
                          "Con ella se reduce la coincidencia de productos que sustentó el impedimento, por lo que "
                          "solicito que éste se reconsidere",
                          alerta="Si todavía coinciden en algo, quitar productos puede no bastar: combínalo con "
                                 "argumentos o con un permiso del dueño, con ayuda de un abogado."))],
             pruebas=PRUEBAS_EXP,
             semaforo="amarillo",
             regla_semaforo=("Quitar productos es definitivo y conviene revisarlo. Fundamento: el art. 227 de la Ley "
                             "sólo prohíbe aumentar, sustituir o cambiar productos; no localicé un artículo que "
                             "regule expresamente la limitación durante el trámite.")),
        Ruta(id="consentimiento",
             nombre="Presentar un permiso por escrito del dueño de la otra marca",
             explicacion=("Si el dueño de la otra marca acepta que convivan, firma una carta (consentimiento). Tú la "
                          "anexas a tu respuesta."),
             fundamento=[L173_CONSENT,
                         R("88", "se aceptará el consentimiento expreso y por escrito de la persona titular del "
                                 "expediente en trámite previo o el registro marcario, relacionado con la "
                                 "coexistencia de signos distintivos"),
                         R("89", "La indicación sobre el origen empresarial de cada uno de los signos distintivos y "
                                 "los productos o servicios que los identifican, objeto del consentimiento;",
                           fraccion="I"),
                         R("89", "Las limitaciones o exclusiones expresas sobre ciertos productos o servicios que "
                                 "identifican los signos correspondientes, en su caso;", fraccion="II"),
                         R("89", "La delimitación de los sectores comerciales o el público consumidor al cual se dirigen "
                                 "los productos o servicios, en su caso", fraccion="III"),
                         R("90", "la persona solicitante podrá exhibir el consentimiento de manera voluntaria, al "
                                 "momento de presentar la solicitud o, en su caso, al dar respuesta a un "
                                 "requerimiento del Instituto, si como resultado del examen de la solicitud se "
                                 "desprende la existencia de una anterioridad o un impedimento al registro.")],
             documentos=["Carta de consentimiento firmada por el dueño de cada marca citada, con lo que pide el "
                         "art. 89 del Reglamento"],
             plantilla=("En relación con el impedimento señalado con fundamento en el artículo 173, fracción XVIII, "
                        + LEY_TXT + ", exhibo el consentimiento expreso y por escrito otorgado por "
                        "[[titular_anterioridad]], titular de [[anterioridad_consentida]], para la coexistencia de los "
                        "signos, en términos del penúltimo párrafo del artículo 173 " + LEY_TXT + " y de los "
                        "artículos 88, 89 y 90 " + REG_TXT + ". Dicho consentimiento contiene la indicación sobre el "
                        "origen empresarial de cada uno de los signos y los productos o servicios que identifican, "
                        "conforme al artículo 89, fracción I, " + REG_TXT + ". Por lo anterior, solicito que se tenga "
                        "por superado el impedimento[[consentimiento_cubre]] y se continúe con el trámite."),
             huecos=[H("titular_anterioridad", "¿Quién es el dueño de la otra marca que firmó el permiso?",
                       ejemplo="Comercializadora Ficticia, S.A. de C.V."),
                     H("anterioridad_consentida", "¿Qué marca o registro cubre ese permiso?",
                       ejemplo="el registro citado en el oficio"),
                     HC("consentimiento_completo", "¿La carta ya está firmada y dice a qué empresa o persona pertenece "
                        "cada marca y qué productos o servicios protege?",
                        impide="La carta debe estar firmada e indicar el origen empresarial de cada marca y sus productos "
                               "o servicios (art. 89, fracción I, del Reglamento).",
                        ayuda="Si aplica, también debe decir qué productos quedan excluidos y a qué público o sector se "
                              "dirige cada marca (art. 89, fracciones II y III, del Reglamento)."),
                     HO("consentimiento_cubre", "¿Ese permiso cubre todas las marcas que te citaron?",
                        O("si", "Sí, todas"),
                        O("no", "No, falta alguna", " respecto de dicha anterioridad",
                          impide="Falta responder por las demás marcas citadas: sin eso, el impedimento sigue en pie "
                                 "para ellas."))],
             pruebas=["DOCUMENTAL PRIVADA. Consistente en el escrito de consentimiento otorgado por "
                      "[[titular_anterioridad]], que se acompaña al presente."] + PRUEBAS_EXP[1:],
             semaforo="amarillo", regla_semaforo="La carta debe cumplir el art. 89 del Reglamento: conviene revisarla."),
        Ruta(id="suspension_228",
             nombre="Pedir que se pause tu trámite porque demandaste la otra marca",
             explicacion=("Si ya iniciaste un juicio ante el IMPI para anular, cancelar o declarar la caducidad de "
                          "la otra marca, puedes pedir que pausen tu trámite mientras se resuelve."),
             fundamento=[L("228", "Cuando la solicitud se encuentre en alguno de los impedimentos relativos a la "
                                  "existencia de uno o varios registros o publicaciones de uno o varios nombres "
                                  "comerciales, idénticos o similares en grado de confusión y se presente una "
                                  "solicitud de declaración administrativa de nulidad, caducidad o cancelación sobre "
                                  "la marca o aviso comercial registrado", fraccion="I"),
                         L("228", "La suspensión se ordenará de oficio o se solicitará a petición de cualquiera de "
                                  "las partes en el procedimiento de declaración administrativa correspondiente, "
                                  "dentro del plazo de dos meses o el adicional previstos en los artículos 225 y 226 "
                                  "de esta Ley.", fraccion="I"),
                         L("228", "En caso de que los procedimientos sean iniciados a petición de parte, la persona "
                                  "solicitante deberá manifestarlo por escrito en el expediente de registro de marca en la "
                                  "cual solicita la suspensión.", fraccion="I")],
             documentos=["Copia del escrito con el que iniciaste la acción contra la otra marca"],
             plantilla=("En relación con el impedimento señalado con fundamento en el artículo 173, fracción XVIII, "
                        + LEY_TXT + ", y con fundamento en el artículo 228, fracción I, " + LEY_TXT + ", solicito la "
                        "suspensión del trámite de la presente solicitud, en virtud de que promoví solicitud de "
                        "declaración administrativa de [[tipo_accion]], con número de expediente o folio "
                        "[[expediente_accion]], en contra de [[anterioridad_atacada]]. Lo anterior se manifiesta por "
                        "escrito en este expediente para los efectos del artículo 228, fracción I, " + LEY_TXT + "."),
             huecos=[HO("tipo_accion", "¿Qué pediste al IMPI contra la otra marca?",
                        O("caducidad", "Caducidad (por ejemplo, porque no la usan)", "caducidad"),
                        O("nulidad", "Nulidad (porque se otorgó mal)", "nulidad"),
                        O("cancelacion", "Cancelación", "cancelación")),
                     HC("accion_presentada", "¿Ya presentaste esa solicitud y la otra marca ya está registrada?",
                        impide="La suspensión procede cuando ya presentaste la nulidad, caducidad o cancelación contra una "
                               "marca registrada (art. 228, fracción I, de la Ley)."),
                     H("expediente_accion", "¿Qué número de expediente o folio le dieron?",
                       ejemplo="0000/2026 (ficticio)"),
                     H("anterioridad_atacada", "¿Contra qué registro la iniciaste?",
                       ejemplo="el registro citado en el oficio")],
             semaforo="rojo", regla_semaforo="Implica un litigio ante el IMPI: busca abogado ya.")],
    en_ejemplos=True))

# 4 · Impedimento absoluto: signo descriptivo (art. 173 fr. IV) ----------------------------
REQS.append(Requerimiento(
    id="impedimento_descriptivo_173_iv",
    nombre_claro="El IMPI dice que tu marca sólo describe tu producto",
    nombre_tecnico="Impedimento absoluto: signo descriptivo (art. 173, fracción IV, de la Ley)",
    momento="Examen de fondo, después del examen de forma.",
    que_te_piden=("El IMPI dice que tu marca sólo describe lo que vendes (impedimento absoluto). Una marca así no "
                  "distingue tu negocio. Puedes explicar por qué sí distingue, o probar que la gente ya la reconoce."),
    fundamento=[L173_IV, L225_COMUNICA, R116],
    plazo=PLAZO_225,
    consecuencia=CONSEC_ABANDONO + " Si contestas y el IMPI no te da la razón, puede negar el registro.",
    consecuencia_fundamento=[L225_ABANDONO, L230_NIEGA],
    frases=["fraccion iv del articulo 173", "articulo 173, fraccion iv", "173 fraccion iv", "descriptiv",
            "designa la especie", "carece de distintividad … caracteristicas", "indica la calidad"],
    semaforo=Semaforo(color="amarillo", regla="Defender que una marca no es descriptiva requiere argumentos y, a "
                                              "veces, pruebas. Conviene asesoría."),
    rutas=[
        Ruta(id="argumentar_no_descriptiva",
             nombre="Explicar por qué tu marca no sólo describe",
             explicacion=("Explicas qué tiene de original tu marca vista completa: palabras inventadas, juegos de "
                          "palabras, dibujos o colores que no describen el producto."),
             fundamento=[L173_IV, L225_COMUNICA],
             plantilla=("En relación con el impedimento señalado con fundamento en el artículo 173, fracción IV, "
                        + LEY_TXT + ", manifiesto que la marca que solicito, considerada en el conjunto de sus "
                        "características, no es descriptiva de los productos que pretende distinguir. La fracción IV "
                        "se refiere a los signos que, considerando el conjunto de sus características, describen los "
                        "productos; no alcanza a los signos evocativos, que sólo sugieren una idea y exigen del "
                        "consumidor un esfuerzo de imaginación para relacionarla con el producto. En el caso, "
                        "[[razones_no_descriptiva]].\n\n"
                        "Por lo anterior, solicito que se tenga por superado el impedimento y se continúe con el "
                        "trámite, en términos del artículo 225 " + LEY_TXT + "."),
             huecos=[H("razones_no_descriptiva", "¿Qué hace única a tu marca, más allá de decir qué vendes?",
                       ejemplo="la marca combina palabras de manera evocativa y no indica directamente la especie, "
                               "calidad ni composición de los productos, por lo que el consumidor requiere un "
                               "esfuerzo de imaginación para relacionarla con ellos",
                       tipo="texto_largo")],
             pruebas=PRUEBAS_EXP,
             semaforo="amarillo", regla_semaforo="Argumento técnico: conviene asesoría."),
        Ruta(id="distintividad_adquirida",
             nombre="Probar que la gente ya reconoce tu marca por su uso",
             explicacion=("Si usas tu marca desde hace años y la gente la identifica contigo, puedes probarlo con "
                          "publicidad, ventas o encuestas."),
             fundamento=[L173_ADQUIRIDA,
                         R("86", "se entenderá que una marca ha adquirido un carácter distintivo en territorio "
                                 "nacional, cuando se acredite:"),
                         R("86", "El uso prolongado y exclusivo del signo distintivo del que se trate, conforme a las "
                                 "prácticas comerciales del sector al que pertenezcan los productos o servicios, y",
                           fraccion="I"),
                         R("86", "La identificación del producto o servicio con el signo distintivo y su asociación "
                                 "con la persona fabricante o prestadora del producto o servicio.", fraccion="II"),
                         R("87", "La publicidad de los productos o servicios en territorio nacional, durante los "
                                 "últimos tres años;", fraccion="I"),
                         R("87", "La evidencia de encuestas, investigaciones de mercado o estudios de reacciones de "
                                 "las personas consumidoras;", fraccion="II"),
                         R("87", "Los medios de difusión de la marca en México, incluyendo el posicionamiento en "
                                 "plataformas electrónicas de resultados indexados, en su caso, y", fraccion="III"),
                         R("87", "Los demás que estime pertinentes.", fraccion="IV"),
                         L("333", "para los efectos de esta Ley, se otorgará valor probatorio a las facturas "
                                  "expedidas y a los inventarios elaborados por la persona titular o la persona "
                                  "licenciataria, que estén relacionados con los hechos objeto de prueba.",
                           parrafo="segundo")],
             documentos=["Pruebas del uso de tu marca: publicidad de los últimos tres años, métricas de difusión en "
                         "internet, facturas de venta y, si los tienes, estudios o encuestas (art. 87 del Reglamento)"],
             plantilla=("En atención al impedimento legal citado por ese H. Instituto con fundamento en el artículo "
                        "173, fracción IV, " + LEY_TXT + ", manifiesto bajo protesta de decir verdad que resulta "
                        "aplicable el supuesto de excepción previsto en el antepenúltimo párrafo del artículo 173 "
                        + LEY_TXT + ", en correlación con los artículos 86 y 87 " + REG_TXT + ".\n\n"
                        "{{si distintividad_senalada=si}}El carácter distintivo adquirido se señaló expresamente en la "
                        "solicitud de registro, en términos del artículo 105, fracción IV, " + REG_TXT + ".\n\n"
                        "Derivado del uso constante, prolongado y exclusivo que he efectuado del signo en el comercio "
                        "dentro del territorio nacional durante [[tiempo_uso]], conforme a las prácticas comerciales "
                        "del sector, la marca ha adquirido carácter distintivo (secondary meaning). El público "
                        "consumidor no percibe el signo como una mera indicación descriptiva, sino que identifica "
                        "directamente los productos y los asocia de manera inequívoca con su origen empresarial.\n\n"
                        "Para acreditar ambos extremos del artículo 86 " + REG_TXT + ", exhibo, conforme al artículo "
                        "87 " + REG_TXT + " y al artículo 333, párrafo segundo, " + LEY_TXT + ", las siguientes pruebas: "
                        "[[pruebas_uso]]."),
             huecos=[H("tiempo_uso", "¿Desde hace cuánto usas tu marca en México? (por ejemplo: más de cinco años)",
                       ejemplo="más de cinco años"),
                     H("pruebas_uso", "¿Qué pruebas tienes de que la gente reconoce tu marca?",
                       ayuda="Publicidad de los últimos tres años, métricas en redes o buscadores, facturas (CFDI) "
                             "donde aparezca la marca y, si las tienes, encuestas o estudios de mercado.",
                       ejemplo="(i) pautas e inversión en publicidad impresa y redes sociales en México durante los "
                               "últimos tres años; (ii) métricas de difusión y posicionamiento indexado en plataformas "
                               "digitales en territorio nacional, y (iii) muestreo representativo de facturas de "
                               "venta (CFDI) emitidas de forma continua durante los últimos cinco años, donde consta "
                               "expresamente la marca aplicada a los productos solicitados",
                       tipo="texto_largo"),
                     HC("uso_exclusivo", "¿Sólo tú (o quien tiene tu permiso) ha usado esa marca en México para esos "
                        "productos o servicios?",
                        impide="El escrito afirma un uso exclusivo porque la ley pide acreditarlo (art. 86, fracción I, "
                               "del Reglamento). Si otros también la usan, revisa esta opción con un abogado."),
                     HO("distintividad_senalada", "¿En tu solicitud dijiste que tu marca ya era reconocida por su uso?",
                        O("si", "Sí, lo señalé", fundamento=[R105_IV]),
                        O("no", "No, o no me acuerdo",
                          alerta="El Reglamento pide decir desde la solicitud que la marca ya era reconocida por su uso, "
                                 "con pruebas (art. 105, fracción IV, del Reglamento). Todavía puedes argumentarlo, pero el IMPI podría objetarlo: revísalo con un "
                                 "abogado."))],
             pruebas=["DOCUMENTALES. Consistentes en [[pruebas_uso]], que se acompañan al presente."] + PRUEBAS_EXP[1:],
             semaforo="amarillo", regla_semaforo="Requiere pruebas: conviene asesoría.")],
    en_ejemplos=True))

# 5 · Impedimento absoluto distinto de la fr. IV -------------------------------------------
REQS.append(Requerimiento(
    id="impedimento_absoluto_otro",
    nombre_claro="El IMPI dice que tu marca no se puede registrar por otra razón de la ley",
    nombre_tecnico="Impedimento absoluto distinto del signo descriptivo (art. 173 de la Ley)",
    momento="Examen de fondo.",
    que_te_piden=("El IMPI dice que tu marca cae en una prohibición de la ley (impedimento absoluto). Por ejemplo: "
                  "es un nombre de uso común, engaña al público o imita un emblema."),
    fundamento=[L("173", "No serán registrables como marca:"),
                L("173", "Los nombres técnicos o de uso común de los productos o servicios que pretenden "
                         "distinguirse con la marca, así como aquellas palabras, denominaciones, frases, o elementos "
                         "figurativos que, en el lenguaje corriente o en las prácticas comerciales, se hayan convertido "
                         "en elementos usuales o genéricos de los mismos;", fraccion="I"),
                L("173", "Los signos, frases, elementos de imagen, oraciones, avisos o nombres comerciales, "
                         "susceptibles de engañar al público o inducir a error.", fraccion="XV"),
                L225_COMUNICA],
    plazo=PLAZO_225,
    consecuencia=CONSEC_ABANDONO + " Si contestas y el IMPI no te da la razón, puede negar el registro.",
    consecuencia_fundamento=[L225_ABANDONO, L230_NIEGA],
    frases=["uso comun", "generic", "enganar al publico", "inducir a error", "mala fe", "fraccion i bis",
            "fraccion xv del articulo 173", "articulo 173, fraccion xv,", "notoriamente conocida", "famosa"],
    semaforo=Semaforo(color="rojo", regla="Son prohibiciones difíciles de superar y cada una tiene su propia "
                                          "defensa. Busca abogado ya."),
    rutas=[Ruta(id="manifestar_con_abogado",
                nombre="Contestar con ayuda de un abogado",
                explicacion="Tu abogado redacta los argumentos. Aquí sólo dejamos el escrito listo para completar.",
                fundamento=[L225_COMUNICA],
                plantilla=("En relación con el impedimento señalado en el oficio que se contesta, con fundamento en el "
                           "artículo 225 " + LEY_TXT + ", manifiesto lo siguiente: [[manifestacion_libre]]."),
                huecos=[H("manifestacion_libre", "Escribe (o pide a tu abogado) los argumentos de tu respuesta.",
                          ejemplo="(argumentos preparados con asesoría)", tipo="texto_largo")])]))

# 6 · Oposición de un tercero -------------------------------------------------------------
REQS.append(Requerimiento(
    id="oposicion",
    nombre_claro="Otra persona se opuso a que registres tu marca",
    nombre_tecnico="Oposición a la solicitud de registro (arts. 222, 224 y 225 de la Ley)",
    momento="Durante el mes siguiente a la publicación de tu solicitud en la Gaceta; se te comunica con el examen.",
    que_te_piden=("Alguien presentó una oposición contra tu solicitud. Puedes responder sus argumentos y presentar "
                  "pruebas. La oposición no decide sola: el IMPI hace su propio examen."),
    fundamento=[L("221", "para que cualquier persona que tenga interés, se oponga a la solicitud de registro o "
                         "publicación por considerar que ésta incurre en los supuestos previstos en los artículos 12 "
                         "y 173 de esta Ley."),
                L("224", "La oposición al registro o publicación solicitado no prejuzgará sobre el resultado del "
                         "examen de fondo que realice el Instituto sobre la solicitud."),
                L225_COMUNICA, R116],
    plazo=PLAZO_225,
    consecuencia=CONSEC_ABANDONO,
    consecuencia_fundamento=[L225_ABANDONO],
    frases=["oposicion presentada", "se presento oposicion", "escrito de oposicion", "persona oponente",
            "se ha recibido oposicion", "promovio oposicion"],
    semaforo=Semaforo(color="rojo", regla="Hay otra parte que defiende sus derechos. Busca abogado ya."),
    rutas=[Ruta(id="contestar_oposicion",
                nombre="Responder a la oposición",
                explicacion="Respondes los argumentos de quien se opuso y ofreces tus pruebas.",
                fundamento=[L225_COMUNICA,
                            L("222", "Para el trámite de la oposición se admitirán toda clase de pruebas con "
                                     "excepción de la confesional y testimonial", parrafo="segundo"),
                            L("230", "El Instituto dictará la resolución que corresponda a las oposiciones recibidas, "
                                     "expresando los motivos y fundamentos legales de su resolución.",
                              parrafo="tercero")],
                plantilla=("En relación con la oposición presentada por [[nombre_oponente]] en contra de la presente "
                           "solicitud, con fundamento en el artículo 225, párrafo tercero, " + LEY_TXT + " y en el "
                           "artículo 116, párrafo segundo, " + REG_TXT + ", manifiesto lo que a mi derecho conviene en los siguientes términos: [[argumentos_oposicion]].\n\n"
                           "La oposición no prejuzga sobre el resultado del examen de fondo que corresponde a ese "
                           "Instituto, en términos del artículo 224 " + LEY_TXT + ".\n\n"
                           "Asimismo, con fundamento en los artículos 222, párrafo segundo, y 225, párrafo tercero, "
                           + LEY_TXT + ", ofrezco las pruebas que se relacionan en el capítulo respectivo."),
                pruebas=["{{si tiene_pruebas_oposicion=si}}DOCUMENTALES. Consistentes en [[pruebas_oposicion]], "
                         "que se acompañan al presente."] + PRUEBAS_EXP,
                huecos=[H("nombre_oponente", "¿Quién presentó la oposición?", ejemplo="Persona Oponente Ficticia"),
                        H("argumentos_oposicion", "¿Qué respondes a sus argumentos?",
                          ejemplo="(argumentos preparados con asesoría)", tipo="texto_largo"),
                        HO("tiene_pruebas_oposicion", "¿Vas a entregar pruebas propias?",
                           O("si", "Sí", documentos=["Las pruebas que ofreces contra la oposición"]),
                           O("no", "No, sólo lo que ya está en el expediente"),
                           ayuda="No se admiten testimonios ni confesiones, salvo que estén en un documento (art. 222 de "
                                 "la Ley)."),
                        H("pruebas_oposicion", "¿Qué pruebas ofreces?",
                          ejemplo="las pruebas documentales preparadas con asesoría", tipo="texto_largo",
                          si={"tiene_pruebas_oposicion": ["si"]})])]))

# 7 · Falta de pago ------------------------------------------------------------------------
REQS.append(Requerimiento(
    id="falta_pago",
    nombre_claro="Te pidieron el comprobante de pago",
    nombre_tecnico="Requerimiento de pago de tarifa (art. 16 de la Ley; art. 11, fracción VII, del Reglamento)",
    momento="Al recibir tu solicitud o una promoción sin el pago.",
    que_te_piden="Falta el comprobante de pago de la tarifa. Debes presentarlo. Este plazo es muy corto: cinco días hábiles.",
    fundamento=[L("16", "Ante la falta de pago de las tarifas que correspondan el Instituto requerirá a la persona "
                        "solicitante, por única ocasión, para que exhiba el comprobante respectivo en un plazo de "
                        "cinco días."),
                R("11", "el Instituto requerirá a la persona solicitante, por única ocasión, que exhiba los "
                        "comprobantes de pago respectivos en un plazo de cinco días hábiles, contado a partir del día "
                        "hábil siguiente al que surta efectos la notificación del acto administrativo en el que se le "
                        "requiera que exhiba el pago.", fraccion="VII")],
    plazo=Plazo(dias_habiles=5, desde="El día hábil siguiente a que surte efectos la notificación.",
                admite_adicional=False,
                fundamento=[R("11", "el Instituto requerirá a la persona solicitante, por única ocasión, que exhiba "
                                    "los comprobantes de pago respectivos en un plazo de cinco días hábiles",
                              fraccion="VII"),
                            L("21", "En los plazos fijados por esta Ley en días, se computarán únicamente los hábiles.")]),
    consecuencia="Si no lo presentas a tiempo, tu solicitud o tu escrito se desecha (no se tramita).",
    consecuencia_fundamento=[L("16", "En caso de no cumplir con el requerimiento dentro del plazo señalado, la "
                                     "solicitud o promoción será desechada de plano.")],
    documentos=["Comprobante de pago de la tarifa vigente del IMPI"],
    frases=["falta de pago", "no se acompano el pago", "no acompano el comprobante de pago",
            "omitio … el pago", "no exhibio el comprobante de pago", "no se ha cubierto el pago"],
    semaforo=Semaforo(color="verde", regla="Sólo debes pagar y anexar el comprobante."),
    rutas=[Ruta(id="exhibir_pago",
                nombre="Anexar el comprobante de pago",
                explicacion="Paga la tarifa vigente del IMPI y anexa el comprobante a tu escrito.",
                fundamento=[R("11", "Presentar el comprobante de pago de la tarifa correspondiente.", fraccion="VII")],
                documentos=["Comprobante de pago de la tarifa vigente del IMPI"],
                plantilla=("En atención al requerimiento de pago, con fundamento en el artículo 16 " + LEY_TXT + " y "
                           "en el artículo 11, fracción VII, " + REG_TXT + ", exhibo el comprobante de pago de la "
                           "tarifa correspondiente, con número de referencia [[referencia_pago]]."),
                huecos=[H("referencia_pago", "¿Qué número de referencia o folio trae tu comprobante de pago?",
                          ejemplo="REF-FICTICIA-000123")])]))

# 8 · Personalidad del representante -------------------------------------------------------
REQS.append(Requerimiento(
    id="personalidad",
    nombre_claro="Te pidieron demostrar que quien firma puede actuar por el solicitante",
    nombre_tecnico="Requerimiento de acreditación de personalidad (art. 27 de la Ley; art. 11, fracción X, del Reglamento)",
    momento="En el examen de forma, si actúas por medio de un representante.",
    que_te_piden=("Quien firmó por ti debe probar que te representa (acreditar personalidad). Se hace con una carta "
                  "poder u otro documento."),
    fundamento=[L("27", "Cuando las solicitudes o promociones se presenten por conducto de la persona representante "
                        "legal, ésta deberá acreditar su personalidad:"),
                R("11", "Presentar los documentos que acrediten el carácter de persona representante legal o "
                        "apoderada, según corresponda", fraccion="X"),
                R11_FINAL],
    plazo=PLAZO_225,
    consecuencia=CONSEC_FORMA,
    consecuencia_fundamento=[L225_ABANDONO, R11_DESECHA],
    documentos=[],
    frases=["acredite su personalidad", "acreditar la personalidad", "acreditamiento de personalidad",
            "carta poder", "facultades … representante"],
    semaforo=Semaforo(color="verde", regla="Es un documento que tú y tu representante pueden firmar."),
    rutas=[Ruta(id="carta_poder",
                nombre="Anexar una carta poder",
                explicacion="Firma una carta poder simple ante dos testigos, a favor de quien te representa, y anéxala.",
                fundamento=[L27_TESTIGOS],
                documentos=["Carta poder simple con nombre y firma de dos testigos"],
                plantilla=("{{si tipo_mandante=fisica}}En atención al requerimiento para acreditar la personalidad de "
                           "quien actúa en representación de la persona solicitante, con fundamento en el artículo 27, "
                           "fracción I, " + LEY_TXT + ", exhibo carta poder simple otorgada por [[nombre_promovente]] a "
                           "favor de [[nombre_representante]], suscrita ante dos personas testigos.\n\n"
                           "{{si tipo_mandante=moral}}En atención al requerimiento para acreditar la personalidad de "
                           "quien actúa en representación de la persona solicitante, con fundamento en el artículo 27, "
                           "fracción II, " + LEY_TXT + ", exhibo carta poder simple otorgada por [[nombre_promovente]], por "
                           "conducto de [[otorgante_poder]], a favor de [[nombre_representante]], suscrita ante dos "
                           "personas testigos, en la que se manifiesta que quien la otorga cuenta con facultades para "
                           "ello y se cita el instrumento en el que constan: [[instrumento_facultades]]."),
                huecos=[HO("tipo_mandante", "¿Quién solicitó la marca?",
                           O("fisica", "Una persona", fundamento=[L27_I]),
                           O("moral", "Una empresa u otra persona moral", fundamento=[L27_II])),
                        H("nombre_representante", "¿Quién recibe el poder (el representante)?",
                          ejemplo="Persona Representante Ficticia"),
                        H("otorgante_poder", "¿Quién firma la carta poder a nombre de la empresa?",
                          ejemplo="Persona Administradora Ficticia", si={"tipo_mandante": ["moral"]}),
                        H("instrumento_facultades", "¿En qué escritura constan sus facultades?",
                          ejemplo="la escritura pública ficticia número 000, otorgada ante la Notaría 00 de Ciudad Ejemplo",
                          ayuda="La carta poder también debe citarla (art. 27, fracción II, de la Ley).",
                          si={"tipo_mandante": ["moral"]}),
                        HC("poder_firmado", "¿La carta poder ya está firmada, con nombre y firma de dos testigos?",
                           impide="Falta la carta poder con nombre y firma de dos testigos (art. 27 de la Ley).")])]))

# 9 · Prioridad ----------------------------------------------------------------------------
REQS.append(Requerimiento(
    id="prioridad",
    nombre_claro="Te pidieron datos de la solicitud que hiciste antes en otro país",
    nombre_tecnico="Requerimiento sobre la prioridad reclamada (arts. 218 y 219 de la Ley; art. 111 del Reglamento)",
    momento="Examen de forma, si reclamaste prioridad extranjera.",
    que_te_piden=("Pediste que se respete la fecha de una solicitud que hiciste antes en otro país (prioridad). "
                  "Faltan o no cuadran datos de esa solicitud."),
    fundamento=[L("218", "dentro de los seis meses siguientes de haberlo hecho en otros países, podrá reconocerse como "
                         "fecha de prioridad la de presentación de la solicitud en que lo fue primero."),
                L("219", "Que al solicitar el registro se reclame la prioridad y se haga constar el país de origen y la "
                         "fecha de presentación de la solicitud en ese país", fraccion="I"),
                R("111", "Señalar el país de origen, el número de la solicitud de registro y la fecha de presentación "
                         "de la solicitud en el país de origen, cuya fecha de presentación se reclame como fecha de "
                         "prioridad", fraccion="I"),
                R("111", "Exhibir el comprobante de pago de la tarifa correspondiente.", fraccion="II"),
                L225_COMUNICA],
    plazo=PLAZO_225,
    consecuencia=CONSEC_ABANDONO,
    consecuencia_fundamento=[L225_ABANDONO],
    documentos=[],
    frases=["prioridad reclamada", "fecha de prioridad", "derecho de prioridad", "pais de origen"],
    semaforo=Semaforo(color="amarillo", regla="Involucra plazos de tratados y otra oficina extranjera: conviene asesoría."),
    rutas=[Ruta(id="datos_prioridad",
                nombre="Dar los datos de la solicitud extranjera",
                explicacion="Indica el país, el número y la fecha de tu primera solicitud en el extranjero.",
                fundamento=[R("111", "Señalar el país de origen, el número de la solicitud de registro y la fecha de "
                                     "presentación de la solicitud en el país de origen, cuya fecha de presentación se "
                                     "reclame como fecha de prioridad", fraccion="I")],
                plantilla=("En atención al requerimiento relativo a la prioridad reclamada, con fundamento en los "
                           "artículos 218 y 219 " + LEY_TXT + " y en el artículo 111 " + REG_TXT + ", señalo como país "
                           "de origen [[pais_prioridad]], como número de la solicitud [[numero_prioridad]] y como fecha "
                           "de presentación en el país de origen [[fecha_prioridad]]. Dicha prioridad se reclamó al "
                           "solicitar el registro, en términos del artículo 219, fracción I, " + LEY_TXT + "."),
                huecos=[H("pais_prioridad", "¿En qué país presentaste primero?", ejemplo="País Ejemplo"),
                        H("numero_prioridad", "¿Qué número tenía esa solicitud?", ejemplo="EX-000000"),
                        H("fecha_prioridad", "¿Qué día la presentaste? (escríbela como 5 de marzo de 2026)",
                          ejemplo="5 de marzo de 2026", tipo="fecha"),
                        HC("prioridad_reclamada", "¿Pediste esa prioridad desde que presentaste tu solicitud en México?",
                           impide="La prioridad se reclama al solicitar el registro (art. 219, fracción I, de la Ley y art. "
                                  "111 del Reglamento). Si no la pediste entonces, consulta a un abogado.")])]))

# 10 · Alegatos ----------------------------------------------------------------------------
REQS.append(Requerimiento(
    id="alegatos_229",
    nombre_claro="Puedes dar tus últimos argumentos antes de que el IMPI decida",
    nombre_tecnico="Puesta a disposición para alegatos (art. 229 de la Ley)",
    momento="Al terminar el plazo de dos meses y desahogadas las pruebas, antes de la resolución.",
    que_te_piden=("No es obligatorio. El IMPI te avisa que puedes presentar tus argumentos finales (alegatos). "
                  "El plazo es de cinco días hábiles."),
    fundamento=[L("229", "las actuaciones se pondrán a disposición de la persona solicitante y de las personas que "
                         "hubieren presentado oposiciones para que, en su caso, formulen alegatos en un plazo de cinco "
                         "días, los cuales serán tomados en cuenta por el Instituto.")],
    plazo=Plazo(dias_habiles=5, desde="El día hábil siguiente a que surte efectos la notificación.",
                admite_adicional=False,
                fundamento=[L("229", "formulen alegatos en un plazo de cinco días"),
                            L("21", "En los plazos fijados por esta Ley en días, se computarán únicamente los hábiles.")]),
    consecuencia="Si no presentas alegatos, el IMPI decide con lo que ya tiene.",
    consecuencia_fundamento=[L("229", "Transcurrido dicho plazo se procederá sin mayor trámite a dictar la resolución "
                                      "que corresponda")],
    frases=["formule alegatos", "formulen alegatos", "formular alegatos", "periodo de alegatos", "plazo para alegatos"],
    semaforo=Semaforo(color="amarillo", regla="Los alegatos resumen tu defensa: conviene asesoría."),
    rutas=[Ruta(id="formular_alegatos",
                nombre="Presentar tus alegatos",
                explicacion="Resume por qué el IMPI debe registrar tu marca.",
                fundamento=[L("229", "formulen alegatos en un plazo de cinco días")],
                plantilla=("Con fundamento en el artículo 229 " + LEY_TXT + ", formulo los siguientes alegatos: "
                           "[[alegatos]]."),
                huecos=[H("alegatos", "¿Qué argumentos finales quieres que el IMPI tome en cuenta?",
                          ejemplo="(resumen de argumentos)", tipo="texto_largo")])]))

# 11 · Aviso de suspensión (no pide respuesta) ---------------------------------------------
REQS.append(Requerimiento(
    id="aviso_suspension_228",
    nombre_claro="Te avisan que tu trámite quedó en pausa",
    nombre_tecnico="Suspensión del trámite (art. 228 de la Ley)",
    momento="Cuando la marca que te impide registrar está en un juicio de nulidad, caducidad o cancelación.",
    que_te_piden="No te piden nada por ahora. Tu trámite queda en pausa hasta que se resuelva el otro juicio.",
    pide_respuesta=False,
    fundamento=[L("228", "El Instituto suspenderá el trámite de una solicitud de registro o publicación, en los "
                         "siguientes casos:")],
    consecuencia="Ninguna por ahora. Revisa tu expediente para saber cuándo se reanuda.",
    frases=["se suspende el tramite", "suspension del tramite", "queda suspendid"],
    semaforo=Semaforo(color="amarillo", regla="Depende de otro juicio: conviene asesoría para darle seguimiento.")))

# 12 · Examen figurativo (no pide respuesta) -------------------------------------------------
REQS.append(Requerimiento(
    id="resultado_examen_figurativo",
    nombre_claro="Te informan cómo clasificaron el dibujo de tu marca",
    nombre_tecnico="Resultado de la clasificación de elementos figurativos",
    momento="Durante el examen, si tu marca tiene diseño.",
    que_te_piden="No te piden nada. Es un aviso informativo sobre cómo se clasificó el diseño de tu marca.",
    pide_respuesta=False,
    sin_fundamento_localizado=["No localicé en la Ley ni en el Reglamento una disposición sobre este aviso."],
    consecuencia="Ninguna.",
    frases=["elementos figurativos … clasificacion", "clasificacion de viena", "codificacion de elementos figurativos"],
    semaforo=Semaforo(color="verde", regla="No pide respuesta."),
    dudoso="Sin fundamento localizado en fuentes/."))

# ------------------------------------------------------------------ fundamentos generales
GENERALES = {
    "computo_meses": [L("21", "Tratándose de términos referidos a meses o años, el cómputo se hará de fecha a fecha, "
                              "considerando incluso los días inhábiles."),
                      R("7", "se entenderá que el plazo concluye el mismo número de día del mes o año de calendario que "
                             "corresponda.")],
    "computo_dias": [L("21", "En los plazos fijados por esta Ley en días, se computarán únicamente los hábiles.")],
    "inicio": [L("21", "Los plazos comenzarán a correr a partir del día hábil siguiente al que surta efectos la "
                       "notificación respectiva."),
               R("28", "Con independencia de la forma en que se practique la notificación, los plazos comenzarán a "
                       "correr el día hábil siguiente al que ésta surta efectos.")],
    "ajuste": [R("7", "Los plazos que se fijen por mes o por año, cuando no exista el mismo número de día en el mes "
                      "de calendario correspondiente, concluirán el primer día hábil del siguiente mes de calendario."),
               R("7", "Si un plazo fijado en meses o años expira en un día inhábil, ese plazo expirará el primer día "
                      "hábil siguiente.")],
    "adicional": [L226_ADICIONAL, L226_DESDE, R8,
                  R("8", "Los plazos adicionales señalados en el párrafo que antecede serán improrrogables.")],
    "surtimiento_gaceta": [R("25", "Las notificaciones efectuadas a través de la Gaceta surtirán efectos en la fecha "
                                   "que en la propia Gaceta lo indique o, en caso de no indicarse, al día hábil "
                                   "siguiente de aquél en que ésta se ponga en circulación")],
    "surtimiento_electronica": [R("26", "Las notificaciones efectuadas a través de medios electrónicos surtirán "
                                        "efectos el mismo día en que la persona usuaria se notifique a través del "
                                        "servicio electrónico del Instituto que corresponda."),
                                R("26", "la notificación se tendrá por hecha el día hábil siguiente a los días quince "
                                        "y último de cada mes.")],
    "surtimiento_personal": [R("27", "Las notificaciones realizadas por correo certificado con acuse de recibo o "
                                     "servicios de mensajería especializada, así como las efectuadas de manera "
                                     "personal surtirán efectos el día en que éstas se practiquen.")],
    "inhabiles": [R("9", "La persona Titular de la Dirección General del Instituto dará a conocer mediante Acuerdo "
                         "los días que se considerarán como inhábiles")],
    "transitorio_2026": [L("Segundo transitorio (DOF 03-04-2026)",
                           "Los asuntos que se encuentren pendientes de resolución a la entrada en vigor del presente "
                           "Decreto se concluirán conforme a las disposiciones vigentes al momento de su inicio.",
                           pagina=116)],
    "transitorio_reglamento": [
        R("Primer transitorio (DOF 28-04-2026)", "El presente Decreto entrará en vigor a los sesenta días hábiles "
          "siguientes al de su publicación en el Diario Oficial de la Federación."),
        R("Tercer transitorio (DOF 28-04-2026)", "Los asuntos que estuvieren en trámite al entrar en vigor este "
          "Reglamento, se regirán y substanciarán hasta su conclusión conforme a las disposiciones vigentes al momento "
          "de su presentación.")],
    "nuevo_tramite": [L227,
                      R("117", "se entenderá que la representación de la marca solicitada ha sido modificada y se "
                               "considerará como un nuevo trámite cuando se modifique la proporción, diseño, color, "
                               "disposición o adicione cualquier otro elemento que no coincida con el originalmente "
                               "presentado en la solicitud inicial.")],
}

FUERA = [
    FueraDeAlcance(tema="Declaración de uso (a los tres años del registro)",
                   nota="Obligación posterior al registro. Fuera de alcance hoy.",
                   fundamento=[L("233", "La declaración se presentará ante el Instituto durante los tres meses "
                                        "posteriores, contados a partir de que se cumpla el tercer año de haberse "
                                        "otorgado el registro.")]),
    FueraDeAlcance(tema="Renovación del registro (cada diez años)",
                   nota="Obligación posterior al registro. Fuera de alcance hoy.",
                   fundamento=[L("178", "El registro de marca tendrá una vigencia de diez años contados a partir de la "
                                        "fecha de su otorgamiento y podrá renovarse por períodos de la misma duración."),
                               L("237", "La renovación del registro de una marca deberá solicitarse por la persona "
                                        "titular, dentro de los seis meses anteriores al vencimiento de su vigencia.")]),
    FueraDeAlcance(tema="Medios de defensa contra una negativa de registro",
                   nota=("La negativa se comunica por escrito con sus motivos. Los medios de defensa (recurso o juicio) "
                         "no están en la Ley ni en el Reglamento de fuentes/: sin fundamento localizado. Fuera de "
                         "alcance hoy."),
                   fundamento=[L230_NIEGA]),
    FueraDeAlcance(tema="Requerimientos a la persona que se opone (oponente)",
                   nota="Se dirigen al oponente, no al solicitante. Fuera de alcance hoy.",
                   fundamento=[R("113", "Si la oposición presentada o las promociones derivadas de ésta, no cumplieren "
                                        "con los requisitos previstos en la Ley y este Reglamento, el Instituto "
                                        "requerirá por única ocasión a la persona oponente")]),
]

DUDAS = [
    ("RESUELTA (Daniel, 11-dic): en los requerimientos de forma, si no se contesta, la solicitud se tiene por "
     "abandonada (arts. 225 y 226 de la Ley) y se desecha de plano (art. 11 del Reglamento). Aplicado."),
    ("RESUELTA (Daniel, 11-dic): sí se pueden limitar productos para superar una anterioridad. Se agregó la ruta "
     "limitar_productos, fundada en el art. 227 de la Ley (sólo prohíbe aumentar, sustituir o cambiar); no hay "
     "artículo que regule expresamente la limitación durante el trámite."),
    ("Notificación electrónica no consultada (art. 26 del Reglamento): si no abres tu buzón del IMPI, la ley da por "
     "notificado el oficio en una fecha de corte (el 15 o el último día del mes). El motor usa esa fecha, la recorre "
     "al día hábil siguiente si es inhábil, y de ahí corre el plazo. Pendiente de confirmar por Daniel."),
    "VALIDADA (Daniel, 11-dic): semáforos verde forma/pago/personalidad; amarillo anterioridad, descriptivo, "
    "prioridad, alegatos; rojo oposición, impedimento absoluto distinto del descriptivo, suspensión por litigio y "
    "todo lo no reconocido.",
    ("VALIDADA (Daniel, 11-dic): los cinco días de los arts. 16 y 229 de la Ley se computan como hábiles (art. 21 "
     "de la Ley; el art. 11 fr. VII del Reglamento lo dice expresamente para el pago)."),
]


def a_markdown(cat: Catalogo) -> str:
    md = [f"# Catálogo de requerimientos del IMPI (marcas) — v{cat.version}",
          "", f"Estado de validación: **{cat.estado_validacion}**", "",
          "Páginas = página del PDF en fuentes/ (base 1). Todas las citas se comprueban literal en tests/test_citas.py.", ""]
    orden = sorted(cat.requerimientos, key=lambda r: (not r.en_ejemplos, not (r.dudoso or r.sin_fundamento_localizado)))
    md += ["| # | id | Nombre claro | Técnico | Plazo | Semáforo | Ejemplos | Validado |", "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(orden, 1):
        plazo = (f"{r.plazo.meses} meses" if r.plazo and r.plazo.meses else
                 f"{r.plazo.dias_habiles} días hábiles" if r.plazo else "—")
        if r.plazo and r.plazo.admite_adicional:
            plazo += ""  # el plazo es de 2 meses; el adicional (art. 226) se muestra aparte, en la app
        md.append(f"| {i} | `{r.id}` | {r.nombre_claro} | {r.nombre_tecnico} | {plazo} | {r.semaforo.color} | "
                  f"{'sí' if r.en_ejemplos else ''} | {'sí' if r.validado else 'pendiente'} |")
    for r in orden:
        md += ["", f"## `{r.id}` — {r.nombre_tecnico}", "",
               f"- **En claro:** {r.que_te_piden}", f"- **Momento:** {r.momento}",
               f"- **Pide respuesta:** {'sí' if r.pide_respuesta else 'no'}",
               f"- **Consecuencia:** {r.consecuencia}",
               f"- **Semáforo:** {r.semaforo.color} — {r.semaforo.regla}",
               f"- **Frases que lo reconocen:** {', '.join('`' + f + '`' for f in r.frases)}"]
        if r.plazo:
            md.append(f"- **Plazo:** {r.plazo.meses or r.plazo.dias_habiles} "
                      f"{'meses' if r.plazo.meses else 'días hábiles'}; desde: {r.plazo.desde}; "
                      f"plazo adicional: {'sí (2 meses, con pago de tarifa vigente)' if r.plazo.admite_adicional else 'no'}")
        if r.documentos:
            md.append(f"- **Documentos o pagos:** {'; '.join(r.documentos)}")
        if r.dudoso or r.sin_fundamento_localizado:
            md.append(f"- **⚠ Dudoso / sin fundamento localizado:** {r.dudoso or ''} {' '.join(r.sin_fundamento_localizado)}")
        md.append("- **Fundamento:**")
        for c in r.fundamento + (r.plazo.fundamento + r.plazo.fundamento_adicional if r.plazo else []) + r.consecuencia_fundamento:
            md.append(f"  - {c.referencia()}: “{c.texto}”")
        for ru in r.rutas:
            md += ["", f"### Ruta `{ru.id}` — {ru.nombre}" + (f" (semáforo {ru.semaforo})" if ru.semaforo else ""),
                   "", ru.explicacion, ""]
            for c in ru.fundamento:
                md.append(f"- {c.referencia()}: “{c.texto}”")
            md += ["", "**Párrafo-plantilla:**", ""] + ["> " + p for p in ru.plantilla.split("\n\n")]
            md += ["", "**Preguntas:**"] + [f"- `[[{h.id}]]` — {h.pregunta}"
                                                    + ("" if not h.opciones else " Opciones: "
                                                       + "; ".join(f"«{o.etiqueta}»" + (" (impide firmar)" if o.impide else "")
                                                                   for o in h.opciones))
                                                    for h in ru.huecos]
    md += ["", "## Fundamentos generales (plazos, notificaciones, transitorio)", ""]
    for k, v in cat.fundamentos_generales.items():
        for c in v:
            md.append(f"- **{k}** — {c.referencia()}: “{c.texto}”")
    md += ["", "## Fuera de alcance hoy", ""]
    for f in cat.fuera_de_alcance:
        md.append(f"- **{f.tema}.** {f.nota} " + " ".join(f"({c.referencia()})" for c in f.fundamento))
    md += ["", "## Dudas para validar", ""] + [f"- {d}" for d in cat.dudas]
    return "\n".join(md) + "\n"


def main():
    validados = set()
    ruta_val = RAIZ / "catalogo" / "validacion.txt"
    if ruta_val.exists():
        validados = {x.strip() for x in ruta_val.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")}
    for r in REQS:
        r.validado = r.id in validados
    estado = ("validado por Daniel: " + ", ".join(sorted(validados))) if validados else "pendiente de validar por Daniel"
    cat = Catalogo(version="1.0", estado_validacion=estado, requerimientos=REQS,
                   fundamentos_generales=GENERALES, fuera_de_alcance=FUERA, dudas=DUDAS)
    exportar_json(cat, RAIZ / "catalogo" / "requerimientos.json")
    (RAIZ / "catalogo" / "requerimientos.md").write_text(a_markdown(cat), encoding="utf-8")
    print(f"{len(REQS)} requerimientos, {len(cat.citas())} citas -> catalogo/requerimientos.json y .md")


if __name__ == "__main__":
    main()
