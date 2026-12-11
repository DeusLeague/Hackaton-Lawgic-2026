# Reporte de cobertura de lectura (Fase 1)

Índice artículo → página: `docs/indice_articulos.md`. Barrido de palabras clave con página: `docs/barrido.md`
(generados por `scripts/indexar.py`; palabras: requer, plazo, dos meses, subsan, manifiest, oposición,
anterioridad, impedimento, suspens, prioridad, personalidad, mandatario, alegatos, abandon, desist, tarifa).

## Leídos íntegros
**Ley (LFPPI, DOF 13-11-2026)**
- Arts. 8 a 31 (pp. 7–11): reglas generales, promociones, firma, pago, domicilio y correo, Gaceta, notificaciones,
  cómputo de plazos (art. 21), representación y Registro General de Poderes.
- Arts. 168 a 181 (pp. 46–52): marcas, signos registrables, impedimentos del art. 173 (todas las fracciones y los
  párrafos finales: distintividad adquirida, consentimiento, art. 237), arts. 174 a 178, colectivas 179 a 181.
- Arts. 209 (final) a 240 (pp. 58–64): registro de marcas, solicitud, prioridad, publicación, oposición, examen de
  forma y fondo, plazo inicial y adicional, nuevo trámite, suspensión, alegatos, resolución, título, uso, renovación.
- Arts. 327 Quater (final) a 329 (p. 85): sólo para ubicar el Título Sexto.
- Transitorios del decreto DOF 03-04-2026 (pp. 115–117), incluido el segundo.

**Reglamento (DOF 28-04-2026)**
- Arts. 1 a 40 (pp. 1–8): disposiciones generales, cómputo (arts. 7 y 8), inhábiles (art. 9), requisitos de toda
  promoción (art. 11), presentación, desistimiento, inscripciones, notificaciones y surtimiento (arts. 24 a 28).
- Arts. 83 a 126 (pp. 16–22): capítulo de marcas completo (consentimiento 88–91, clasificación 94, solicitud 105–108,
  prioridad 111, oposición 113–114, examen 115–117, renovación y uso 119–121).

## Sólo por barrido (palabra clave → revisado el contexto, no leído íntegro)
- Ley arts. 1–7 y 32–167 (patentes, modelos, diseños, secretos): hits de plazo, prioridad, abandono, requerimiento
  y tarifa ajenos a marcas.
- Ley arts. 182–208 (marcas de certificación, notoriedad y fama, avisos y nombres comerciales): hits en 191, 193, 195
  (impedimento/requerimiento de declaratoria de notoriedad), fuera del trámite de registro.
- Ley arts. 241–410 (licencias, nulidad, caducidad, declaraciones administrativas, infracciones): hits de plazo,
  alegatos, suspensión y oposición propios de procedimientos contenciosos.
- Reglamento arts. 41–82 y 127–202: patentes, denominaciones de origen, procedimientos contenciosos.

## Resultado
12 requerimientos (10 piden respuesta, 2 informativos), 137 citas literales verificadas por `tests/test_citas.py`.
"Mandatario" no aparece en ninguna de las dos fuentes (la Ley usa "persona representante legal o apoderada").
