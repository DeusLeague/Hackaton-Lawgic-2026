#!/bin/sh
# Uso: scripts/pags.sh archivo.txt desde hasta  → imprime páginas sin encabezados
awk -v a="$2" -v b="$3" '/^<<<PÁG [0-9]+>>>$/{split($0,x,/[ >]+/); n=x[2]+0} n>=a && n<=b' "$1" | grep -v -E '^(LEY FEDERAL DE PROTECCIÓN A LA PROPIEDAD INDUSTRIAL|REGLAMENTO DE LA LEY FEDERAL DE PROTECCIÓN A LA PROPIEDAD INDUSTRIAL|CÁMARA DE DIPUTADOS DEL H. CONGRESO DE LA UNIÓN|Secretaría General|Secretaría de Servicios Parlamentarios|Última Reforma DOF 13-11-2026|Nuevo Reglamento DOF 28-04-2026|[0-9]+ de [0-9]+|) *$'
