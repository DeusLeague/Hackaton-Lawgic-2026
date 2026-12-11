# Catálogo de requerimientos del IMPI (marcas) — v1.0

Estado de validación: **validado por Daniel: anterioridad_173_xviii, forma_datos_solicitud, forma_productos_servicios, impedimento_descriptivo_173_iv**

Páginas = página del PDF en fuentes/ (base 1). Todas las citas se comprueban literal en tests/test_citas.py.

| # | id | Nombre claro | Técnico | Plazo | Semáforo | Ejemplos | Validado |
|---|---|---|---|---|---|---|---|
| 1 | `forma_productos_servicios` | Te pidieron aclarar qué productos o servicios cubre tu marca | Requerimiento de forma: precisión de productos o servicios | 2 meses | verde | sí | sí |
| 2 | `forma_datos_solicitud` | Te pidieron corregir o completar un dato de tu solicitud | Requerimiento de forma: datos o documentos de la solicitud | 2 meses | verde | sí | sí |
| 3 | `anterioridad_173_xviii` | Tu marca se parece a otra que ya está registrada o en trámite | Impedimento relativo: anterioridad (art. 173, fracción XVIII, de la Ley) | 2 meses | amarillo | sí | sí |
| 4 | `impedimento_descriptivo_173_iv` | El IMPI dice que tu marca sólo describe tu producto | Impedimento absoluto: signo descriptivo (art. 173, fracción IV, de la Ley) | 2 meses | amarillo | sí | sí |
| 5 | `resultado_examen_figurativo` | Te informan cómo clasificaron el dibujo de tu marca | Resultado de la clasificación de elementos figurativos | — | verde |  | pendiente |
| 6 | `impedimento_absoluto_otro` | El IMPI dice que tu marca no se puede registrar por otra razón de la ley | Impedimento absoluto distinto del signo descriptivo (art. 173 de la Ley) | 2 meses | rojo |  | pendiente |
| 7 | `oposicion` | Otra persona se opuso a que registres tu marca | Oposición a la solicitud de registro (arts. 222, 224 y 225 de la Ley) | 2 meses | rojo |  | pendiente |
| 8 | `falta_pago` | Te pidieron el comprobante de pago | Requerimiento de pago de tarifa (art. 16 de la Ley; art. 11, fracción VII, del Reglamento) | 5 días hábiles | verde |  | pendiente |
| 9 | `personalidad` | Te pidieron demostrar que quien firma puede actuar por el solicitante | Requerimiento de acreditación de personalidad (art. 27 de la Ley; art. 11, fracción X, del Reglamento) | 2 meses | verde |  | pendiente |
| 10 | `prioridad` | Te pidieron datos de la solicitud que hiciste antes en otro país | Requerimiento sobre la prioridad reclamada (arts. 218 y 219 de la Ley; art. 111 del Reglamento) | 2 meses | amarillo |  | pendiente |
| 11 | `alegatos_229` | Puedes dar tus últimos argumentos antes de que el IMPI decida | Puesta a disposición para alegatos (art. 229 de la Ley) | 5 días hábiles | amarillo |  | pendiente |
| 12 | `aviso_suspension_228` | Te avisan que tu trámite quedó en pausa | Suspensión del trámite (art. 228 de la Ley) | — | amarillo |  | pendiente |

## `forma_productos_servicios` — Requerimiento de forma: precisión de productos o servicios

- **En claro:** Te pidieron corregir datos (requerimiento de forma). Algunos productos o servicios de tu solicitud son muy generales. Debes nombrarlos de forma concreta, como en la lista oficial de Niza.
- **Momento:** Examen de forma, después del mes de publicación de la solicitud.
- **Pide respuesta:** sí
- **Consecuencia:** Si no contestas a tiempo, o contestas sólo una parte, tu solicitud se tiene por abandonada y se desecha de plano (se pierde el trámite).
- **Semáforo:** verde — Sólo aclaras o reduces tu lista, sin agregar ni cambiar productos. Si necesitas agregar o cambiar productos, es un nuevo trámite: pide asesoría.
- **Frases que lo reconocen:** `productos especificos`, `no son especificos`, `imprecis`, `lista alfabetica`, `clasificacion internacional … precis`, `terminos vagos`, `no permite identificar … productos`, `articulo 108 del reglamento`, `descripcion de los productos … no`
- **Plazo:** 2 meses; desde: El día hábil siguiente a que surte efectos la notificación del oficio.; plazo adicional: sí (2 meses, con pago de tarifa vigente)
- **Documentos o pagos:** Comprobante de pago de la tarifa por contestar el oficio
- **Fundamento:**
  - artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 115 del Reglamento (pág. 20): “consistirá en un examen de forma de la solicitud, en donde el Instituto analizará si ésta y la documentación exhibida cumplen con los requisitos legales y reglamentarios.”
  - artículo 214, fracción IV de la Ley (pág. 58): “Los productos o servicios específicos en los que se aplicará la marca;”
  - artículo 215 de la Ley (pág. 59): “A la solicitud de registro de marca deberá acompañarse el comprobante del pago de la tarifa correspondiente.”
  - artículo 11, fracción VII del Reglamento (pág. 3): “Presentar el comprobante de pago de la tarifa correspondiente.”
  - artículo 176 de la Ley (pág. 51): “Las marcas se registrarán en relación con productos o servicios específicos determinados conforme a la clasificación y reglas que establezca el Reglamento de esta Ley.”
  - artículo 108, fracción I del Reglamento (pág. 20): “Indicar los productos o servicios específicos pertenecientes a una misma clase”
  - artículo 108, fracción II del Reglamento (pág. 20): “Referirse a los productos o servicios con los nombres o denominaciones con que aparecen en la Lista Alfabética de la Clasificación Internacional Vigente, en la Lista Complementaria de Productos y Servicios publicadas en la Gaceta o utilizar descripciones análogas a las indicadas en la Lista Alfabética.”
  - artículo 225, párrafo cuarto de la Ley (pág. 60): “El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.”
  - artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
  - artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
  - artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
  - artículo 225, párrafo quinto de la Ley (pág. 60): “Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada su solicitud.”
  - artículo 11, párrafo penúltimo del Reglamento (pág. 4): “En caso de no cumplir con el requerimiento dentro del plazo señalado o efectuarlo de manera parcial, la solicitud o promoción será desechada de plano.”

### Ruta `precisar_productos` — Precisar tus productos o servicios

Escribe tu lista con nombres concretos de la lista de Niza. Sólo puedes aclarar o quitar. Si agregas o cambias productos, el IMPI lo trata como un trámite nuevo. Busca los nombres exactos en ClasNiza, la herramienta gratuita del IMPI: https://clasniza.impi.gob.mx/clases. Reúne los términos de la Clasificación de Niza y de la Lista Complementaria del IMPI. Tiene tres formas de buscar: «Buscador» (por palabra, por ejemplo «pan»), «Clases» (los términos de cada clase) y «Alfabética» (de la A a la Z). Copia el término tal como aparece. Ojo: el IMPI anuncia que ClasNiza deja de operar el 31 de diciembre de 2026; después, la búsqueda se hace en Marcanet 2.0 (https://marcanet2.impi.gob.mx).

- artículo 108, fracción I del Reglamento (pág. 20): “Indicar los productos o servicios específicos pertenecientes a una misma clase”
- artículo 108, fracción II del Reglamento (pág. 20): “Referirse a los productos o servicios con los nombres o denominaciones con que aparecen en la Lista Alfabética de la Clasificación Internacional Vigente, en la Lista Complementaria de Productos y Servicios publicadas en la Gaceta o utilizar descripciones análogas a las indicadas en la Lista Alfabética.”
- artículo 227, párrafo primero de la Ley (pág. 61): “Si la persona solicitante, a efecto de subsanar los requisitos, impedimentos o anterioridades, o de forma voluntaria modifica la marca; aumenta el número de productos o servicios para los que se solicita el registro; o sustituye o cambia el producto o servicio señalado en la solicitud inicial, ésta se sujetará a un nuevo trámite.”

**Párrafo-plantilla:**

