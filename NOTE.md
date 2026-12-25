# ¿Cuánto cambia la predicción de Tc al retirar una familia química?

Nota de investigación · 25 de diciembre de 2026

## Resumen

En 21 263 registros de SuperCon distribuidos por UCI, ExtraTrees tuvo un error absoluto medio (MAE) de **5,09 K** al separar filas al azar (A), **5,25 K** al reservar composiciones completas (G) y **24,27 K** al excluir una familia química cada vez (F). En la primera evaluación, el 37,1 % de los registros de prueba tenía la misma composición en entrenamiento. El mayor aumento se produjo al retirar familias completas.

## Diseño

La unidad primaria fue una fila con temperatura registrada. Se normalizaron las cantidades de 86 elementos, se redondearon las fracciones a ocho decimales y se identificaron 15 164 composiciones. Cada diseño predijo las mismas filas una sola vez fuera de entrenamiento. A separó filas y G separó composiciones en cinco pliegues. F excluyó cada uno de ocho bloques definidos por presencia de elementos. ExtraTrees usó 48 árboles, un mínimo de dos filas por hoja y únicamente las fracciones. Se evaluaron tres semillas. El remuestreo pareado de 1000 réplicas mantuvo juntas las filas de cada composición dentro de su familia.

| Diseño | MAE por fila [95 %] | MAE macro [95 %] | Rango por semilla |
| --- | ---: | ---: | ---: |
| A | 5,09 [4,93 a 5,26] | 3,13 [2,93 a 3,37] | 5,03–5,09 |
| G | 5,25 [5,10 a 5,41] | 3,48 [3,24 a 3,75] | 5,25–5,28 |
| F | 24,27 [23,60 a 25,00] | 13,62 [13,25 a 14,04] | 23,56–24,27 |

## Resultados

El incremento G − A fue de 0,16 [0,09 a 0,24] K y F − G de 19,01 [18,39 a 19,70] K. A igual número de filas de entrenamiento, retirar la familia elevó el MAE en 18,55 [17,90 a 19,24] K. Los corchetes indican intervalos condicionales del 95 % por composición. El tamaño de entrenamiento por sí solo no explica el resultado. La definición de los grupos, la cobertura de análogos y la mezcla de temperaturas también cambian.

De 7 879 coincidencias de composición entre prueba y entrenamiento en A, 97 coincidieron además en la temperatura publicada. En G desaparecieron todas las claves compartidas, pero el 58,3 % de las filas conservó un vecino a distancia de variación total ≤ 0,01. En F esa fracción fue 1,6 %. Los MAE con etiquetas permutadas fueron 31,09 · 30,88 · 29,85 K en A, G y F, respectivamente.

Cu–O agrupó el 49,5 % de las filas. En ese bloque el MAE pasó de 8,25 K en G a 41,19 K en F. En Fe–pnictógeno pasó de 5,43 a 11,50 K. Con una mediana por composición, el contraste F − G siguió siendo de 18,27 [17,93 a 18,62] K.

## Alcance

El solapamiento observado permite reutilizar información de composiciones conocidas. Su frecuencia no mide por sí sola el optimismo del error. La transferencia a bloques ausentes fue heterogénea. Estas familias son aproximaciones químicas y el archivo ya selecciona superconductores, con estequiometrías a veces aproximadas. Los intervalos dejan fijos el ajuste y las familias. Para evaluar una serie química nueva conviene reservar series completas y documentar su distancia al entrenamiento. Un ensayo prospectivo requeriría además estructura, condiciones y trazabilidad experimental.

Fuente de datos y atribución — K. Hamidieh (2018), [Superconductivty Data, UCI 464](https://doi.org/10.24432/C53P47), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Esta auditoría deriva fracciones, particiones y predicciones de la distribución de SuperCon. [Procedencia y bibliografía](DATA.md) · [Protocolo congelado](PROTOCOL.md) · [Reproducción](README.md). [Informe y controles](INFORME.md).
