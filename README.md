# ¿Funcionó de verdad? Evaluación de impacto con A/B testing y Diferencias en Diferencias

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ZalduendoMillanDS/evaluacion-de-impacto-ab-testing-vs-did/blob/main/notebooks/ab_testing_vs_diferencias_en_diferencias.ipynb)
[![Tests](https://github.com/ZalduendoMillanDS/evaluacion-de-impacto-ab-testing-vs-did/actions/workflows/tests.yml/badge.svg)](https://github.com/ZalduendoMillanDS/evaluacion-de-impacto-ab-testing-vs-did/actions/workflows/tests.yml)
![Código: MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-blue)
![Textos y figuras: CC BY 4.0](https://img.shields.io/badge/textos%20y%20figuras-CC%20BY%204.0-lightgrey)

**Medir si algo ha funcionado es más difícil de lo que parece.** Cada día se decide si
"ha funcionado" un rediseño de la web, una campaña, un programa de empleo o una nueva
regulación, y casi siempre se responde mirando qué pasó después. Pero las cifras se
mueven por muchas causas a la vez (la temporada, la economía, la competencia) y la
pregunta correcta es otra: **¿qué habría pasado si no se hubiera hecho nada?**

Ese escenario alternativo, el *contrafactual*, nunca se observa. La **inferencia
causal** reúne las técnicas para reconstruirlo con datos, y es la diferencia entre medir
un efecto y medir una coincidencia. Este repositorio compara las dos más usadas:

- **A/B test (experimento aleatorio).** Se sortea quién recibe el cambio. Como el sorteo
  hace los grupos iguales en todo, la diferencia entre ellos es el efecto. Es el método
  más fiable, pero sólo responde en las condiciones del experimento.
- **Diferencias en Diferencias (DiD).** Cuando no se puede sortear, porque el cambio ya se
  lanzó para todos o una medida se aplica en unas regiones y no en otras, se compara cuánto
  cambió el grupo afectado con cuánto cambió, en el mismo periodo, otro grupo parecido que
  no lo fue.

## ¿A quién le sirve?

| Si trabajas en… | La pregunta de siempre | Lo que se usa |
|---|---|---|
| **Analítica web y de producto** | ¿Cuánto ha aportado el nuevo checkout, la nueva home, el nuevo onboarding? | A/B test; DiD si ya se lanzó para todos |
| **Marketing** | ¿Cuántas ventas trajo de verdad la campaña en las zonas donde se emitió? | DiD con zonas de control (geo-experimentos) |
| **Programas y políticas públicas** | ¿Redujo el paro un plan de empleo? ¿Destruyó empleo una subida del salario mínimo? | DiD (el estudio clásico de Card y Krueger, 1994), triple diferencia, variables instrumentales |
| **Industria y regulación** | ¿Subieron los precios tras una fusión, un impuesto o una nueva norma? | DiD frente a mercados o productos no afectados |

El caso es de comercio electrónico, pero cada error que se analiza tiene su versión en
los otros tres ámbitos (ver [lo que se lleva a cualquier sector](#lo-que-se-lleva-a-cualquier-sector)).

## El caso en 30 segundos

Un comercio electrónico rediseña el pago de su app Android. Un **A/B test en España** mide
**+2,93 puntos** de conversión y, con esa cifra, se aprueba el lanzamiento en todos los
países. Ocho semanas después, un **DiD frente a iOS** mide sólo **+0,96 puntos**. ¿Se
equivocó alguien? No: las dos cifras son correctas y responden a preguntas distintas. El
cuaderno lo demuestra paso a paso y mide cuánto se equivoca quien toma el atajo de comparar
a quien actualizó la app con quien no (**+6,89 puntos**, cuatro veces el efecto real).

Los datos son **simulados a propósito**: así se conoce el efecto verdadero y se puede
puntuar a cada método, algo imposible con datos reales.

![Panel de resultados: cinco métodos frente al efecto real](docs/figuras/panel_resultados.png)

## Cinco preguntas, cinco herramientas

| Pregunta de negocio | Herramienta | Estimación | Efecto real |
|---|---|---|---|
| ¿Funciona el rediseño en el mercado piloto? | A/B test | +2,93 pp (IC 95 %: 2,03 – 3,83) | +2,95 pp |
| ¿Cuánto ha aportado el despliegue global? | DiD / efectos fijos | +0,96 pp (IC 95 %: 0,53 – 1,38) | +1,17 pp |
| ¿Por qué difieren tanto? | Triple diferencia | España aporta +2,22 pp más que el resto | +1,52 pp |
| ¿Cuál es el efecto sobre quien lo usa? | Wald (variables instrumentales) | +1,16 pp | +1,42 pp |
| ¿Y si comparo a quien actualizó con quien no? | Comparación directa, matching, IPW, regresión | entre +3,73 y +6,89 pp | +1,72 pp |

*pp: puntos porcentuales de tasa de conversión (de cada 100 sesiones que llegan al
carrito, cuántas compran más).*

## Lo que se lleva a cualquier sector

1. **Un A/B test dice si algo funciona, no cuánto aportará al negocio.** El piloto se hizo
   en el mercado donde mejor funcionaba y en las primeras semanas, con el efecto novedad en
   su punto álgido. Extrapolarlo habría triplicado el caso de negocio. Un programa piloto en
   una región tampoco garantiza el mismo efecto al extenderlo a todo el país.
2. **En un DiD, el grupo de control lo decide todo.** Con iOS como control el efecto es
   +0,96 pp; con la web, que crecía por su cuenta, sale **−3,00 pp**: el signo al revés y
   con toda su significatividad. Por eso hay que contrastar las tendencias previas antes de
   creerse nada.
3. **No significativo no es cero.** Fuera de España el DiD no detecta efecto (+0,19 pp, no
   significativo), pero el efecto existe: +0,65 pp. Con poca potencia estadística, un
   resultado nulo significa "no lo sé", no "no funciona".
4. **Comparar a quien se apunta con quien no, engaña.** Quien actualiza la app pronto ya
   compraba más antes de actualizar. Pasa lo mismo con quien se apunta a un curso de
   formación, a un programa de fidelización o a una ayuda pública: el matching equilibra lo
   que se mide, pero no corrige lo que no se mide.
5. **Ofrecer no es usar.** El DiD mide el efecto de *ofrecer* el rediseño a todos, lo usen o
   no; dividiendo por la tasa de adopción se obtiene el efecto sobre quien lo usa. En
   evaluación de programas es la diferencia entre el efecto de la oferta y el de participar.

## Qué contiene el cuaderno

[`notebooks/ab_testing_vs_diferencias_en_diferencias.ipynb`](notebooks/ab_testing_vs_diferencias_en_diferencias.ipynb),
en cinco bloques, cada uno con su pregunta, sus supuestos, su estimación y su lectura:

1. **A/B test:** comprobaciones de la aleatorización (reparto y balance), estimación,
   regresión con covariables (la idea de CUPED) y análisis de potencia.
2. **Diferencias en Diferencias:** tabla 2×2, regresión, efectos fijos, pre-tendencias,
   event study, placebos y un grupo de control mal elegido.
3. **Triple diferencia:** ¿es España un caso aparte?
4. **Estudio observacional:** comparación directa, propensity score matching, IPW y
   regresión, frente al efecto real.
5. **Estimador de Wald:** del efecto de ofrecer al efecto de usar.

| | |
|---|---|
| ![Event study](docs/figuras/event_study.png) | ![Balance antes y después del matching](docs/figuras/balance_matching.png) |
| **Event study:** ningún efecto antes del despliegue, efecto positivo después. | **Matching:** equilibra las variables medidas, pero el sesgo sigue ahí. |

## Cómo reproducirlo

- **En el navegador:** botón *Open in Colab* de arriba. Colab usa sus propias versiones de
  las librerías, así que alguna cifra podría variar en el último decimal.
- **En local**, con Python 3.12 y las versiones fijadas, las cifras salen idénticas:

```bash
git clone https://github.com/ZalduendoMillanDS/evaluacion-de-impacto-ab-testing-vs-did.git
cd evaluacion-de-impacto-ab-testing-vs-did
pip install -r requirements.txt jupyterlab
jupyter lab notebooks/ab_testing_vs_diferencias_en_diferencias.ipynb
```

Los datos se generan dentro del cuaderno con una semilla fija, así que no hay nada que
descargar. En cada cambio del repositorio, una comprobación automática ejecuta el cuaderno
de arriba abajo y verifica que reproduce todas sus salidas.

## Estructura

```
├── notebooks/
│   └── ab_testing_vs_diferencias_en_diferencias.ipynb   el análisis completo
├── docs/figuras/          figuras de esta portada (scripts/generar_figuras.py)
├── tests/                 ejecuta el cuaderno y comprueba que reproduce sus cifras
├── scripts/               generación de figuras y comprobación de seguridad
├── requirements.txt       versiones fijadas de las librerías
├── LICENSE                licencia MIT (código)
└── LICENCIA-CONTENIDO.md  licencia CC BY 4.0 (textos y figuras)
```

## Autor y licencia

Elaborado por **[ZalduendoMillanDS](https://github.com/ZalduendoMillanDS)**. El código se
publica con licencia [MIT](LICENSE) y los textos y figuras propios con
[CC BY 4.0](LICENCIA-CONTENIDO.md): se pueden reutilizar citando la fuente. Los datos los
simula el propio cuaderno.

Referencias principales: Angrist y Pischke (2008), *Mostly Harmless Econometrics*;
Cunningham (2021), *Causal Inference: The Mixtape*; Bertrand, Duflo y Mullainathan (2004);
Card y Krueger (1994). La lista completa está al final del cuaderno.