> En atención al requerimiento formulado respecto de los productos señalados en la solicitud, con fundamento en el artículo 225 de la Ley Federal de Protección a la Propiedad Industrial y en el artículo 108 del Reglamento de la Ley Federal de Protección a la Propiedad Industrial, preciso que los productos para los que solicito el registro son los siguientes: [[descripcion_correcta_productos]].
> Manifiesto que esta precisión no aumenta el número de productos ni sustituye los señalados en la solicitud inicial, por lo que no implica un nuevo trámite en términos del artículo 227 de la Ley Federal de Protección a la Propiedad Industrial.

**Preguntas:**
- `[[descripcion_correcta_productos]]` — Escribe tus productos con nombres concretos, separados por punto y coma.
- `[[solo_precisa]]` — ¿Todo lo que escribiste ya estaba cubierto por la lista de tu solicitud? Opciones: «Sí, sólo aclaré o quité»; «No, agregué o cambié algo» (impide firmar)

## `forma_datos_solicitud` — Requerimiento de forma: datos o documentos de la solicitud

- **En claro:** Te pidieron corregir datos (requerimiento de forma). A tu solicitud le falta un dato o un documento, o alguno está mal. Debes darlo o corregirlo.
- **Momento:** Examen de forma, después del mes de publicación de la solicitud.
- **Pide respuesta:** sí
- **Consecuencia:** Si no contestas a tiempo, o contestas sólo una parte, tu solicitud se tiene por abandonada y se desecha de plano (se pierde el trámite).
- **Semáforo:** verde — Es un dato que tú conoces o un documento que tú tienes.
- **Frases que lo reconocen:** `ubicacion del establecimiento`, `domicilio del establecimiento`, `fecha de primer uso`, `traduccion`, `transliteracion`, `idioma distinto`, `caracteres estandar`, `representacion del signo … legible`, `datos de la persona solicitante`, `traduccion del signo`, `transliteracion`
- **Plazo:** 2 meses; desde: El día hábil siguiente a que surte efectos la notificación del oficio.; plazo adicional: sí (2 meses, con pago de tarifa vigente)
- **Fundamento:**
  - artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 115 del Reglamento (pág. 20): “consistirá en un examen de forma de la solicitud, en donde el Instituto analizará si ésta y la documentación exhibida cumplen con los requisitos legales y reglamentarios.”
  - artículo 11, párrafo penúltimo del Reglamento (pág. 4): “Cuando una solicitud o promoción no cumpla con cualquiera de las fracciones II, III, IV, V, VI, VIII, IX, X y XI de este artículo, el Instituto requerirá a la persona solicitante para que subsane la omisión en que incurrió o haga las aclaraciones que correspondan, dentro de un plazo de dos meses, contados a partir del día hábil siguiente al que surta efectos la notificación.”
  - artículo 214, fracción VII de la Ley (pág. 58): “La ubicación de uno o más establecimientos o negociaciones relacionados con la marca, siempre y cuando, se haya señalado fecha de primer uso;”
  - artículo 225, párrafo cuarto de la Ley (pág. 60): “El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.”
  - artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
  - artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
  - artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
  - artículo 225, párrafo quinto de la Ley (pág. 60): “Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada su solicitud.”
  - artículo 11, párrafo penúltimo del Reglamento (pág. 4): “En caso de no cumplir con el requerimiento dentro del plazo señalado o efectuarlo de manera parcial, la solicitud o promoción será desechada de plano.”

### Ruta `subsanar_dato` — Dar o corregir el dato que te piden

Escribe el dato correcto, tal como te lo piden. Si te piden un documento, anéxalo.

- artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”

**Párrafo-plantilla:**

> {{si forma_entrega=dato}}En atención al requerimiento de forma contenido en el oficio que se contesta, con fundamento en el artículo 225 de la Ley Federal de Protección a la Propiedad Industrial y en [[que_te_pidieron]], subsano la omisión señalada en los siguientes términos: [[dato_corregido]].
> {{si forma_entrega=documento}}En atención al requerimiento de forma contenido en el oficio que se contesta, con fundamento en el artículo 225 de la Ley Federal de Protección a la Propiedad Industrial y en [[que_te_pidieron]], subsano la omisión señalada mediante la exhibición del siguiente documento, que acompaño al presente: [[documento_entregado]].
> {{si forma_entrega=ambos}}En atención al requerimiento de forma contenido en el oficio que se contesta, con fundamento en el artículo 225 de la Ley Federal de Protección a la Propiedad Industrial y en [[que_te_pidieron]], subsano la omisión señalada en los siguientes términos: [[dato_corregido]]; y, para acreditarlo, acompaño al presente el siguiente documento: [[documento_entregado]].
> {{si que_te_pidieron=sitio_internet}}Al efecto, manifiesto bajo protesta de decir verdad que no se cuenta con un establecimiento físico, por lo que se señala un sitio de Internet como ubicación de la negociación relacionada con la marca, en términos del artículo 107 del Reglamento de la Ley Federal de Protección a la Propiedad Industrial.

**Preguntas:**
- `[[que_te_pidieron]]` — ¿Qué te pidieron exactamente? Opciones: «La dirección de tu establecimiento»; «La dirección de tu establecimiento, pero sólo vendes por internet»; «La traducción al español de palabras de tu marca»; «Cómo se escriben en nuestro alfabeto los caracteres de tu marca»; «Decir que tu marca usa caracteres estándar»; «La fecha en que usaste tu marca por primera vez»; «El nombre, domicilio o correo del solicitante»; «La traducción de un documento en otro idioma»; «Otro dato o documento»
- `[[forma_entrega]]` — ¿Cómo lo vas a responder? Opciones: «Escribo el dato»; «Entrego un documento»; «Escribo el dato y entrego un documento»
- `[[dato_corregido]]` — Escribe el dato correcto que te piden.
- `[[documento_entregado]]` — ¿Qué documento entregas? Descríbelo.

## `anterioridad_173_xviii` — Impedimento relativo: anterioridad (art. 173, fracción XVIII, de la Ley)

- **En claro:** El IMPI encontró marcas parecidas a la tuya (anterioridades). Dice que pueden confundir a la gente. Puedes explicar por qué no se confunden o presentar un permiso del dueño.
- **Momento:** Examen de fondo, después del examen de forma.
- **Pide respuesta:** sí
- **Consecuencia:** Si no contestas a tiempo, tu solicitud se da por abandonada (se pierde el trámite). Si contestas y el IMPI no te da la razón, puede negar el registro.
- **Semáforo:** amarillo — Hay marcas de otras personas en juego. Conviene asesoría para argumentar o negociar un permiso.
- **Frases que lo reconocen:** `fraccion xviii`, `anterioridad`, `semejanza en grado de confusion`, `previamente registrad`, `riesgo de confusion … marca`
- **Plazo:** 2 meses; desde: El día hábil siguiente a que surte efectos la notificación del oficio.; plazo adicional: sí (2 meses, con pago de tarifa vigente)
- **Fundamento:**
  - artículo 173, fracción XVIII de la Ley (pág. 49): “Los signos idénticos o semejantes en grado de confusión, a una marca o aviso comercial en trámite de registro presentada con anterioridad, o a una registrada y vigente, aplicada a los mismos o similares productos o servicios.”
  - artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 116 del Reglamento (pág. 21): “Si la marca no es registrable, existe algún impedimento legal o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante, para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 225, párrafo cuarto de la Ley (pág. 60): “El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.”
  - artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
  - artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
  - artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
  - artículo 225, párrafo quinto de la Ley (pág. 60): “Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada su solicitud.”
  - artículo 230, párrafo segundo de la Ley (pág. 62): “En caso de que el Instituto niegue el registro de la marca, lo comunicará por escrito a la persona solicitante, expresando los motivos y fundamentos legales de su resolución.”

### Ruta `argumentar_no_confusion` — Explicar por qué tu marca no se confunde (semáforo amarillo)

Explicas en qué se distingue tu marca: cómo se ve, cómo suena, qué significa y a qué productos se aplica.

- artículo 173, fracción XVIII de la Ley (pág. 49): “Los signos idénticos o semejantes en grado de confusión, a una marca o aviso comercial en trámite de registro presentada con anterioridad, o a una registrada y vigente, aplicada a los mismos o similares productos o servicios.”
- artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”

