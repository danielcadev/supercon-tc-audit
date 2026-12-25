# Registro de decisiones y desviaciones

Fecha de cierre del protocolo en UTC según el reloj local del sistema en evidence/frozen.utc. La suma SHA-256 se guardó y se quitó el permiso de escritura al protocolo antes de calcular resultados. Previamente se consultaron la ficha pública, la procedencia, los encabezados y tamaños de los archivos, la bibliografía y el entorno de ejecución.

## Análisis especificado

No hubo cambios de fuente, población, claves, reglas de familia, exclusión, predictores, semillas, pliegues, controles, estimando primario o criterio de lectura. Las ocho familias tuvieron datos y los seis controles tuvieron coincidencia. Las lecturas de resultados intermedios se hicieron después del cierre del protocolo y no se usaron para ajustar parámetros.

- Las distancias se calcularon por bloques mediante uno menos la suma de los mínimos de las dos fracciones normalizadas. Para desempatar se redondeó a doce decimales. La distancia almacenada se calculó directamente como media norma L1. El código contrasta una muestra determinista de vecinos en cada pliegue mediante cálculo directo.
- El generador del remuestreo recorre familias en orden y extrae índices en lotes de 25 réplicas. El agregado suma errores y tamaños de esos mismos sorteos. Esto preserva la dependencia de las diferencias pareadas. La sensibilidad de una mediana por composición usa una sola predicción por clave.
- La muestra mixta se ordena por índice tras extraerla sin reemplazo. El control nulo emplea la semilla primaria del bosque y su propio vector de etiquetas permutado. En los archivos de resultados, cada bloque incluye la misma secuencia de filas originales.

## Descripciones adicionales

Para interpretar el peso de Cu–O se descompuso aritméticamente el cambio F − G en su contribución y la media ponderada de las demás familias. Se decidió incluir esta descripción tras conocer los tamaños y resultados. No se entrenó un modelo nuevo ni se aplicó otra regla de decisión. Se incluyen también intervalos de MAE para referencias, sensibilidades y semillas secundarias. La selección por texto del visor es exploratoria y no recibe intervalos.
