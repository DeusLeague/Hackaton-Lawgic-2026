# Correcciones de la auditoría (11-dic-2026)

Punto de partida: commit `70eb90c`. La auditoría completa (14 entregables, 39 .docx, 34 hallazgos) se hizo en una
sesión de ChatGPT y **no está en este repo**. Su commit de correcciones (`3e15868`) nunca se publicó: los diez
hallazgos prioritarios se corrigieron de nuevo aquí, a partir del dictamen. Cada uno tiene su prueba en
`tests/test_auditoria.py`.

**Regla común:** ante la duda, el escrito sale como borrador y la app dice por qué. Los motivos viven en
`motor/revision.py`; `motor/flujo.py` los junta con el verificador y decide si está «listo para firmar».

| # | Qué pasaba | Qué pasa ahora |
|---|---|---|
| 1 | El escrito salía listo para firmar con el plazo vencido. | Plazo vencido = rojo y borrador. El escrito ya no afirma que se presenta a tiempo. Se manda a la persona con un abogado ese mismo día, sin decirle que perdió su derecho. |
| 2 | Una frase reconocida tapaba otra obligación cercana (p. ej., el convenio de cotitularidad). | Cada obligación se revisa por separado, también dentro de la misma oración y en los pedidos numerados. Lo que el catálogo no explica sale en rojo. La persona confirma que la lista está completa. |
| 3 | Sin fecha, se suponía que era hoy. Se aceptaban notificaciones futuras o anteriores al oficio. | Los campos quedan vacíos. Las fechas imposibles o que contradicen al oficio impiden firmar. |
| 4 | No se podía capturar la fecha de efectos que indica la Gaceta. | La app la pregunta (sí / no / no sé) y calcula con ella (art. 25 del Reglamento). |
| 5 | No se consideraba el transitorio del Reglamento y las alertas no impedían firmar. | Si la solicitud es anterior al 23-jul-2026 sale en borrador. Las alertas de régimen o de calendario también lo impiden. |
| 6 | El escrito afirmaba pagos y anexos sin confirmar. | La app pregunta si ya se pagó. Si no, el borrador lo marca como pendiente en lugar de afirmarlo. |
| 7 | La carta poder usaba siempre el supuesto de persona física y el proemio decía «por mi propio derecho». | Se pregunta quién firma y cómo acredita su representación. El proemio y la firma cambian según la respuesta. Una empresa no puede comparecer por propio derecho. |
| 8 | Se podían cambiar productos y el escrito declaraba que no hubo cambios. | Cada producto se compara con los de la solicitud original. Uno nuevo impide firmar y avisa del trámite nuevo (art. 227 de la Ley). |
| 9 | Una negativa, una renovación o un documento ajeno activaban rutas. Citar una oposición borraba otros hallazgos. | La app se detiene y lo explica. Un oficio que cita una oposición conserva todos sus hallazgos. |
| 10 | El verificador aceptaba artículos ajenos al caso, fechas numéricas imposibles y contradicciones. | En el escrito sólo valen los artículos de lo que se contesta. Se revisan varias fracciones, fechas numéricas, texto de relleno, expediente y titular contra el oficio, y el .docx final. |

También se corrigió que, al pegar un segundo oficio, se conservaran las respuestas del primero, y que una página sin texto
del PDF pasara sin aviso. El botón de respuestas de ejemplo sólo aparece con los oficios ficticios.

## Qué cambia en la demostración
El **oficio 1 ya no sale verde**: su plazo venció el 9-nov-2026 y su solicitud es anterior al Reglamento. Para mostrar el verde
está el **oficio 5** (solicitud del 3-ago-2026, vence el 25-ene-2027). Los oficios 2 y 3 siguen en amarillo y ahora
avisan, además, del cambio de reglamento.

Una prueba original (`test_oficio_1_verde_listo_para_firmar`) daba por bueno el hallazgo 1. Se cambió para usar el oficio 5;
el oficio 1 se prueba ahora como caso bloqueado.

## Pendiente de validar por Daniel
1. **Entrada en vigor del Reglamento.** Se publicó el 28-abr-2026 y entra en vigor «a los sesenta días hábiles siguientes»
   (transitorio primero). Con los inhábiles del IMPI da el 23-jul-2026; sin contar el 5 de mayo como inhábil, el 22. Se usa
   la más tardía.
2. **Solicitudes anteriores.** El transitorio tercero dice que los asuntos en trámite siguen con las reglas vigentes al
   presentarse. La app no tiene cargado el reglamento anterior: sólo advierte y manda con un abogado.
3. **Plazo vencido.** Se respetó la decisión de no mostrar el plazo adicional (art. 226 de la Ley): la app no lo menciona,
   pero dice que un abogado debe revisar si todavía se puede contestar. Falta confirmar si ese texto basta.
4. **Portal sin abrir.** Si la persona elige esta opción, el escrito sale en borrador hasta confirmar la fecha de corte
   (art. 26 del Reglamento).
5. **Comparación de productos.** La app pide que la persona diga de qué producto original viene cada uno; no puede
   decidir si jurídicamente está comprendido.

## Límites que siguen
- El lector trabaja con reglas. Un pedido sin ninguna palabra de obligación ni de omisión puede escaparse: por eso se pide
  confirmar la lista contra el oficio.
- Los demás hallazgos de la auditoría (24 de 34) no se atendieron aquí.
- **La app sigue siendo un prototipo.** No se recomienda usarla con requerimientos reales sin revisión de un abogado.