**Párrafo-plantilla:**

> En relación con el impedimento señalado con fundamento en el artículo 173, fracción XVIII, de la Ley Federal de Protección a la Propiedad Industrial, respecto de [[anterioridades_citadas]], manifiesto que dicho impedimento no se actualiza. Esa fracción exige que concurran dos elementos: que los signos sean idénticos o semejantes en grado de confusión, y que se apliquen a los mismos o similares productos o servicios. La apreciación debe ser global e interdependiente: atender a la impresión de conjunto que los signos dejan en el consumidor y, a la vez, a la relación concreta entre los productos. [[base_argumento]], como se expone a continuación.
> {{si base_argumento=ambos}}I. Los signos, apreciados en su conjunto, producen impresiones distintas.
> {{si base_argumento=signos}}Los signos, apreciados en su conjunto, producen impresiones distintas.
> {{si base_argumento=ambos|signos}}a) Aspectos fonético y ortográfico. [[diferencias_escritura_sonido]]. Aun si existiera alguna proximidad sonora, ésta no puede analizarse de forma aislada, sino junto con los demás elementos del signo.
> {{si base_argumento=ambos|signos;tiene_diseno=si}}b) Aspecto gráfico. [[diferencias_graficas]].
> {{si base_argumento=ambos|signos;tiene_diseno=no}}b) Aspecto gráfico. El signo solicitado se integra únicamente por palabras, sin diseño, por lo que su comparación visual se limita a la forma en que se escribe, conforme a lo expuesto en el inciso anterior.
> {{si base_argumento=ambos|signos}}c) Aspecto conceptual. [[diferencias_conceptuales]]. Una evocación aproximada, en su caso, es sólo uno de los componentes del cotejo y no basta por sí misma para concluir que existe confusión.
> {{si base_argumento=ambos}}II. Los productos no son iguales ni similares en grado de generar confusión.
> {{si base_argumento=productos}}Los productos no son iguales ni similares en grado de generar confusión.
> {{si base_argumento=ambos|productos}}La coincidencia en una misma clase no implica similitud automática: la comparación debe hacerse producto contra producto, atendiendo a los productos expresamente señalados en cada solicitud o registro.
> {{si base_argumento=ambos|productos}}a) Naturaleza y finalidad. [[naturaleza_finalidad]].
> {{si base_argumento=ambos|productos}}b) Sustituibilidad y complementariedad. [[sustitucion_complementariedad]].
> {{si base_argumento=ambos|productos}}c) Consumidor, mercado y canales de comercialización. [[consumidor_canales]]. Estas consideraciones se formulan a partir de las características objetivas de los productos y se acreditarán, en su caso, con los elementos que obran en el expediente.
> En consecuencia, valorados conjuntamente los elementos anteriores, no existe un riesgo de que el público consumidor atribuya a los productos un mismo origen empresarial, por lo que solicito que se reconsidere el impedimento comunicado y se continúe con el trámite, en términos del artículo 225 de la Ley Federal de Protección a la Propiedad Industrial.

**Preguntas:**
- `[[anterioridades_citadas]]` — ¿Qué marcas te citaron? (las llenamos con lo que leímos del oficio)
- `[[base_argumento]]` — ¿En qué te distingues de las marcas citadas? Opciones: «En las dos cosas: la marca y lo que vendemos son distintos»; «Sólo en la marca: vendemos cosas iguales o parecidas»; «Sólo en lo que vendemos: las marcas sí se parecen»
- `[[tiene_diseno]]` — ¿Cómo es tu marca? Opciones: «Lleva dibujo, colores o un tipo de letra propio»; «Es sólo palabras»
- `[[diferencias_escritura_sonido]]` — ¿En qué se escribe y se pronuncia distinto tu marca frente a las citadas?
- `[[diferencias_graficas]]` — ¿En qué se ven distintas las marcas (dibujo, colores, tipo de letra)?
- `[[diferencias_conceptuales]]` — ¿Qué idea transmite tu marca y qué idea transmiten las otras?
- `[[naturaleza_finalidad]]` — ¿Qué son y para qué sirven tus productos, comparados con los de esas marcas?
- `[[sustitucion_complementariedad]]` — ¿Se puede comprar uno en lugar del otro? ¿Se usan o se compran necesariamente juntos?
- `[[consumidor_canales]]` — ¿Quién compra tus productos, cómo los elige y dónde se venden?

### Ruta `limitar_productos` — Quitar de tu solicitud los productos que chocan con la otra marca (semáforo amarillo)

Si sólo algunos de tus productos coinciden con los de la otra marca, puedes quitarlos de tu solicitud y conservar los demás. Sólo puedes quitar: si agregas o cambias productos, el IMPI lo trata como un trámite nuevo.

- artículo 173, fracción XVIII de la Ley (pág. 49): “Los signos idénticos o semejantes en grado de confusión, a una marca o aviso comercial en trámite de registro presentada con anterioridad, o a una registrada y vigente, aplicada a los mismos o similares productos o servicios.”
- artículo 227, párrafo primero de la Ley (pág. 61): “Si la persona solicitante, a efecto de subsanar los requisitos, impedimentos o anterioridades, o de forma voluntaria modifica la marca; aumenta el número de productos o servicios para los que se solicita el registro; o sustituye o cambia el producto o servicio señalado en la solicitud inicial, ésta se sujetará a un nuevo trámite.”
- artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”

**Párrafo-plantilla:**

> En relación con el impedimento señalado con fundamento en el artículo 173, fracción XVIII, de la Ley Federal de Protección a la Propiedad Industrial, respecto de [[anterioridades_citadas]], y a efecto de superarlo, limito los productos de la presente solicitud a los siguientes: [[productos_que_conservas]]; por lo que excluyo expresamente: [[productos_excluidos]].
> Esta limitación no aumenta el número de productos ni sustituye o cambia los señalados en la solicitud inicial, por lo que no se ubica en ninguno de los supuestos del artículo 227 de la Ley Federal de Protección a la Propiedad Industrial. [[limitacion_basta]] y se continúe con el trámite respecto de los productos que se conservan, en términos del artículo 225 de la Ley Federal de Protección a la Propiedad Industrial.

**Preguntas:**
- `[[anterioridades_citadas]]` — ¿Qué marcas te citaron? (las llenamos con lo que leímos del oficio)
- `[[productos_que_conservas]]` — ¿Qué productos quieres conservar en tu solicitud?
- `[[productos_excluidos]]` — ¿Qué productos quitas para no chocar con la otra marca?
- `[[limitacion_solo_quita]]` — ¿Todo lo que conservas ya estaba en tu solicitud, tal cual? Opciones: «Sí, sólo quité»; «No, agregué o cambié algo» (impide firmar)
- `[[limitacion_basta]]` — Lo que conservas, ¿es distinto de lo que protege la marca citada? Opciones: «Sí, ya no coincidimos en nada»; «No del todo, o no estoy seguro»

### Ruta `consentimiento` — Presentar un permiso por escrito del dueño de la otra marca (semáforo amarillo)

Si el dueño de la otra marca acepta que convivan, firma una carta (consentimiento). Tú la anexas a tu respuesta.

- artículo 173, párrafo penúltimo de la Ley (pág. 50): “Lo dispuesto por las fracciones XVIII, XIX y XX del presente artículo no resultará aplicable respecto a las marcas semejantes en grado de confusión o idénticas para productos o servicios similares, cuando se exhiba el consentimiento expreso y por escrito, en términos del Reglamento de esta Ley.”
- artículo 88 del Reglamento (pág. 17): “se aceptará el consentimiento expreso y por escrito de la persona titular del expediente en trámite previo o el registro marcario, relacionado con la coexistencia de signos distintivos”
- artículo 89, fracción I del Reglamento (pág. 17): “La indicación sobre el origen empresarial de cada uno de los signos distintivos y los productos o servicios que los identifican, objeto del consentimiento;”
- artículo 89, fracción II del Reglamento (pág. 17): “Las limitaciones o exclusiones expresas sobre ciertos productos o servicios que identifican los signos correspondientes, en su caso;”
- artículo 89, fracción III del Reglamento (pág. 17): “La delimitación de los sectores comerciales o el público consumidor al cual se dirigen los productos o servicios, en su caso”
- artículo 90 del Reglamento (pág. 17): “la persona solicitante podrá exhibir el consentimiento de manera voluntaria, al momento de presentar la solicitud o, en su caso, al dar respuesta a un requerimiento del Instituto, si como resultado del examen de la solicitud se desprende la existencia de una anterioridad o un impedimento al registro.”

