# ¿Qué generaliza un predictor de temperatura crítica?

Auditoría reproducible de SuperCon · 25 de diciembre de 2026 · [Nota breve](NOTE.md) · [Figuras](LECTURA.html) · [Visor](visor.html)

## Resultado principal

En 21 263 registros de SuperCon distribuidos por UCI, ExtraTrees tuvo un error absoluto medio (MAE) de **5,09 K** al separar filas al azar (A), **5,25 K** al reservar composiciones completas (G) y **24,27 K** al excluir una familia química cada vez (F). En la primera evaluación, el 37,1 % de los registros de prueba tenía la misma composición en entrenamiento. El mayor aumento se produjo al retirar familias completas.

El incremento G − A fue de 0,16 [0,09 a 0,24] K y F − G de 19,01 [18,39 a 19,70] K. A igual número de filas de entrenamiento, retirar la familia elevó el MAE en 18,55 [17,90 a 19,24] K. Los corchetes indican intervalos condicionales del 95 % por composición. El tamaño de entrenamiento por sí solo no explica el resultado. La definición de los grupos, la cobertura de análogos y la mezcla de temperaturas también cambian.

| Contraste | Δ MAE en K [95 %] | Lectura |
| --- | ---: | ---: |
| G − A | 0,16 [0,09 a 0,24] | deterioro |
| F − G | 19,01 [18,39 a 19,70] | deterioro |
| Sin familia − mixto, igualados | 18,55 [17,90 a 19,24] | deterioro |

Δ positivo significa más error en el primer término. El MAE, la raíz del error cuadrático medio (RMSE) y el sesgo se expresan en kelvin. Todas las cifras principales usan la semilla 173. Los resultados concatenan predicciones de prueba, con el mismo peso para cada fila. La media macro otorga el mismo peso a cada una de las ocho familias.

## Muestra y mediciones repetidas

