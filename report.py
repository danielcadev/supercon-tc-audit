"""Generate the linked, offline artifacts and two research reports."""
from compute import summarize, FAMILIES, SEEDS, CONTROLS, Path, np, json
out,D,names=summarize()
I=out['info']
def val(x,k=2):
    if x is None:return '—'
    if round(float(x),k)==0:x=0
    return f'{x:,.{k}f}'.replace(',',' ').replace('.',',')
def pct(v):return val(v*100,1)+' %'
def interval(r,key='mae'):
    return f"{val(r[key])} [{val(r['low'])} a {val(r['high'])}]"
def one(which,**kwargs):
    return next(r for r in out[which] if all(r[k]==v for k,v in kwargs.items()))
def met(d,b=-1,m='ET',s=173):return one('metrics',block=b,design=d,model=m,seed=s)
def near(d,b=-1):return one('near',block=b,design=d,seed=173)
def gap(diff,b=-1,m='ET'):return one('contrast',block=b,diff=diff,model=m)
def ci(diff,b=-1,m='ET'):return interval(gap(diff,b,m),'estimate')
def direction(diff,b=-1):
    r=gap(diff,b)
    return 'deterioro' if r['low']>0 else 'mejora' if r['high']<0 else 'señal incierta'
def md(head,rows):
    line=lambda row:'| '+' | '.join(map(str,row))+' |'
    return '\n'.join([line(head),line(['---']+['---:']*(len(head)-1)),*map(line,rows)])
blocks=list(range(8));labels=['Total']+FAMILIES
designs={'A':'Por fila','G':'Por composición','F':'Sin la familia','mixed':'Mixto','excluded':'Sin familia, igualado'}
models={'ET':'ExtraTrees','NN':'Vecino','Median':'Mediana','Null':'Nulo','Collapsed':'Mediana por clave · ET'}
allblocks=[-1]+blocks
total=I['rows']; alln=val(total,0);nkeys=val(I['keys'],0)
a,g,f=[val(met(d)['mae']) for d in 'AGF']
mix,exc=[val(met(d)['mae']) for d in ['mixed','excluded']]
share=pct(near('A')['same']/total); pair=pct(near('A')['pair']/total)
w=near('A',0)['n']/total
contribution=w*gap('F-G',0)['estimate']/gap('F-G')['estimate']
without=(gap('F-G')['estimate']-w*gap('F-G',0)['estimate'])/(1-w)
def metricrow(r):
    return [interval(r),val(r['rmse']),val(r['bias']),val(r['r2'],3)]
def cover(r):
    return [val(r['n'],0),val(r['keys'],0),val(r['same'],0),val(r['pair'],0),val(r['median'],5),pct(r['upto01']),pct(r['upto05'])]
def ctrl(name,d):
    return one('controls',control=name,design=d)
def controlrows():
    for name in CONTROLS:
        r=ctrl(name,'A')
        yield [name,FAMILIES[r['block']],r['n'],val(r['observed']),*[val(ctrl(name,d)['predicted']) for d in 'AGF']]
def stab(d,b):
    r=one('stability',design=d,block=b)
    return val(r['minimum'])+'–'+val(r['maximum'])
def macro(d):return interval(one('macro',design=d,model='ET'))
def part(d,b,i):return one('bins',design=d,block=b,band=i)
def segment(d,i):
    r=part(d,-1,i)
    return val(r['n'],0)+' / '+val(r['mae'])
def subgroup(i):return one('subset',block=-1,same=i)
def macrotable():
    return md(['Diseño','MAE por fila [95 %]','MAE macro [95 %]','Rango por semilla'],[[d,interval(met(d)),macro(d),stab(d,-1)] for d in 'AGF'])
def gaps():
    return md(['Contraste','Δ MAE en K [95 %]','Lectura'],[[name,ci(diff),direction(diff)] for diff,name in [('G-A','G − A'),('F-G','F − G'),('excluded-mixed','Sin familia − mixto, igualados')]])
def tbl_fam():
    return md(['Familia','Filas','Claves','MAE A [95 %]','MAE G [95 %]','MAE F [95 %]'],[[labels[b+1],*cover(near('A',b))[:2],*[interval(met(d,b)) for d in 'AGF']] for b in allblocks])