**Párrafo-plantilla:**

> En relación con el impedimento señalado con fundamento en el artículo 173, fracción XVIII, de la Ley Federal de Protección a la Propiedad Industrial, exhibo el consentimiento expreso y por escrito otorgado por [[titular_anterioridad]], titular de [[anterioridad_consentida]], para la coexistencia de los signos, en términos del penúltimo párrafo del artículo 173 de la Ley Federal de Protección a la Propiedad Industrial y de los artículos 88, 89 y 90 del Reglamento de la Ley Federal de Protección a la Propiedad Industrial. Dicho consentimiento contiene la indicación sobre el origen empresarial de cada uno de los signos y los productos o servicios que identifican, conforme al artículo 89, fracción I, del Reglamento de la Ley Federal de Protección a la Propiedad Industrial. Por lo anterior, solicito que se tenga por superado el impedimento[[consentimiento_cubre]] y se continúe con el trámite.

**Preguntas:**
- `[[titular_anterioridad]]` — ¿Quién es el dueño de la otra marca que firmó el permiso?
- `[[anterioridad_consentida]]` — ¿Qué marca o registro cubre ese permiso?
- `[[consentimiento_completo]]` — ¿La carta ya está firmada y dice a qué empresa o persona pertenece cada marca y qué productos o servicios protege? Opciones: «Sí»; «No» (impide firmar)
- `[[consentimiento_cubre]]` — ¿Ese permiso cubre todas las marcas que te citaron? Opciones: «Sí, todas»; «No, falta alguna» (impide firmar)

### Ruta `suspension_228` — Pedir que se pause tu trámite porque demandaste la otra marca (semáforo rojo)

Si ya iniciaste un juicio ante el IMPI para anular, cancelar o declarar la caducidad de la otra marca, puedes pedir que pausen tu trámite mientras se resuelve.

- artículo 228, fracción I de la Ley (pág. 61): “Cuando la solicitud se encuentre en alguno de los impedimentos relativos a la existencia de uno o varios registros o publicaciones de uno o varios nombres comerciales, idénticos o similares en grado de confusión y se presente una solicitud de declaración administrativa de nulidad, caducidad o cancelación sobre la marca o aviso comercial registrado”
- artículo 228, fracción I de la Ley (pág. 61): “La suspensión se ordenará de oficio o se solicitará a petición de cualquiera de las partes en el procedimiento de declaración administrativa correspondiente, dentro del plazo de dos meses o el adicional previstos en los artículos 225 y 226 de esta Ley.”
- artículo 228, fracción I de la Ley (pág. 61): “En caso de que los procedimientos sean iniciados a petición de parte, la persona solicitante deberá manifestarlo por escrito en el expediente de registro de marca en la cual solicita la suspensión.”

**Párrafo-plantilla:**

> En relación con el impedimento señalado con fundamento en el artículo 173, fracción XVIII, de la Ley Federal de Protección a la Propiedad Industrial, y con fundamento en el artículo 228, fracción I, de la Ley Federal de Protección a la Propiedad Industrial, solicito la suspensión del trámite de la presente solicitud, en virtud de que promoví solicitud de declaración administrativa de [[tipo_accion]], con número de expediente o folio [[expediente_accion]], en contra de [[anterioridad_atacada]]. Lo anterior se manifiesta por escrito en este expediente para los efectos del artículo 228, fracción I, de la Ley Federal de Protección a la Propiedad Industrial.

**Preguntas:**
- `[[tipo_accion]]` — ¿Qué pediste al IMPI contra la otra marca? Opciones: «Caducidad (por ejemplo, porque no la usan)»; «Nulidad (porque se otorgó mal)»; «Cancelación»
- `[[accion_presentada]]` — ¿Ya presentaste esa solicitud y la otra marca ya está registrada? Opciones: «Sí»; «No» (impide firmar)
- `[[expediente_accion]]` — ¿Qué número de expediente o folio le dieron?
- `[[anterioridad_atacada]]` — ¿Contra qué registro la iniciaste?

## `impedimento_descriptivo_173_iv` — Impedimento absoluto: signo descriptivo (art. 173, fracción IV, de la Ley)

- **En claro:** El IMPI dice que tu marca sólo describe lo que vendes (impedimento absoluto). Una marca así no distingue tu negocio. Puedes explicar por qué sí distingue, o probar que la gente ya la reconoce.
- **Momento:** Examen de fondo, después del examen de forma.
- **Pide respuesta:** sí
- **Consecuencia:** Si no contestas a tiempo, tu solicitud se da por abandonada (se pierde el trámite). Si contestas y el IMPI no te da la razón, puede negar el registro.
- **Semáforo:** amarillo — Defender que una marca no es descriptiva requiere argumentos y, a veces, pruebas. Conviene asesoría.
- **Frases que lo reconocen:** `fraccion iv del articulo 173`, `articulo 173, fraccion iv`, `173 fraccion iv`, `descriptiv`, `designa la especie`, `carece de distintividad … caracteristicas`, `indica la calidad`
- **Plazo:** 2 meses; desde: El día hábil siguiente a que surte efectos la notificación del oficio.; plazo adicional: sí (2 meses, con pago de tarifa vigente)
- **Fundamento:**
  - artículo 173, fracción IV de la Ley (pág. 47): “Los signos que considerando el conjunto de sus características sean descriptivos de los productos o servicios que pretenden distinguir. Quedan incluidos en este supuesto, los signos que en el comercio sirvan para designar la especie, calidad, cantidad, composición, destino, valor, lugar de origen o la época de producción de los productos o servicios;”
  - artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 116 del Reglamento (pág. 21): “Si la marca no es registrable, existe algún impedimento legal o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante, para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 225, párrafo cuarto de la Ley (pág. 60): “El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.”
  - artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
  - artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
  - artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
  - artículo 225, párrafo quinto de la Ley (pág. 60): “Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada su solicitud.”
  - artículo 230, párrafo segundo de la Ley (pág. 62): “En caso de que el Instituto niegue el registro de la marca, lo comunicará por escrito a la persona solicitante, expresando los motivos y fundamentos legales de su resolución.”

### Ruta `argumentar_no_descriptiva` — Explicar por qué tu marca no sólo describe (semáforo amarillo)

Explicas qué tiene de original tu marca vista completa: palabras inventadas, juegos de palabras, dibujos o colores que no describen el producto.

- artículo 173, fracción IV de la Ley (pág. 47): “Los signos que considerando el conjunto de sus características sean descriptivos de los productos o servicios que pretenden distinguir. Quedan incluidos en este supuesto, los signos que en el comercio sirvan para designar la especie, calidad, cantidad, composición, destino, valor, lugar de origen o la época de producción de los productos o servicios;”
- artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”

**Párrafo-plantilla:**

> En relación con el impedimento señalado con fundamento en el artículo 173, fracción IV, de la Ley Federal de Protección a la Propiedad Industrial, manifiesto que la marca que solicito, considerada en el conjunto de sus características, no es descriptiva de los productos que pretende distinguir. La fracción IV se refiere a los signos que, considerando el conjunto de sus características, describen los productos; no alcanza a los signos evocativos, que sólo sugieren una idea y exigen del consumidor un esfuerzo de imaginación para relacionarla con el producto. En el caso, [[razones_no_descriptiva]].
> Por lo anterior, solicito que se tenga por superado el impedimento y se continúe con el trámite, en términos del artículo 225 de la Ley Federal de Protección a la Propiedad Industrial.

**Preguntas:**
- `[[razones_no_descriptiva]]` — ¿Qué hace única a tu marca, más allá de decir qué vendes?

### Ruta `distintividad_adquirida` — Probar que la gente ya reconoce tu marca por su uso (semáforo amarillo)