Fuente de datos y atribución — K. Hamidieh (2018), [Superconductivty Data, UCI 464](https://doi.org/10.24432/C53P47), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Esta auditoría deriva fracciones, particiones y predicciones de la distribución de SuperCon. [Procedencia y bibliografía](DATA.md) · [Protocolo congelado](PROTOCOL.md) · [Reproducción](README.md).

El [estudio de origen](https://arxiv.org/abs/1803.10260) documenta que la limpieza previa retiró, entre otros, valores ausentes o cero y aproximó ciertas cantidades de oxígeno. Esta edición describe materiales seleccionados con Tc registrada. Carece de la información necesaria para distinguir observaciones independientes, transiciones de fases diferentes y errores de transcripción.

Se leyeron las cantidades de H a Rn de `unique_m.csv`. La secuencia de temperaturas de `train.csv` coincidió completa. Se excluyeron 0 filas por datos inválidos. Tc cubrió de 0,00021 a 185 K. Cada composición se representó por sus fracciones atómicas, redondeadas a ocho decimales y renormalizadas. Las 81 características precalculadas de UCI, los nombres y los identificadores quedaron fuera del modelo.

- 15 164 claves entre 21 263 filas. Hay 6 099 filas adicionales después de la primera por clave y 70 después de la primera por par (clave, Tc).
- 2 422 claves tienen más de una fila, reúnen 8 521 registros y alcanzan un máximo de 110 registros por clave. En 2 375 claves se observan temperaturas discrepantes.
- Entre claves repetidas, el rango máximo menos mínimo de Tc tiene mediana 2,19 K, percentil 90 de 21,30 K y máximo 125,00 K. Una fórmula redondeada puede representar varias condiciones físicas. El recuento de pares tampoco identifica la procedencia de un registro.

## Diseños y control de la información

Cada fila aporta una predicción de prueba en cada diseño. Las particiones se construyen sin consultar Tc. A reparte filas en cinco pliegues. G hace lo mismo sobre las claves ordenadas y conserva juntas sus filas. F reserva una familia completa por pliegue. Los tamaños de entrenamiento primarios fueron 17 010–17 011 filas en A, 16 778–17 196 en G y 10 731–21 020 en F.

El primer criterio aplicable determina la familia. Se evalúan en orden Cu con O, Fe con As/P/Sb/Bi, Fe con Se/Te/S, los demás con O, los demás con S/Se/Te, los restantes con B/C/N, elementos simples aún sin asignar y resto. Las ocho clases están representadas. El orden ubica, por ejemplo, un oxipnicturo de hierro antes que otros oxigenados, salvo presencia de Cu y O. La clase residual y las clases amplias pueden reunir mecanismos dispares. Una sustitución pequeña puede cruzar una frontera de familia.

Las fracciones se calculan por fila. ExtraTrees recibe 86 entradas, 48 árboles, todas las variables candidatas por división y un mínimo de dos muestras por hoja. Los parámetros se fijaron antes de medir rendimiento. No se ajustaron transformaciones ni hiperparámetros sobre la prueba. Cada mediana y cada bosque se ajustaron en su entrenamiento. El vecino usa la mediana de entrenamiento de la clave más próxima, con desempate por clave ordenada a doce decimales. La distancia de variación total es la mitad de la suma de diferencias absolutas de fracciones. Se calcula en bloques y se restringe la elección a las claves de entrenamiento. En el nulo se permutaron las etiquetas una sola vez con semilla 4107 y se evaluó contra esas etiquetas permutadas.

## Solapamiento y proximidad

| Diseño | Filas | Claves | Misma clave | Mismo par | Mediana distancia | ≤ 0,01 | ≤ 0,05 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 21 263 | 15 164 | 7 879 | 97 | 0,00209 | 69,9 % | 90,0 % |
| G | 21 263 | 15 164 | 0 | 0 | 0,00714 | 58,3 % | 85,1 % |
| F | 21 263 | 15 164 | 0 | 0 | 0,31250 | 1,6 % | 4,4 % |

En A, 37,1 % de las filas de prueba tiene una clave en entrenamiento y 0,5 % también el mismo Tc. Aquí se cuentan filas de prueba expuestas, por lo que una pareja repartida entre dos pliegues puede contribuir dos veces. En G y F se verificó la separación de claves. Una distancia de 0,01 equivale a redistribuir un punto porcentual de la fracción total. Esta medida trata todas las sustituciones con la misma magnitud por igual, sin noción de similitud electrónica.

| Distancia a entrenamiento | A · n / MAE | G · n / MAE | F · n / MAE |
| --- | ---: | ---: | ---: |
| Clave idéntica | 7 879 / 4,71 | 0 / — | 0 / — |
| Distinta hasta 0,01 | 6 988 / 5,56 | 12 405 / 5,49 | 341 / 1,30 |
| Más de 0,01 hasta 0,05 | 4 280 / 5,14 | 5 691 / 5,09 | 597 / 2,67 |
| Más de 0,05 | 2 116 / 4,88 | 3 167 / 4,62 | 20 325 / 25,29 |

Cada banda contiene filas diferentes según el diseño. Para comparar las mismas filas, la siguiente tabla fija los subconjuntos según A.

| Coincidencia en A | Filas | MAE A | MAE G | MAE F |
| --- | ---: | ---: | ---: | ---: |
| Sí | 7879 | 4,71 | 5,28 | 25,17 |
| No | 13384 | 5,32 | 5,24 | 23,74 |

En las filas expuestas en A, pasar a G cambia el MAE en 0,57 K. En las demás, el cambio es de -0,08 K. G elimina la coincidencia exacta y aún deja un 58,3 % a distancia ≤ 0,01. La diferencia G − A recoge cambios en la disponibilidad de réplicas y vecinos, el reparto y los tamaños de los pliegues. Incluso una clave compartida puede ser difícil de predecir si las mediciones discrepan. La evidencia demuestra solapamiento de características y en algunos casos coincidencia de pares. No establece que una etiqueta de prueba se usara para ajustar el predictor ni que todas las repeticiones sean copias.

## Modelos y estabilidad

| Diseño | Modelo | MAE [95 %] | RMSE | Sesgo | R² |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | ExtraTrees | 5,09 [4,93 a 5,26] | 9,34 | 0,06 | 0,926 |
| A | Mediana | 27,51 [26,79 a 28,26] | 37,18 | -14,46 | -0,178 |
| A | Vecino | 5,52 [5,35 a 5,71] | 10,89 | 0,46 | 0,899 |
| A | Nulo | 31,09 [30,77 a 31,40] | 37,83 | -0,05 | -0,219 |
| G | ExtraTrees | 5,25 [5,10 a 5,41] | 9,49 | 0,04 | 0,923 |
| G | Mediana | 27,53 [26,81 a 28,29] | 37,24 | -14,55 | -0,182 |
| G | Vecino | 5,97 [5,78 a 6,18] | 11,47 | 0,37 | 0,888 |
| G | Nulo | 30,88 [30,58 a 31,19] | 37,50 | -0,51 | -0,199 |
| F | ExtraTrees | 24,27 [23,60 a 25,00] | 35,78 | -19,86 | -0,091 |
| F | Mediana | 37,22 [36,45 a 38,04] | 46,80 | -17,94 | -0,867 |
| F | Vecino | 27,69 [26,89 a 28,58] | 40,71 | -14,22 | -0,412 |
| F | Nulo | 29,85 [29,57 a 30,14] | 36,39 | -2,42 | -0,129 |

El sesgo es la diferencia media entre predicción y referencia. R² toma como referencia la media del objetivo del conjunto evaluado y puede ser negativo. En F, el bosque reduce el MAE frente a la mediana de entrenamiento y al vecino, pero su R² de -0,091 indica más error cuadrático que la media global de prueba. Esta última emplea las etiquetas de evaluación y solo sirve como referencia retrospectiva. El nulo rompe la asociación fila a fila. Su error mide la tarea artificial y una única permutación no proporciona un valor p.

| Diseño | MAE por fila [95 %] | MAE macro [95 %] | Rango por semilla |
| --- | ---: | ---: | ---: |
| A | 5,09 [4,93 a 5,26] | 3,13 [2,93 a 3,37] | 5,03–5,09 |
| G | 5,25 [5,10 a 5,41] | 3,48 [3,24 a 3,75] | 5,25–5,28 |
| F | 24,27 [23,60 a 25,00] | 13,62 [13,25 a 14,04] | 23,56–24,27 |

| Semilla | MAE A | MAE G | MAE F | G − A | F − G |
| --- | ---: | ---: | ---: | ---: | ---: |
| 173 | 5,09 | 5,25 | 24,27 | 0,16 | 19,01 |
| 947 | 5,06 | 5,27 | 23,56 | 0,21 | 18,28 |
| 2027 | 5,03 | 5,28 | 23,87 | 0,25 | 18,59 |

Las semillas 173, 947 y 2027 cambian reparto y bosque en A y G. En F solo cambia el bosque. Los intervalos percentiles del 95 % corresponden a 1000 remuestreos de composiciones, con reemplazo dentro de cada familia y todas sus filas juntas, semilla 6021. Las mismas extracciones se usan al restar errores. Son intervalos descriptivos condicionales a predicciones fijas, con dependencia entre pliegues, sin ajuste por comparaciones múltiples. No cubren la selección del archivo, nuevos entrenamientos ni la llegada de familias no observadas.

## Heterogeneidad de la transferencia

| Familia | Filas | Claves | MAE A [95 %] | MAE G [95 %] | MAE F [95 %] |
| --- | ---: | ---: | ---: | ---: | ---: |
| Total | 21 263 | 15 164 | 5,09 [4,93 a 5,26] | 5,25 [5,10 a 5,41] | 24,27 [23,60 a 25,00] |
| Cu–O | 10 532 | 7 510 | 8,26 [7,98 a 8,53] | 8,25 [8,00 a 8,53] | 41,19 [40,21 a 42,22] |
| Fe–pnictógeno | 1 432 | 997 | 4,51 [4,17 a 4,88] | 5,43 [5,02 a 5,86] | 11,50 [10,79 a 12,28] |
| Fe–calcógeno | 321 | 243 | 3,36 [2,30 a 4,91] | 3,36 [2,53 a 4,45] | 9,26 [8,08 a 10,58] |
| Otros con O | 793 | 506 | 2,79 [2,30 a 3,50] | 3,09 [2,60 a 3,77] | 26,68 [25,38 a 28,28] |
| Otros S/Se/Te | 1 084 | 783 | 1,12 [0,86 a 1,58] | 1,46 [1,12 a 1,99] | 4,40 [4,00 a 4,94] |
| Otros B/C/N | 1 933 | 1 273 | 2,22 [1,92 a 2,57] | 2,47 [2,15 a 2,77] | 10,13 [8,84 a 11,55] |
| Elementales | 243 | 46 | 1,63 [1,00 a 2,44] | 2,44 [1,24 a 4,29] | 2,39 [1,18 a 4,23] |
| Resto | 4 925 | 3 806 | 1,16 [1,08 a 1,26] | 1,33 [1,25 a 1,43] | 3,38 [3,23 a 3,53] |

| Familia | Δ G − A | Δ F − G | Δ igualado | Sesgo F | R² F |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cu–O | 0,00 [-0,12 a 0,12] | 32,94 [31,93 a 33,99] | 31,85 [30,85 a 32,94] | -40,19 | -1,492 |
| Fe–pnictógeno | 0,92 [0,58 a 1,30] | 6,07 [5,35 a 6,79] | 6,74 [5,99 a 7,51] | -6,99 | -0,363 |
| Fe–calcógeno | 0,00 [-0,52 a 0,40] | 5,90 [4,68 a 7,23] | 7,10 [5,80 a 8,53] | -7,83 | -0,236 |
| Otros con O | 0,31 [0,01 a 0,59] | 23,58 [22,32 a 25,06] | 23,18 [21,82 a 24,59] | 25,44 | -4,254 |
| Otros S/Se/Te | 0,34 [0,21 a 0,48] | 2,94 [2,64 a 3,25] | 2,76 [2,45 a 3,08] | 2,63 | -0,166 |
| Otros B/C/N | 0,25 [0,10 a 0,39] | 7,66 [6,50 a 8,98] | 7,69 [6,53 a 9,02] | -5,59 | -0,857 |
| Elementales | 0,81 [-0,04 a 2,26] | -0,05 [-0,12 a 0,02] | -0,07 [-0,30 a 0,04] | 0,34 | -0,841 |
| Resto | 0,17 [0,13 a 0,22] | 2,05 [1,90 a 2,19] | 2,19 [2,05 a 2,33] | 0,26 | -0,105 |

El intervalo de F − G queda por encima de cero en siete bloques. En elementales incluye cero, también en la comparación a tamaños iguales. En G − A, la diferencia es incierta en Cu–O, Fe–calcógeno y elementales. Las diferencias se calculan antes de redondear.

Cu–O reúne el 49,5 % de las filas y aporta el 85,8 % del incremento ponderado F − G. Fuera de ese bloque, la media ponderada del incremento es 5,35 K. Esta descomposición descriptiva adicional conserva los modelos originales. El sesgo de Cu–O en F es -40,19 K y el de otros con O es 25,44 K. Los errores de signo opuesto pueden compensarse al promediar. El número de claves, en especial en elementales, importa más para la precisión del intervalo que el recuento bruto de filas.

La cobertura de análogos varía entre familias. Las dos primeras columnas numéricas describen el solapamiento en A y las demás resumen la proximidad después de separar las claves.

| Familia | Misma clave A | Mismo par A | Mediana G | Mediana F | ≤ 0,01 en G | ≤ 0,01 en F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cu–O | 36,2 % | 2 | 0,00308 | 0,31008 | 76,4 % | 0,1 % |
| Fe–pnictógeno | 40,3 % | 0 | 0,00750 | 0,40000 | 60,1 % | 0,1 % |
| Fe–calcógeno | 31,8 % | 0 | 0,00817 | 0,20000 | 55,8 % | 0,3 % |
| Otros con O | 47,8 % | 0 | 0,01000 | 0,21481 | 53,5 % | 2,1 % |
| Otros S/Se/Te | 36,4 % | 8 | 0,01910 | 0,42857 | 37,3 % | 0,7 % |
| Otros B/C/N | 43,0 % | 22 | 0,01500 | 0,51000 | 43,5 % | 0,8 % |
| Elementales | 95,9 % | 0 | 0,00960 | 0,00800 | 54,3 % | 54,3 % |
| Resto | 31,4 % | 65 | 0,03000 | 0,26300 | 30,7 % | 3,2 % |

## Tamaño de entrenamiento y repetición

En cada pliegue G y familia presente en la prueba se entrenó un bosque sobre el entrenamiento de G sin esa familia. Otro recibió el mismo número de filas muestreadas sin reemplazo del entrenamiento de G, con acceso a su mezcla de familias. Ambos se evaluaron en las mismas filas de esa familia. No se comparte ninguna clave de prueba. Este diseño también retira el resto del pliegue G, de modo que sus predicciones difieren de F. El número de filas se iguala, pero pueden variar el número de claves y su proximidad.

| Familia | Filas de entrenamiento | Mixto | Sin familia | Δ MAE [95 %] |
| --- | ---: | ---: | ---: | ---: |
| Cu–O | 8535–8639 | 9,29 | 41,14 | 31,85 [30,85 a 32,94] |
| Fe–pnictógeno | 15616–16031 | 5,46 | 12,21 | 6,74 [5,99 a 7,51] |
| Fe–calcógeno | 16511–16945 | 3,31 | 10,42 | 7,10 [5,80 a 8,53] |
| Otros con O | 16137–16546 | 3,18 | 26,36 | 23,18 [21,82 a 24,59] |
| Otros S/Se/Te | 15885–16308 | 1,49 | 4,25 | 2,76 [2,45 a 3,08] |
| Otros B/C/N | 15327–15624 | 2,50 | 10,18 | 7,69 [6,53 a 9,02] |
| Elementales | 16581–17008 | 2,53 | 2,45 | -0,07 [-0,30 a 0,04] |
| Resto | 12785–13271 | 1,40 | 3,59 | 2,19 [2,05 a 2,33] |

El MAE conjunto fue 5,79 K en el entrenamiento mixto y 24,34 K al retirar la familia. El contraste igualado usa una muestra por pliegue y familia con semilla 831. Su incertidumbre deja fija esa extracción. Los índices y sus resúmenes se reconstruyen con el código y las huellas de [folds.csv](results/folds.csv).

Al reducir cada clave a una mediana y asignarle un voto, cambia tanto la unidad de evaluación como el ajuste. G y F conservan la separación original. La agregación se hace dentro de cada lado de la partición dado que la clave completa permanece junta.

| Familia | MAE G | MAE F | Δ F − G [95 %] |
| --- | ---: | ---: | ---: |
| Total | 5,09 | 23,36 | 18,27 [17,93 a 18,62] |
| Cu–O | 8,10 | 39,54 | 31,44 [30,80 a 32,16] |
| Fe–pnictógeno | 5,26 | 11,36 | 6,09 [5,52 a 6,73] |
| Fe–calcógeno | 3,08 | 10,22 | 7,14 [6,02 a 8,28] |
| Otros con O | 3,61 | 29,01 | 25,40 [23,90 a 26,85] |
| Otros S/Se/Te | 1,28 | 5,34 | 4,06 [3,82 a 4,32] |
| Otros B/C/N | 2,18 | 8,71 | 6,52 [6,00 a 7,06] |
| Elementales | 2,24 | 2,06 | -0,18 [-0,33 a -0,05] |
| Resto | 1,21 | 3,51 | 2,31 [2,17 a 2,44] |

En elementales el contraste cambia de lectura al dar el mismo peso a cada una de las 46 claves. La sensibilidad presenta una pequeña mejora, mientras que el análisis por fila deja el signo incierto. Ninguno de los otros siete bloques cambia el sentido del deterioro.

## Controles químicos predefinidos

| Fórmula | Bloque | Filas | Tc UCI | A | G | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pb | Elementales | 9 | 7,19 | 7,19 | 7,22 | 7,20 |
| Nb | Elementales | 16 | 9,19 | 9,02 | 9,12 | 9,18 |
| YBa2Cu3O7 | Cu–O | 110 | 89,85 | 85,39 | 89,12 | 27,18 |
| La1.85Sr0.15CuO4 | Cu–O | 53 | 36,00 | 35,74 | 35,73 | 7,57 |
| LaFeAsO0.89F0.11 | Fe–pnictógeno | 15 | 27,10 | 26,26 | 23,43 | 16,73 |
| Ba0.6K0.4Fe2As2 | Fe–pnictógeno | 11 | 37,00 | 35,62 | 34,44 | 15,23 |

Se muestran medianas en K de las mediciones y de las predicciones ExtraTrees fuera de muestra por composición. Pb y Nb son referencias convencionales BCS, las dos fórmulas Cu–O son cupratos y las dos con Fe–As son pnicturos. Cada una pasó el control de asignación. Por ejemplo, para YBa2Cu3O7 la mediana registrada es 89,85 K. El modelo estima 89,12 K en G y 27,18 K al retirar Cu–O. La tabla ilustra interpolación y transferencia en seis ejemplos fijados con antelación. Las referencias físicas se detallan en [DATA.md](DATA.md). No se estimó un mecanismo a partir de las clases ni se añadió la literatura al entrenamiento.

## Interpretación y límites

La elección del diseño depende de la pregunta. A mide la predicción de otra fila en una mezcla que admite composiciones conocidas. G es más pertinente para una composición nueva dentro de series representadas. F exige extrapolar a particiones químicas enteras. El cambio de cobertura se ve en la distancia mediana, de 0,00714 en G a 0,31250 en F. La degradación persiste con tamaños iguales y al dar una sola observación a cada composición. La brecha F − G no cuantifica fuga de etiquetas.

La evaluación es retrospectiva. La distribución seleccionada y la ausencia de estructura cristalina, presión, preparación, fecha y referencia experimental limitan la interpretación física. La división química no garantiza independencia entre laboratorios o artículos. Un estudio prospectivo tendría que fijar series y periodos de prueba, controlar procedencia e incorporar mediciones negativas para estudiar la aparición de superconductividad. Estos resultados se refieren al predictor y las familias definidos aquí.

## Trazabilidad

El [registro de ejecución](README.md) explica cómo regenerar y verificar los archivos. [Métricas completas](results/metrics.csv) incluye resultados por familia, predictor y semilla. [Proximidad](results/near.csv), [estabilidad](results/stability.csv), [contrastes](results/contrast.csv), [predicciones](results/predictions.csv) y [claves](results/keys.csv) permiten auditar los cálculos. Véase el [registro de desviaciones](DEVIATIONS.md).