def fm_gaps():
    return md(['Familia','Δ G − A','Δ F − G','Δ igualado','Sesgo F','R² F'],[[labels[b+1],ci('G-A',b),ci('F-G',b),ci('excluded-mixed',b),val(met('F',b)['bias']),val(met('F',b)['r2'],3)] for b in blocks])
def controls_md():
    return md(['Fórmula','Bloque','Filas','Tc UCI','A','G','F'],controlrows())
intro=f"""En {alln} registros de SuperCon distribuidos por UCI, ExtraTrees tuvo un error absoluto medio (MAE) de **{a} K** al separar filas al azar (A), **{g} K** al reservar composiciones completas (G) y **{f} K** al excluir una familia química cada vez (F). En la primera evaluación, el {share} de los registros de prueba tenía la misma composición en entrenamiento. El mayor aumento se produjo al retirar familias completas."""
interpret=f"""El incremento G − A fue de {ci('G-A')} K y F − G de {ci('F-G')} K. A igual número de filas de entrenamiento, retirar la familia elevó el MAE en {ci('excluded-mixed')} K. Los corchetes indican intervalos condicionales del 95 % por composición. El tamaño de entrenamiento por sí solo no explica el resultado. La definición de los grupos, la cobertura de análogos y la mezcla de temperaturas también cambian."""
origin="""Fuente de datos y atribución — K. Hamidieh (2018), [Superconductivty Data, UCI 464](https://doi.org/10.24432/C53P47), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Esta auditoría deriva fracciones, particiones y predicciones de la distribución de SuperCon. [Procedencia y bibliografía](DATA.md) · [Protocolo congelado](PROTOCOL.md) · [Reproducción](README.md)."""
note=f"""# ¿Cuánto cambia la predicción de Tc al retirar una familia química?

Nota de investigación · 25 de diciembre de 2026

## Resumen

{intro}

## Diseño

La unidad primaria fue una fila con temperatura registrada. Se normalizaron las cantidades de 86 elementos, se redondearon las fracciones a ocho decimales y se identificaron {nkeys} composiciones. Cada diseño predijo las mismas filas una sola vez fuera de entrenamiento. A separó filas y G separó composiciones en cinco pliegues. F excluyó cada uno de ocho bloques definidos por presencia de elementos. ExtraTrees usó 48 árboles, un mínimo de dos filas por hoja y únicamente las fracciones. Se evaluaron tres semillas. El remuestreo pareado de 1000 réplicas mantuvo juntas las filas de cada composición dentro de su familia.

{macrotable()}

## Resultados

{interpret}

De {val(near('A')['same'],0)} coincidencias de composición entre prueba y entrenamiento en A, {near('A')['pair']} coincidieron además en la temperatura publicada. En G desaparecieron todas las claves compartidas, pero el {pct(near('G')['upto01'])} de las filas conservó un vecino a distancia de variación total ≤ 0,01. En F esa fracción fue {pct(near('F')['upto01'])}. Los MAE con etiquetas permutadas fueron {' · '.join(val(met(d,m='Null')['mae']) for d in 'AGF')} K en A, G y F, respectivamente.

Cu–O agrupó el {pct(w)} de las filas. En ese bloque el MAE pasó de {val(met('G',0)['mae'])} K en G a {val(met('F',0)['mae'])} K en F. En Fe–pnictógeno pasó de {val(met('G',1)['mae'])} a {val(met('F',1)['mae'])} K. Con una mediana por composición, el contraste F − G siguió siendo de {ci('F-G',m='Collapsed')} K.

## Alcance

El solapamiento observado permite reutilizar información de composiciones conocidas. Su frecuencia no mide por sí sola el optimismo del error. La transferencia a bloques ausentes fue heterogénea. Estas familias son aproximaciones químicas y el archivo ya selecciona superconductores, con estequiometrías a veces aproximadas. Los intervalos dejan fijos el ajuste y las familias. Para evaluar una serie química nueva conviene reservar series completas y documentar su distancia al entrenamiento. Un ensayo prospectivo requeriría además estructura, condiciones y trazabilidad experimental.

{origin} [Informe y controles](INFORME.md).
"""
Path('NOTE.md').write_text(note)
import csv
with open('results/folds.csv') as csvfile: folds=list(csv.DictReader(csvfile))
def trrange(d):
    v=[int(r['n_train']) for r in folds if r['stage']==d and r['seed']=='173']
    return f'{val(min(v),0)}–{val(max(v),0)}'