Si usas tu marca desde hace años y la gente la identifica contigo, puedes probarlo con publicidad, ventas o encuestas.

- artículo 173, párrafo antepenúltimo de la Ley (pág. 50): “Lo dispuesto por las fracciones I, II, III, IV, V y VI del presente artículo no resultará aplicable, cuando derivado del uso que se hubiese hecho en el comercio en los productos o servicios para los cuales se solicita la marca, ésta haya adquirido un carácter distintivo en territorio nacional, de conformidad con lo dispuesto por el Reglamento de esta Ley.”
- artículo 86 del Reglamento (pág. 16): “se entenderá que una marca ha adquirido un carácter distintivo en territorio nacional, cuando se acredite:”
- artículo 86, fracción I del Reglamento (pág. 16): “El uso prolongado y exclusivo del signo distintivo del que se trate, conforme a las prácticas comerciales del sector al que pertenezcan los productos o servicios, y”
- artículo 86, fracción II del Reglamento (pág. 16): “La identificación del producto o servicio con el signo distintivo y su asociación con la persona fabricante o prestadora del producto o servicio.”
- artículo 87, fracción I del Reglamento (pág. 16): “La publicidad de los productos o servicios en territorio nacional, durante los últimos tres años;”
- artículo 87, fracción II del Reglamento (pág. 17): “La evidencia de encuestas, investigaciones de mercado o estudios de reacciones de las personas consumidoras;”
- artículo 87, fracción III del Reglamento (pág. 17): “Los medios de difusión de la marca en México, incluyendo el posicionamiento en plataformas electrónicas de resultados indexados, en su caso, y”
- artículo 87, fracción IV del Reglamento (pág. 17): “Los demás que estime pertinentes.”
- artículo 333, párrafo segundo de la Ley (pág. 86): “para los efectos de esta Ley, se otorgará valor probatorio a las facturas expedidas y a los inventarios elaborados por la persona titular o la persona licenciataria, que estén relacionados con los hechos objeto de prueba.”

**Párrafo-plantilla:**

> En atención al impedimento legal citado por ese H. Instituto con fundamento en el artículo 173, fracción IV, de la Ley Federal de Protección a la Propiedad Industrial, manifiesto bajo protesta de decir verdad que resulta aplicable el supuesto de excepción previsto en el antepenúltimo párrafo del artículo 173 de la Ley Federal de Protección a la Propiedad Industrial, en correlación con los artículos 86 y 87 del Reglamento de la Ley Federal de Protección a la Propiedad Industrial.
> {{si distintividad_senalada=si}}El carácter distintivo adquirido se señaló expresamente en la solicitud de registro, en términos del artículo 105, fracción IV, del Reglamento de la Ley Federal de Protección a la Propiedad Industrial.
> Derivado del uso constante, prolongado y exclusivo que he efectuado del signo en el comercio dentro del territorio nacional durante [[tiempo_uso]], conforme a las prácticas comerciales del sector, la marca ha adquirido carácter distintivo (secondary meaning). El público consumidor no percibe el signo como una mera indicación descriptiva, sino que identifica directamente los productos y los asocia de manera inequívoca con su origen empresarial.
> Para acreditar ambos extremos del artículo 86 del Reglamento de la Ley Federal de Protección a la Propiedad Industrial, exhibo, conforme al artículo 87 del Reglamento de la Ley Federal de Protección a la Propiedad Industrial y al artículo 333, párrafo segundo, de la Ley Federal de Protección a la Propiedad Industrial, las siguientes pruebas: [[pruebas_uso]].

**Preguntas:**
- `[[tiempo_uso]]` — ¿Desde hace cuánto usas tu marca en México? (por ejemplo: más de cinco años)
- `[[pruebas_uso]]` — ¿Qué pruebas tienes de que la gente reconoce tu marca?
- `[[uso_exclusivo]]` — ¿Sólo tú (o quien tiene tu permiso) ha usado esa marca en México para esos productos o servicios? Opciones: «Sí»; «No» (impide firmar)
- `[[distintividad_senalada]]` — ¿En tu solicitud dijiste que tu marca ya era reconocida por su uso? Opciones: «Sí, lo señalé»; «No, o no me acuerdo»

## `resultado_examen_figurativo` — Resultado de la clasificación de elementos figurativos

- **En claro:** No te piden nada. Es un aviso informativo sobre cómo se clasificó el diseño de tu marca.
- **Momento:** Durante el examen, si tu marca tiene diseño.
- **Pide respuesta:** no
- **Consecuencia:** Ninguna.
- **Semáforo:** verde — No pide respuesta.
- **Frases que lo reconocen:** `elementos figurativos … clasificacion`, `clasificacion de viena`, `codificacion de elementos figurativos`
- **⚠ Dudoso / sin fundamento localizado:** Sin fundamento localizado en fuentes/. No localicé en la Ley ni en el Reglamento una disposición sobre este aviso.
- **Fundamento:**

## `impedimento_absoluto_otro` — Impedimento absoluto distinto del signo descriptivo (art. 173 de la Ley)

- **En claro:** El IMPI dice que tu marca cae en una prohibición de la ley (impedimento absoluto). Por ejemplo: es un nombre de uso común, engaña al público o imita un emblema.
- **Momento:** Examen de fondo.
- **Pide respuesta:** sí
- **Consecuencia:** Si no contestas a tiempo, tu solicitud se da por abandonada (se pierde el trámite). Si contestas y el IMPI no te da la razón, puede negar el registro.
- **Semáforo:** rojo — Son prohibiciones difíciles de superar y cada una tiene su propia defensa. Busca abogado ya.
- **Frases que lo reconocen:** `uso comun`, `generic`, `enganar al publico`, `inducir a error`, `mala fe`, `fraccion i bis`, `fraccion xv del articulo 173`, `articulo 173, fraccion xv,`, `notoriamente conocida`, `famosa`
- **Plazo:** 2 meses; desde: El día hábil siguiente a que surte efectos la notificación del oficio.; plazo adicional: sí (2 meses, con pago de tarifa vigente)
- **Fundamento:**
  - artículo 173 de la Ley (pág. 47): “No serán registrables como marca:”
  - artículo 173, fracción I de la Ley (pág. 47): “Los nombres técnicos o de uso común de los productos o servicios que pretenden distinguirse con la marca, así como aquellas palabras, denominaciones, frases, o elementos figurativos que, en el lenguaje corriente o en las prácticas comerciales, se hayan convertido en elementos usuales o genéricos de los mismos;”
  - artículo 173, fracción XV de la Ley (pág. 49): “Los signos, frases, elementos de imagen, oraciones, avisos o nombres comerciales, susceptibles de engañar al público o inducir a error.”
  - artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 225, párrafo cuarto de la Ley (pág. 60): “El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.”
  - artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
  - artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
  - artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
  - artículo 225, párrafo quinto de la Ley (pág. 60): “Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada su solicitud.”
  - artículo 230, párrafo segundo de la Ley (pág. 62): “En caso de que el Instituto niegue el registro de la marca, lo comunicará por escrito a la persona solicitante, expresando los motivos y fundamentos legales de su resolución.”

### Ruta `manifestar_con_abogado` — Contestar con ayuda de un abogado

Tu abogado redacta los argumentos. Aquí sólo dejamos el escrito listo para completar.

- artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”

**Párrafo-plantilla:**

> En relación con el impedimento señalado en el oficio que se contesta, con fundamento en el artículo 225 de la Ley Federal de Protección a la Propiedad Industrial, manifiesto lo siguiente: [[manifestacion_libre]].

**Preguntas:**
- `[[manifestacion_libre]]` — Escribe (o pide a tu abogado) los argumentos de tu respuesta.

## `oposicion` — Oposición a la solicitud de registro (arts. 222, 224 y 225 de la Ley)

