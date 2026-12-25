# Datos, atribución y límites de procedencia

Kam Hamidieh (2018). [Superconductivty Data](https://doi.org/10.24432/C53P47). UCI Machine Learning Repository, conjunto 464. Se conserva el título escrito por el repositorio. Su [ficha](https://archive.ics.uci.edu/dataset/464/superconductivty%2Bdata) distribuye los datos bajo [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). La atribución y la licencia corresponden a esta distribución. No se atribuye la misma licencia a otras versiones de NIMS. No hay afiliación ni aval de UCI, NIMS o el autor.

Se obtuvo el [ZIP público](https://archive.ics.uci.edu/static/public/464/superconductivty+data.zip) el 25 de diciembre de 2026 UTC. El nombre local es input/uci464.zip, de 8 300 005 bytes. Su versión queda fijada por contenido en sources.json y PROTOCOL.md. El servidor no proporcionó Content-Length. La ficha anunciaba 7,9 MB. Se impuso un límite previo de 12 000 000 bytes, con comprobación en cada bloque antes de escribirlo. El ZIP se conserva sin modificar y se lee directamente, sin extraer los CSV al disco. El registro de descarga está en evidence/downloads.jsonl.

La [descripción metodológica de Hamidieh](https://arxiv.org/abs/1803.10260), apartado de preparación de datos, identifica SuperCon, de NIMS, como origen. [Artículo publicado](https://www.sciencedirect.com/science/article/abs/pii/S0927025618304877). La preparación previa incluyó correcciones, exclusiones de Tc cero o ausente, aproximación de estequiometrías de oxígeno variables y exclusión de elementos por encima de Rn y de filas repetidas según el criterio del autor. La clave de fracciones de esta auditoría puede reunir textos distintos y diferentes mediciones. Un mismo vector puede ocultar cambios de fase, presión, síntesis, oxigenación o redondeo. No se reconstruyeron identificadores de artículos originales, muestras ni fechas.

Transformaciones locales sobre unique_m.csv: normalización de cantidades, clave de composición, clasificación química, particiones y remuestreo, predicciones de validación y agregados. train.csv solo se usó para verificar la secuencia de temperaturas. La tabla de predicciones y las visualizaciones son resultados derivados de esta auditoría. Los datos originales conservan su licencia. Las dependencias de software mantienen sus licencias en los paquetes instalados.

## Referencias de los controles

Se emplean como comprobaciones químicas e ilustraciones del comportamiento predictivo. Los valores de comparación son las mediciones de UCI, sin imponer desde artículos un Tc o una fase únicos.

- Convencionales BCS, entendidos en sentido amplio de emparejamiento mediado por fonones, sin asumir el límite de acoplamiento débil. [Pb, espectros de fonones](https://doi.org/10.1103/PhysRev.178.897) y [Nb, campos críticos](https://doi.org/10.1103/PhysRevB.24.1200).
- Cupratos. [Serie YBa₂Cu₃O₇₋ₓ](https://doi.org/10.1103/PhysRevB.36.226) y [La₁.₈₅Sr₀.₁₅CuO₄](https://doi.org/10.1103/PhysRevB.35.6716).
- Pnicturos. [LaFeAsO con F](https://pubs.acs.org/jacsat/article/130/11/3296/880987/Iron-Based-Layered-Superconductor-La-O1-xFx-FeAs-x) y [Ba₁₋ₓKₓFe₂As₂](https://doi.org/10.1103/PhysRevLett.101.107006).