def clrow(b):return [labels[b+1],*[val(met(d,b,'Collapsed')['mae']) for d in 'GF'],ci('F-G',b,'Collapsed')]
def mixrow(b):
    sub=[r for r in folds if r['stage']=='mixed' and int(r['block'])==b]
    v=[int(r['n_train']) for r in sub]
    return [labels[b+1],str(min(v))+'–'+str(max(v)),val(met('mixed',b)['mae']),val(met('excluded',b)['mae']),ci('excluded-mixed',b)]
report=f"""# ¿Qué generaliza un predictor de temperatura crítica?

Auditoría reproducible de SuperCon · 25 de diciembre de 2026 · [Nota breve](NOTE.md) · [Figuras](LECTURA.html) · [Visor](visor.html)

## Resultado principal

{intro}

{interpret}

{gaps()}

Δ positivo significa más error en el primer término. El MAE, la raíz del error cuadrático medio (RMSE) y el sesgo se expresan en kelvin. Todas las cifras principales usan la semilla 173. Los resultados concatenan predicciones de prueba, con el mismo peso para cada fila. La media macro otorga el mismo peso a cada una de las ocho familias.

## Muestra y mediciones repetidas

{origin}

El [estudio de origen](https://arxiv.org/abs/1803.10260) documenta que la limpieza previa retiró, entre otros, valores ausentes o cero y aproximó ciertas cantidades de oxígeno. Esta edición describe materiales seleccionados con Tc registrada. Carece de la información necesaria para distinguir observaciones independientes, transiciones de fases diferentes y errores de transcripción.

Se leyeron las cantidades de H a Rn de `unique_m.csv`. La secuencia de temperaturas de `train.csv` coincidió completa. Se excluyeron {len(I['excluded'])} filas por datos inválidos. Tc cubrió de {val(I['y_range'][0],5)} a {val(I['y_range'][1],0)} K. Cada composición se representó por sus fracciones atómicas, redondeadas a ocho decimales y renormalizadas. Las 81 características precalculadas de UCI, los nombres y los identificadores quedaron fuera del modelo.

- {nkeys} claves entre {alln} filas. Hay {val(I['extra'],0)} filas adicionales después de la primera por clave y {val(I['extra_pair'],0)} después de la primera por par (clave, Tc).
- {val(I['repeated'],0)} claves tienen más de una fila, reúnen {val(I['repeated_rows'],0)} registros y alcanzan un máximo de {I['max_repeat']} registros por clave. En {val(I['different'],0)} claves se observan temperaturas discrepantes.
- Entre claves repetidas, el rango máximo menos mínimo de Tc tiene mediana {val(I['repeat_ranges'][0])} K, percentil 90 de {val(I['repeat_ranges'][1])} K y máximo {val(I['repeat_ranges'][2])} K. Una fórmula redondeada puede representar varias condiciones físicas. El recuento de pares tampoco identifica la procedencia de un registro.

## Diseños y control de la información

Cada fila aporta una predicción de prueba en cada diseño. Las particiones se construyen sin consultar Tc. A reparte filas en cinco pliegues. G hace lo mismo sobre las claves ordenadas y conserva juntas sus filas. F reserva una familia completa por pliegue. Los tamaños de entrenamiento primarios fueron {trrange('A')} filas en A, {trrange('G')} en G y {trrange('F')} en F.

El primer criterio aplicable determina la familia. Se evalúan en orden Cu con O, Fe con As/P/Sb/Bi, Fe con Se/Te/S, los demás con O, los demás con S/Se/Te, los restantes con B/C/N, elementos simples aún sin asignar y resto. Las ocho clases están representadas. El orden ubica, por ejemplo, un oxipnicturo de hierro antes que otros oxigenados, salvo presencia de Cu y O. La clase residual y las clases amplias pueden reunir mecanismos dispares. Una sustitución pequeña puede cruzar una frontera de familia.

Las fracciones se calculan por fila. ExtraTrees recibe 86 entradas, 48 árboles, todas las variables candidatas por división y un mínimo de dos muestras por hoja. Los parámetros se fijaron antes de medir rendimiento. No se ajustaron transformaciones ni hiperparámetros sobre la prueba. Cada mediana y cada bosque se ajustaron en su entrenamiento. El vecino usa la mediana de entrenamiento de la clave más próxima, con desempate por clave ordenada a doce decimales. La distancia de variación total es la mitad de la suma de diferencias absolutas de fracciones. Se calcula en bloques y se restringe la elección a las claves de entrenamiento. En el nulo se permutaron las etiquetas una sola vez con semilla 4107 y se evaluó contra esas etiquetas permutadas.

## Solapamiento y proximidad

{md(['Diseño','Filas','Claves','Misma clave','Mismo par','Mediana distancia','≤ 0,01','≤ 0,05'],[[d,*cover(near(d))] for d in 'AGF'])}

En A, {share} de las filas de prueba tiene una clave en entrenamiento y {pair} también el mismo Tc. Aquí se cuentan filas de prueba expuestas, por lo que una pareja repartida entre dos pliegues puede contribuir dos veces. En G y F se verificó la separación de claves. Una distancia de 0,01 equivale a redistribuir un punto porcentual de la fracción total. Esta medida trata todas las sustituciones con la misma magnitud por igual, sin noción de similitud electrónica.

{md(['Distancia a entrenamiento','A · n / MAE','G · n / MAE','F · n / MAE'],[[s,*[segment(d,i) for d in 'AGF']] for i,s in enumerate(['Clave idéntica','Distinta hasta 0,01','Más de 0,01 hasta 0,05','Más de 0,05'])])}

Cada banda contiene filas diferentes según el diseño. Para comparar las mismas filas, la siguiente tabla fija los subconjuntos según A.

{md(['Coincidencia en A','Filas','MAE A','MAE G','MAE F'],[[('Sí' if j else 'No'),r['n'],*[val(r[d]) for d in 'AGF']] for j,r in [(1,subgroup(1)),(0,subgroup(0))]])}

En las filas expuestas en A, pasar a G cambia el MAE en {val(subgroup(1)['G']-subgroup(1)['A'])} K. En las demás, el cambio es de {val(subgroup(0)['G']-subgroup(0)['A'])} K. G elimina la coincidencia exacta y aún deja un {pct(near('G')['upto01'])} a distancia ≤ 0,01. La diferencia G − A recoge cambios en la disponibilidad de réplicas y vecinos, el reparto y los tamaños de los pliegues. Incluso una clave compartida puede ser difícil de predecir si las mediciones discrepan. La evidencia demuestra solapamiento de características y en algunos casos coincidencia de pares. No establece que una etiqueta de prueba se usara para ajustar el predictor ni que todas las repeticiones sean copias.

## Modelos y estabilidad

{md(['Diseño','Modelo','MAE [95 %]','RMSE','Sesgo','R²'],[[d,models[m],*metricrow(met(d,m=m))] for d in 'AGF' for m in ['ET','Median','NN','Null']])}

El sesgo es la diferencia media entre predicción y referencia. R² toma como referencia la media del objetivo del conjunto evaluado y puede ser negativo. En F, el bosque reduce el MAE frente a la mediana de entrenamiento y al vecino, pero su R² de {val(met('F')['r2'],3)} indica más error cuadrático que la media global de prueba. Esta última emplea las etiquetas de evaluación y solo sirve como referencia retrospectiva. El nulo rompe la asociación fila a fila. Su error mide la tarea artificial y una única permutación no proporciona un valor p.

{macrotable()}

{md(['Semilla','MAE A','MAE G','MAE F','G − A','F − G'],[[s,*[val(met(d,s=s)['mae']) for d in 'AGF'],*[val(met(i,s=s)['mae']-met(j,s=s)['mae']) for i,j in ['GA','FG']]] for s in SEEDS])}

Las semillas 173, 947 y 2027 cambian reparto y bosque en A y G. En F solo cambia el bosque. Los intervalos percentiles del 95 % corresponden a 1000 remuestreos de composiciones, con reemplazo dentro de cada familia y todas sus filas juntas, semilla 6021. Las mismas extracciones se usan al restar errores. Son intervalos descriptivos condicionales a predicciones fijas, con dependencia entre pliegues, sin ajuste por comparaciones múltiples. No cubren la selección del archivo, nuevos entrenamientos ni la llegada de familias no observadas.

## Heterogeneidad de la transferencia

{tbl_fam()}

{fm_gaps()}

El intervalo de F − G queda por encima de cero en siete bloques. En elementales incluye cero, también en la comparación a tamaños iguales. En G − A, la diferencia es incierta en Cu–O, Fe–calcógeno y elementales. Las diferencias se calculan antes de redondear.

Cu–O reúne el {pct(w)} de las filas y aporta el {pct(contribution)} del incremento ponderado F − G. Fuera de ese bloque, la media ponderada del incremento es {val(without)} K. Esta descomposición descriptiva adicional conserva los modelos originales. El sesgo de Cu–O en F es {val(met('F',0)['bias'])} K y el de otros con O es {val(met('F',3)['bias'])} K. Los errores de signo opuesto pueden compensarse al promediar. El número de claves, en especial en elementales, importa más para la precisión del intervalo que el recuento bruto de filas.

La cobertura de análogos varía entre familias. Las dos primeras columnas numéricas describen el solapamiento en A y las demás resumen la proximidad después de separar las claves.

{md(['Familia','Misma clave A','Mismo par A','Mediana G','Mediana F','≤ 0,01 en G','≤ 0,01 en F'],[[FAMILIES[b],pct(near('A',b)['same']/near('A',b)['n']),near('A',b)['pair'],*[val(near(d,b)['median'],5) for d in 'GF'],*[pct(near(d,b)['upto01']) for d in 'GF']] for b in blocks])}

## Tamaño de entrenamiento y repetición

En cada pliegue G y familia presente en la prueba se entrenó un bosque sobre el entrenamiento de G sin esa familia. Otro recibió el mismo número de filas muestreadas sin reemplazo del entrenamiento de G, con acceso a su mezcla de familias. Ambos se evaluaron en las mismas filas de esa familia. No se comparte ninguna clave de prueba. Este diseño también retira el resto del pliegue G, de modo que sus predicciones difieren de F. El número de filas se iguala, pero pueden variar el número de claves y su proximidad.

{md(['Familia','Filas de entrenamiento','Mixto','Sin familia','Δ MAE [95 %]'],[mixrow(b) for b in blocks])}

El MAE conjunto fue {mix} K en el entrenamiento mixto y {exc} K al retirar la familia. El contraste igualado usa una muestra por pliegue y familia con semilla 831. Su incertidumbre deja fija esa extracción. Los índices y sus resúmenes se reconstruyen con el código y las huellas de [folds.csv](results/folds.csv).

Al reducir cada clave a una mediana y asignarle un voto, cambia tanto la unidad de evaluación como el ajuste. G y F conservan la separación original. La agregación se hace dentro de cada lado de la partición dado que la clave completa permanece junta.

{md(['Familia','MAE G','MAE F','Δ F − G [95 %]'],[clrow(b) for b in allblocks])}

En elementales el contraste cambia de lectura al dar el mismo peso a cada una de las 46 claves. La sensibilidad presenta una pequeña mejora, mientras que el análisis por fila deja el signo incierto. Ninguno de los otros siete bloques cambia el sentido del deterioro.

## Controles químicos predefinidos

{controls_md()}

Se muestran medianas en K de las mediciones y de las predicciones ExtraTrees fuera de muestra por composición. Pb y Nb son referencias convencionales BCS, las dos fórmulas Cu–O son cupratos y las dos con Fe–As son pnicturos. Cada una pasó el control de asignación. Por ejemplo, para YBa2Cu3O7 la mediana registrada es {val(ctrl('YBa2Cu3O7','G')['observed'])} K. El modelo estima {val(ctrl('YBa2Cu3O7','G')['predicted'])} K en G y {val(ctrl('YBa2Cu3O7','F')['predicted'])} K al retirar Cu–O. La tabla ilustra interpolación y transferencia en seis ejemplos fijados con antelación. Las referencias físicas se detallan en [DATA.md](DATA.md). No se estimó un mecanismo a partir de las clases ni se añadió la literatura al entrenamiento.

## Interpretación y límites

La elección del diseño depende de la pregunta. A mide la predicción de otra fila en una mezcla que admite composiciones conocidas. G es más pertinente para una composición nueva dentro de series representadas. F exige extrapolar a particiones químicas enteras. El cambio de cobertura se ve en la distancia mediana, de {val(near('G')['median'],5)} en G a {val(near('F')['median'],5)} en F. La degradación persiste con tamaños iguales y al dar una sola observación a cada composición. La brecha F − G no cuantifica fuga de etiquetas.

La evaluación es retrospectiva. La distribución seleccionada y la ausencia de estructura cristalina, presión, preparación, fecha y referencia experimental limitan la interpretación física. La división química no garantiza independencia entre laboratorios o artículos. Un estudio prospectivo tendría que fijar series y periodos de prueba, controlar procedencia e incorporar mediciones negativas para estudiar la aparición de superconductividad. Estos resultados se refieren al predictor y las familias definidos aquí.

## Trazabilidad

El [registro de ejecución](README.md) explica cómo regenerar y verificar los archivos. [Métricas completas](results/metrics.csv) incluye resultados por familia, predictor y semilla. [Proximidad](results/near.csv), [estabilidad](results/stability.csv), [contrastes](results/contrast.csv), [predicciones](results/predictions.csv) y [claves](results/keys.csv) permiten auditar los cálculos. Véase el [registro de desviaciones](DEVIATIONS.md).
"""
Path('INFORME.md').write_text(report)
import html
def web(name):return Path('web/'+name).read_text()
def page(file,title,main,payload,js,viewer=False):
    link='<a href="LECTURA.html">Leer el estudio</a>' if viewer else '<a href="visor.html">Explorar predicciones</a>'
    data=json.dumps(payload,separators=(',',':'),ensure_ascii=False,allow_nan=False,default=lambda a:a.tolist()).replace('<','\\u003c')
    Path(file).write_text(f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>{title} · SuperCon</title><style>{web('style.css')}</style></head>
<body><nav><b><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M3 32H16Q21 32 21 20T27 8H37" fill="none" stroke="#00716c" stroke-width="4"/><circle cx="21" cy="20" r="5" fill="#a22c5d"/></svg><span>SuperCon · T<sub>c</sub></span></b>{link}</nav>
<main class="{'viewer' if viewer else 'article'}">{main}</main>
<footer><div>Datos de K. Hamidieh · UCI 464 · CC BY 4.0<br>DOI 10.24432/C53P47 · Análisis derivado · 25 dic 2026</div><a href="INFORME.md">Informe completo</a><a href="DATA.md">Fuente y licencia</a></footer>
<script>const payload={data};
{web('plot.js')}
{js}
</script></body></html>""")
def htmltable(head,rows):
    return '<div class="tbl" tabindex="0" role="region" aria-label="Tabla de resultados"><table><thead><tr>'+''.join('<th>'+html.escape(s)+'</th>' for s in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(s))+'</td>' for s in row)+'</tr>' for row in rows)+'</tbody></table></div>'
colors={'A':'#00716c','G':'#4855ad','F':'#a22c5d'}
figures=''.join(f"""<div class="panel" style="--series:{colors[d]}"><h3>{designs[d]} <span>{val(met(d)['mae'])} K</span></h3>
<canvas id="{d}" aria-label="{designs[d]}, MAE de {val(met(d)['mae'])} K" width="360" height="360"></canvas>
<small>MAE · 95 % de {val(met(d)['low'])} a {val(met(d)['high'])} K</small></div>""" for d in 'AGF')
bars=''.join(f"""<div class="bar" style="--series:{colors[d]}"><span>{designs[d]}</span><div><i style="width:{near(d)['upto01']*100}%"></i></div><b>{pct(near(d)['upto01'])}</b></div>""" for d in 'AGF')
reading=f"""<h1>¿Qué pasa cuando falta una familia química?</h1>
<p class="lead">El error absoluto medio al predecir la temperatura crítica pasa de {a} K al separar filas al azar a {f} K al retirar familias completas. Al reservar composiciones enteras, el error es de {g} K.</p>
<figure><div class="triplet">{figures}</div><figcaption>Las mismas {alln} mediciones de prueba con tres formas de dividir los datos. Cada punto compara la temperatura registrada con la predicción de ExtraTrees. La línea discontinua marca la igualdad. Los puntos más oscuros indican superposición. La escala es común.</figcaption></figure>
<section class="split"><div><h2>¿Había un vecino cercano?</h2><p>En la división por fila, {val(near('A')['same'],0)} registros de prueba comparten composición con entrenamiento. De ellos, {near('A')['pair']} también coinciden en temperatura. Al mantener cada composición en un solo pliegue desaparece el solapamiento exacto. Aun así, abundan los análogos cercanos.</p></div>
<figure class="panel"><h3>Filas con un vecino a distancia ≤ 0,01</h3><div class="comparison">{bars}</div><figcaption>La longitud completa representa el 100 %. Una distancia de 0,01 equivale a redistribuir un punto porcentual de las fracciones atómicas. Las coincidencias exactas cuentan como distancia cero.</figcaption></figure></section>
<section><h2>La media esconde diferencias entre familias</h2>
<p>Cu–O representa el {pct(w)} de la muestra y aporta el {pct(contribution)} del aumento del error al pasar de reservar composiciones a retirar familias. Al excluirlo, su sesgo medio llega a {val(met('F',0)['bias'])} K. En otros compuestos con oxígeno el sesgo es {val(met('F',3)['bias'])} K. El error absoluto conserva la magnitud de ambos fallos.</p>
{htmltable(['Familia','Filas','Por fila','Por composición','Sin familia','95 % sin familia'],[[labels[b+1],val(near('A',b)['n'],0),*[val(met(d,b)['mae']) for d in 'AGF'],val(met('F',b)['low'])+' a '+val(met('F',b)['high'])] for b in allblocks])}
<p class="hint">Error absoluto medio en K. Las familias se asignan por presencia de elementos en el orden de la tabla. El intervalo del 95 % remuestrea composiciones dentro de cada familia y mantiene fijas las predicciones.</p></section>
<section class="dark"><h2>¿Basta con igualar el tamaño del entrenamiento?</h2>
<p class="lead">En una comparación a igual número de filas, el error fue de {mix} K con una mezcla de familias y de {exc} K al retirar la familia evaluada.</p>
<p>La diferencia pareada fue {ci('excluded-mixed')} K. En ambos casos se mantuvieron fuera las composiciones de prueba. Al retirar la familia también cambian la cercanía de los ejemplos y la distribución de temperaturas. El contraste mide ese cambio conjunto.</p><a href="visor.html">Examinar el resultado por familia y modelo</a></section>
<section><h2>Seis composiciones de referencia</h2><p>Las medianas de las mediciones y las predicciones en K muestran cómo responde el modelo ante dos superconductores convencionales, dos cupratos y dos pnicturos.</p>
{htmltable(['Composición','Familia','Filas','Tc registrada','Por fila','Por composición','Sin familia'],controlrows())}
<p class="hint">Los controles se eligieron antes del análisis. Una misma composición declarada puede ocultar diferencias físicas entre muestras.</p></section>
<section class="split"><div><h2>Qué mide la prueba</h2><p>El modelo aprende de 86 fracciones atómicas. Para una fórmula nueva dentro de una serie conocida interesa la separación por composición. Para transferir a una clase química ausente importa la evaluación sin esa familia.</p></div>
<div><p>El archivo ya selecciona materiales con temperatura de transición registrada. No estima la probabilidad de descubrir un superconductor. Faltan estructura, presión, síntesis e identificación de experimentos independientes.</p>
<p>Se usaron tres semillas y 1000 remuestreos. Con etiquetas permutadas, el MAE por fila subió a {val(met('A',m='Null')['mae'])} K. El visor permite revisar el nulo, la mediana de entrenamiento y el vecino más cercano.</p><a href="PROTOCOL.md">Consultar el protocolo congelado</a></div></section>"""
read_js="""function drawAll(){
const ids=payload.y.map((v,i)=>i);
for(const d of 'AGF')plot(document.getElementById(d),payload.y,payload[d],ids,d)
}
drawAll();window.addEventListener('resize',drawAll);"""
page('LECTURA.html','Transferencia de la temperatura crítica',reading,{'y':D['y'],**{d:D[d+'_173_ET'] for d in 'AGF'}},read_js)
def compact(k,v):
    if k in ['id','group','family'] or k.endswith(('_same','_fold')):return v.astype(int)
    return v
visible={k:compact(k,v) for k,v in D.items() if k in ['id','group','family','y','perm'] or k.endswith(('_fold','_tv','_same','_ET','_Null','_Median','_NN'))}
page('visor.html','Visor de predicciones',web('viewer.html'),dict(data=visible,names=names,families=FAMILIES,metrics=out['metrics']),web('viewer.js'),True)