- **En claro:** Alguien presentó una oposición contra tu solicitud. Puedes responder sus argumentos y presentar pruebas. La oposición no decide sola: el IMPI hace su propio examen.
- **Momento:** Durante el mes siguiente a la publicación de tu solicitud en la Gaceta; se te comunica con el examen.
- **Pide respuesta:** sí
- **Consecuencia:** Si no contestas a tiempo, tu solicitud se da por abandonada (se pierde el trámite).
- **Semáforo:** rojo — Hay otra parte que defiende sus derechos. Busca abogado ya.
- **Frases que lo reconocen:** `oposicion presentada`, `se presento oposicion`, `escrito de oposicion`, `persona oponente`, `se ha recibido oposicion`, `promovio oposicion`
- **Plazo:** 2 meses; desde: El día hábil siguiente a que surte efectos la notificación del oficio.; plazo adicional: sí (2 meses, con pago de tarifa vigente)
- **Fundamento:**
  - artículo 221 de la Ley (pág. 60): “para que cualquier persona que tenga interés, se oponga a la solicitud de registro o publicación por considerar que ésta incurre en los supuestos previstos en los artículos 12 y 173 de esta Ley.”
  - artículo 224 de la Ley (pág. 60): “La oposición al registro o publicación solicitado no prejuzgará sobre el resultado del examen de fondo que realice el Instituto sobre la solicitud.”
  - artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 116 del Reglamento (pág. 21): “Si la marca no es registrable, existe algún impedimento legal o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante, para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 225, párrafo cuarto de la Ley (pág. 60): “El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.”
  - artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
  - artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
  - artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
  - artículo 225, párrafo quinto de la Ley (pág. 60): “Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada su solicitud.”

### Ruta `contestar_oposicion` — Responder a la oposición

Respondes los argumentos de quien se opuso y ofreces tus pruebas.

- artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
- artículo 222, párrafo segundo de la Ley (pág. 60): “Para el trámite de la oposición se admitirán toda clase de pruebas con excepción de la confesional y testimonial”
- artículo 230, párrafo tercero de la Ley (pág. 62): “El Instituto dictará la resolución que corresponda a las oposiciones recibidas, expresando los motivos y fundamentos legales de su resolución.”

**Párrafo-plantilla:**

> En relación con la oposición presentada por [[nombre_oponente]] en contra de la presente solicitud, con fundamento en el artículo 225, párrafo tercero, de la Ley Federal de Protección a la Propiedad Industrial y en el artículo 116, párrafo segundo, del Reglamento de la Ley Federal de Protección a la Propiedad Industrial, manifiesto lo que a mi derecho conviene en los siguientes términos: [[argumentos_oposicion]].
> La oposición no prejuzga sobre el resultado del examen de fondo que corresponde a ese Instituto, en términos del artículo 224 de la Ley Federal de Protección a la Propiedad Industrial.
> Asimismo, con fundamento en los artículos 222, párrafo segundo, y 225, párrafo tercero, de la Ley Federal de Protección a la Propiedad Industrial, ofrezco las pruebas que se relacionan en el capítulo respectivo.

**Preguntas:**
- `[[nombre_oponente]]` — ¿Quién presentó la oposición?
- `[[argumentos_oposicion]]` — ¿Qué respondes a sus argumentos?
- `[[tiene_pruebas_oposicion]]` — ¿Vas a entregar pruebas propias? Opciones: «Sí»; «No, sólo lo que ya está en el expediente»
- `[[pruebas_oposicion]]` — ¿Qué pruebas ofreces?

## `falta_pago` — Requerimiento de pago de tarifa (art. 16 de la Ley; art. 11, fracción VII, del Reglamento)

- **En claro:** Falta el comprobante de pago de la tarifa. Debes presentarlo. Este plazo es muy corto: cinco días hábiles.
- **Momento:** Al recibir tu solicitud o una promoción sin el pago.
- **Pide respuesta:** sí
- **Consecuencia:** Si no lo presentas a tiempo, tu solicitud o tu escrito se desecha (no se tramita).
- **Semáforo:** verde — Sólo debes pagar y anexar el comprobante.
- **Frases que lo reconocen:** `falta de pago`, `no se acompano el pago`, `no acompano el comprobante de pago`, `omitio … el pago`, `no exhibio el comprobante de pago`, `no se ha cubierto el pago`
- **Plazo:** 5 días hábiles; desde: El día hábil siguiente a que surte efectos la notificación.; plazo adicional: no
- **Documentos o pagos:** Comprobante de pago de la tarifa vigente del IMPI
- **Fundamento:**
  - artículo 16 de la Ley (pág. 8): “Ante la falta de pago de las tarifas que correspondan el Instituto requerirá a la persona solicitante, por única ocasión, para que exhiba el comprobante respectivo en un plazo de cinco días.”
  - artículo 11, fracción VII del Reglamento (pág. 3): “el Instituto requerirá a la persona solicitante, por única ocasión, que exhiba los comprobantes de pago respectivos en un plazo de cinco días hábiles, contado a partir del día hábil siguiente al que surta efectos la notificación del acto administrativo en el que se le requiera que exhiba el pago.”
  - artículo 11, fracción VII del Reglamento (pág. 3): “el Instituto requerirá a la persona solicitante, por única ocasión, que exhiba los comprobantes de pago respectivos en un plazo de cinco días hábiles”
  - artículo 21 de la Ley (pág. 9): “En los plazos fijados por esta Ley en días, se computarán únicamente los hábiles.”
  - artículo 16 de la Ley (pág. 8): “En caso de no cumplir con el requerimiento dentro del plazo señalado, la solicitud o promoción será desechada de plano.”

### Ruta `exhibir_pago` — Anexar el comprobante de pago

Paga la tarifa vigente del IMPI y anexa el comprobante a tu escrito.

- artículo 11, fracción VII del Reglamento (pág. 3): “Presentar el comprobante de pago de la tarifa correspondiente.”

**Párrafo-plantilla:**

> En atención al requerimiento de pago, con fundamento en el artículo 16 de la Ley Federal de Protección a la Propiedad Industrial y en el artículo 11, fracción VII, del Reglamento de la Ley Federal de Protección a la Propiedad Industrial, exhibo el comprobante de pago de la tarifa correspondiente, con número de referencia [[referencia_pago]].

**Preguntas:**
- `[[referencia_pago]]` — ¿Qué número de referencia o folio trae tu comprobante de pago?

## `personalidad` — Requerimiento de acreditación de personalidad (art. 27 de la Ley; art. 11, fracción X, del Reglamento)

- **En claro:** Quien firmó por ti debe probar que te representa (acreditar personalidad). Se hace con una carta poder u otro documento.
- **Momento:** En el examen de forma, si actúas por medio de un representante.
- **Pide respuesta:** sí
- **Consecuencia:** Si no contestas a tiempo, o contestas sólo una parte, tu solicitud se tiene por abandonada y se desecha de plano (se pierde el trámite).
- **Semáforo:** verde — Es un documento que tú y tu representante pueden firmar.
- **Frases que lo reconocen:** `acredite su personalidad`, `acreditar la personalidad`, `acreditamiento de personalidad`, `carta poder`, `facultades … representante`
- **Plazo:** 2 meses; desde: El día hábil siguiente a que surte efectos la notificación del oficio.; plazo adicional: sí (2 meses, con pago de tarifa vigente)
- **Fundamento:**
  - artículo 27 de la Ley (pág. 10): “Cuando las solicitudes o promociones se presenten por conducto de la persona representante legal, ésta deberá acreditar su personalidad:”
  - artículo 11, fracción X del Reglamento (pág. 4): “Presentar los documentos que acrediten el carácter de persona representante legal o apoderada, según corresponda”
  - artículo 11, párrafo penúltimo del Reglamento (pág. 4): “Cuando una solicitud o promoción no cumpla con cualquiera de las fracciones II, III, IV, V, VI, VIII, IX, X y XI de este artículo, el Instituto requerirá a la persona solicitante para que subsane la omisión en que incurrió o haga las aclaraciones que correspondan, dentro de un plazo de dos meses, contados a partir del día hábil siguiente al que surta efectos la notificación.”
  - artículo 225, párrafo cuarto de la Ley (pág. 60): “El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.”
  - artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
  - artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
  - artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
  - artículo 225, párrafo quinto de la Ley (pág. 60): “Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada su solicitud.”
  - artículo 11, párrafo penúltimo del Reglamento (pág. 4): “En caso de no cumplir con el requerimiento dentro del plazo señalado o efectuarlo de manera parcial, la solicitud o promoción será desechada de plano.”

### Ruta `carta_poder` — Anexar una carta poder

Firma una carta poder simple ante dos testigos, a favor de quien te representa, y anéxala.

- artículo 27, fracción II de la Ley (pág. 10): “deberá contener el nombre y firma de las personas testigos;”

**Párrafo-plantilla:**

> {{si tipo_mandante=fisica}}En atención al requerimiento para acreditar la personalidad de quien actúa en representación de la persona solicitante, con fundamento en el artículo 27, fracción I, de la Ley Federal de Protección a la Propiedad Industrial, exhibo carta poder simple otorgada por [[nombre_promovente]] a favor de [[nombre_representante]], suscrita ante dos personas testigos.
> {{si tipo_mandante=moral}}En atención al requerimiento para acreditar la personalidad de quien actúa en representación de la persona solicitante, con fundamento en el artículo 27, fracción II, de la Ley Federal de Protección a la Propiedad Industrial, exhibo carta poder simple otorgada por [[nombre_promovente]], por conducto de [[otorgante_poder]], a favor de [[nombre_representante]], suscrita ante dos personas testigos, en la que se manifiesta que quien la otorga cuenta con facultades para ello y se cita el instrumento en el que constan: [[instrumento_facultades]].

**Preguntas:**
- `[[tipo_mandante]]` — ¿Quién solicitó la marca? Opciones: «Una persona»; «Una empresa u otra persona moral»
- `[[nombre_representante]]` — ¿Quién recibe el poder (el representante)?
- `[[otorgante_poder]]` — ¿Quién firma la carta poder a nombre de la empresa?
- `[[instrumento_facultades]]` — ¿En qué escritura constan sus facultades?
- `[[poder_firmado]]` — ¿La carta poder ya está firmada, con nombre y firma de dos testigos? Opciones: «Sí»; «No» (impide firmar)

## `prioridad` — Requerimiento sobre la prioridad reclamada (arts. 218 y 219 de la Ley; art. 111 del Reglamento)

- **En claro:** Pediste que se respete la fecha de una solicitud que hiciste antes en otro país (prioridad). Faltan o no cuadran datos de esa solicitud.
- **Momento:** Examen de forma, si reclamaste prioridad extranjera.
- **Pide respuesta:** sí
- **Consecuencia:** Si no contestas a tiempo, tu solicitud se da por abandonada (se pierde el trámite).
- **Semáforo:** amarillo — Involucra plazos de tratados y otra oficina extranjera: conviene asesoría.
- **Frases que lo reconocen:** `prioridad reclamada`, `fecha de prioridad`, `derecho de prioridad`, `pais de origen`
- **Plazo:** 2 meses; desde: El día hábil siguiente a que surte efectos la notificación del oficio.; plazo adicional: sí (2 meses, con pago de tarifa vigente)
- **Fundamento:**
  - artículo 218 de la Ley (pág. 59): “dentro de los seis meses siguientes de haberlo hecho en otros países, podrá reconocerse como fecha de prioridad la de presentación de la solicitud en que lo fue primero.”
  - artículo 219, fracción I de la Ley (pág. 59): “Que al solicitar el registro se reclame la prioridad y se haga constar el país de origen y la fecha de presentación de la solicitud en ese país”
  - artículo 111, fracción I del Reglamento (pág. 20): “Señalar el país de origen, el número de la solicitud de registro y la fecha de presentación de la solicitud en el país de origen, cuya fecha de presentación se reclame como fecha de prioridad”
  - artículo 111, fracción II del Reglamento (pág. 20): “Exhibir el comprobante de pago de la tarifa correspondiente.”
  - artículo 225, párrafo tercero de la Ley (pág. 60): “Si la solicitud o la documentación exhibida no cumple con los requisitos legales o reglamentarios o si existe algún impedimento para el registro de la marca, o bien, en caso de presentarse oposición a la solicitud, el Instituto lo comunicará por escrito a la persona solicitante para que manifieste lo que a su derecho convenga y presente las pruebas que estime convenientes.”
  - artículo 225, párrafo cuarto de la Ley (pág. 60): “El Instituto otorgará un plazo de dos meses a la persona solicitante para que manifieste lo que a su derecho convenga en relación con los requisitos, oposiciones o impedimentos.”
  - artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
  - artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
  - artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
  - artículo 225, párrafo quinto de la Ley (pág. 60): “Si la persona interesada no contesta dentro del plazo concedido, se considerará abandonada su solicitud.”

### Ruta `datos_prioridad` — Dar los datos de la solicitud extranjera

Indica el país, el número y la fecha de tu primera solicitud en el extranjero.

- artículo 111, fracción I del Reglamento (pág. 20): “Señalar el país de origen, el número de la solicitud de registro y la fecha de presentación de la solicitud en el país de origen, cuya fecha de presentación se reclame como fecha de prioridad”

**Párrafo-plantilla:**

> En atención al requerimiento relativo a la prioridad reclamada, con fundamento en los artículos 218 y 219 de la Ley Federal de Protección a la Propiedad Industrial y en el artículo 111 del Reglamento de la Ley Federal de Protección a la Propiedad Industrial, señalo como país de origen [[pais_prioridad]], como número de la solicitud [[numero_prioridad]] y como fecha de presentación en el país de origen [[fecha_prioridad]]. Dicha prioridad se reclamó al solicitar el registro, en términos del artículo 219, fracción I, de la Ley Federal de Protección a la Propiedad Industrial.

**Preguntas:**
- `[[pais_prioridad]]` — ¿En qué país presentaste primero?
- `[[numero_prioridad]]` — ¿Qué número tenía esa solicitud?
- `[[fecha_prioridad]]` — ¿Qué día la presentaste? (escríbela como 5 de marzo de 2026)
- `[[prioridad_reclamada]]` — ¿Pediste esa prioridad desde que presentaste tu solicitud en México? Opciones: «Sí»; «No» (impide firmar)

## `alegatos_229` — Puesta a disposición para alegatos (art. 229 de la Ley)

- **En claro:** No es obligatorio. El IMPI te avisa que puedes presentar tus argumentos finales (alegatos). El plazo es de cinco días hábiles.
- **Momento:** Al terminar el plazo de dos meses y desahogadas las pruebas, antes de la resolución.
- **Pide respuesta:** sí
- **Consecuencia:** Si no presentas alegatos, el IMPI decide con lo que ya tiene.
- **Semáforo:** amarillo — Los alegatos resumen tu defensa: conviene asesoría.
- **Frases que lo reconocen:** `formule alegatos`, `formulen alegatos`, `formular alegatos`, `periodo de alegatos`, `plazo para alegatos`
- **Plazo:** 5 días hábiles; desde: El día hábil siguiente a que surte efectos la notificación.; plazo adicional: no
- **Fundamento:**
  - artículo 229 de la Ley (pág. 62): “las actuaciones se pondrán a disposición de la persona solicitante y de las personas que hubieren presentado oposiciones para que, en su caso, formulen alegatos en un plazo de cinco días, los cuales serán tomados en cuenta por el Instituto.”
  - artículo 229 de la Ley (pág. 62): “formulen alegatos en un plazo de cinco días”
  - artículo 21 de la Ley (pág. 9): “En los plazos fijados por esta Ley en días, se computarán únicamente los hábiles.”
  - artículo 229 de la Ley (pág. 62): “Transcurrido dicho plazo se procederá sin mayor trámite a dictar la resolución que corresponda”

### Ruta `formular_alegatos` — Presentar tus alegatos

Resume por qué el IMPI debe registrar tu marca.

- artículo 229 de la Ley (pág. 62): “formulen alegatos en un plazo de cinco días”

**Párrafo-plantilla:**

> Con fundamento en el artículo 229 de la Ley Federal de Protección a la Propiedad Industrial, formulo los siguientes alegatos: [[alegatos]].

**Preguntas:**
- `[[alegatos]]` — ¿Qué argumentos finales quieres que el IMPI tome en cuenta?

## `aviso_suspension_228` — Suspensión del trámite (art. 228 de la Ley)

- **En claro:** No te piden nada por ahora. Tu trámite queda en pausa hasta que se resuelva el otro juicio.
- **Momento:** Cuando la marca que te impide registrar está en un juicio de nulidad, caducidad o cancelación.
- **Pide respuesta:** no
- **Consecuencia:** Ninguna por ahora. Revisa tu expediente para saber cuándo se reanuda.
- **Semáforo:** amarillo — Depende de otro juicio: conviene asesoría para darle seguimiento.
- **Frases que lo reconocen:** `se suspende el tramite`, `suspension del tramite`, `queda suspendid`
- **Fundamento:**
  - artículo 228 de la Ley (pág. 61): “El Instituto suspenderá el trámite de una solicitud de registro o publicación, en los siguientes casos:”

## Fundamentos generales (plazos, notificaciones, transitorio)

- **computo_meses** — artículo 21 de la Ley (pág. 9): “Tratándose de términos referidos a meses o años, el cómputo se hará de fecha a fecha, considerando incluso los días inhábiles.”
- **computo_meses** — artículo 7 del Reglamento (pág. 2): “se entenderá que el plazo concluye el mismo número de día del mes o año de calendario que corresponda.”
- **computo_dias** — artículo 21 de la Ley (pág. 9): “En los plazos fijados por esta Ley en días, se computarán únicamente los hábiles.”
- **inicio** — artículo 21 de la Ley (pág. 9): “Los plazos comenzarán a correr a partir del día hábil siguiente al que surta efectos la notificación respectiva.”
- **inicio** — artículo 28 del Reglamento (pág. 7): “Con independencia de la forma en que se practique la notificación, los plazos comenzarán a correr el día hábil siguiente al que ésta surta efectos.”
- **ajuste** — artículo 7 del Reglamento (pág. 2): “Los plazos que se fijen por mes o por año, cuando no exista el mismo número de día en el mes de calendario correspondiente, concluirán el primer día hábil del siguiente mes de calendario.”
- **ajuste** — artículo 7 del Reglamento (pág. 2): “Si un plazo fijado en meses o años expira en un día inhábil, ese plazo expirará el primer día hábil siguiente.”
- **adicional** — artículo 226, párrafo primero de la Ley (pág. 61): “La persona interesada tendrá un plazo adicional de dos meses para manifestarse respecto a los requisitos, oposiciones o impedimentos a que se refiere el artículo anterior, sin que medie solicitud y comprobando el pago de la tarifa que corresponda al mes en que se dé cumplimiento.”
- **adicional** — artículo 226, párrafo segundo de la Ley (pág. 61): “El plazo adicional, se contará a partir del día hábil siguiente al del vencimiento del plazo de dos meses previsto en el artículo 225 anterior.”
- **adicional** — artículo 8 del Reglamento (pág. 2): “El cómputo de los plazos adicionales a los que se refieren los artículos 117, 226 y 279 de la Ley, empezará a partir del día hábil siguiente al del vencimiento del plazo inicial de dos meses.”
- **adicional** — artículo 8 del Reglamento (pág. 2): “Los plazos adicionales señalados en el párrafo que antecede serán improrrogables.”
- **surtimiento_gaceta** — artículo 25 del Reglamento (pág. 7): “Las notificaciones efectuadas a través de la Gaceta surtirán efectos en la fecha que en la propia Gaceta lo indique o, en caso de no indicarse, al día hábil siguiente de aquél en que ésta se ponga en circulación”
- **surtimiento_electronica** — artículo 26 del Reglamento (pág. 7): “Las notificaciones efectuadas a través de medios electrónicos surtirán efectos el mismo día en que la persona usuaria se notifique a través del servicio electrónico del Instituto que corresponda.”
- **surtimiento_electronica** — artículo 26 del Reglamento (pág. 7): “la notificación se tendrá por hecha el día hábil siguiente a los días quince y último de cada mes.”
- **surtimiento_personal** — artículo 27 del Reglamento (pág. 7): “Las notificaciones realizadas por correo certificado con acuse de recibo o servicios de mensajería especializada, así como las efectuadas de manera personal surtirán efectos el día en que éstas se practiquen.”
- **inhabiles** — artículo 9 del Reglamento (pág. 2): “La persona Titular de la Dirección General del Instituto dará a conocer mediante Acuerdo los días que se considerarán como inhábiles”
- **transitorio_2026** — artículo Segundo transitorio (DOF 03-04-2026) de la Ley (pág. 116): “Los asuntos que se encuentren pendientes de resolución a la entrada en vigor del presente Decreto se concluirán conforme a las disposiciones vigentes al momento de su inicio.”
- **transitorio_reglamento** — artículo Primer transitorio (DOF 28-04-2026) del Reglamento (pág. 32): “El presente Decreto entrará en vigor a los sesenta días hábiles siguientes al de su publicación en el Diario Oficial de la Federación.”
- **transitorio_reglamento** — artículo Tercer transitorio (DOF 28-04-2026) del Reglamento (pág. 32): “Los asuntos que estuvieren en trámite al entrar en vigor este Reglamento, se regirán y substanciarán hasta su conclusión conforme a las disposiciones vigentes al momento de su presentación.”
- **nuevo_tramite** — artículo 227, párrafo primero de la Ley (pág. 61): “Si la persona solicitante, a efecto de subsanar los requisitos, impedimentos o anterioridades, o de forma voluntaria modifica la marca; aumenta el número de productos o servicios para los que se solicita el registro; o sustituye o cambia el producto o servicio señalado en la solicitud inicial, ésta se sujetará a un nuevo trámite.”
- **nuevo_tramite** — artículo 117 del Reglamento (pág. 21): “se entenderá que la representación de la marca solicitada ha sido modificada y se considerará como un nuevo trámite cuando se modifique la proporción, diseño, color, disposición o adicione cualquier otro elemento que no coincida con el originalmente presentado en la solicitud inicial.”

## Fuera de alcance hoy

- **Declaración de uso (a los tres años del registro).** Obligación posterior al registro. Fuera de alcance hoy. (artículo 233 de la Ley (pág. 63))
- **Renovación del registro (cada diez años).** Obligación posterior al registro. Fuera de alcance hoy. (artículo 178 de la Ley (pág. 52)) (artículo 237 de la Ley (pág. 64))
- **Medios de defensa contra una negativa de registro.** La negativa se comunica por escrito con sus motivos. Los medios de defensa (recurso o juicio) no están en la Ley ni en el Reglamento de fuentes/: sin fundamento localizado. Fuera de alcance hoy. (artículo 230, párrafo segundo de la Ley (pág. 62))
- **Requerimientos a la persona que se opone (oponente).** Se dirigen al oponente, no al solicitante. Fuera de alcance hoy. (artículo 113 del Reglamento (pág. 20))

## Dudas para validar

- RESUELTA (Daniel, 11-dic): en los requerimientos de forma, si no se contesta, la solicitud se tiene por abandonada (arts. 225 y 226 de la Ley) y se desecha de plano (art. 11 del Reglamento). Aplicado.
- RESUELTA (Daniel, 11-dic): sí se pueden limitar productos para superar una anterioridad. Se agregó la ruta limitar_productos, fundada en el art. 227 de la Ley (sólo prohíbe aumentar, sustituir o cambiar); no hay artículo que regule expresamente la limitación durante el trámite.
- Notificación electrónica no consultada (art. 26 del Reglamento): si no abres tu buzón del IMPI, la ley da por notificado el oficio en una fecha de corte (el 15 o el último día del mes). El motor usa esa fecha, la recorre al día hábil siguiente si es inhábil, y de ahí corre el plazo. Pendiente de confirmar por Daniel.
- VALIDADA (Daniel, 11-dic): semáforos verde forma/pago/personalidad; amarillo anterioridad, descriptivo, prioridad, alegatos; rojo oposición, impedimento absoluto distinto del descriptivo, suspensión por litigio y todo lo no reconocido.
- VALIDADA (Daniel, 11-dic): los cinco días de los arts. 16 y 229 de la Ley se computan como hábiles (art. 21 de la Ley; el art. 11 fr. VII del Reglamento lo dice expresamente para el pago).
