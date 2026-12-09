# 🌎 ¿De qué depende cuánto vive la gente? — Dashboard de esperanza de vida (OMS, 2000-2015)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://esperanza-vida-maira.streamlit.app)

**Dashboard publicado:** https://esperanza-vida-maira.streamlit.app

## Descripción del proyecto

Este proyecto es un dashboard interactivo construido con Streamlit que comunica los resultados del análisis exploratorio de datos (EDA) que desarrollé en la Tarea 3 del curso *Programación para el análisis de datos*. Muestra cómo cambió la esperanza de vida en 183 países entre 2000 y 2015, qué tan grande es la diferencia entre países desarrollados y en desarrollo, y qué factores van de la mano con vivir más años.

Usé el **Dataset E: Life Expectancy (WHO)**, publicado por la Organización Mundial de la Salud y disponible en Kaggle. Tiene 2.938 registros país-año y 22 variables de salud, economía y educación. Lo elegí porque trabajo en la oficina de sistemas de información y estadística de una ESE del sector salud, donde todos los días calculamos y reportamos indicadores; este dataset me permitió practicar el mismo tipo de análisis a escala mundial.

El dashboard no es un análisis nuevo: usa los mismos datos, la misma limpieza (imputación por la mediana del país y, si el país no tiene datos, por la de su grupo y año) y las mismas conclusiones de la Tarea 3, pero presentadas para un público no técnico, como un directivo o un tomador de decisiones.

## Captura de pantalla

![Dashboard funcionando](img/captura_dashboard.png)

## Qué incluye el dashboard

- **Filtros en la barra lateral:** tipo de país (desarrollado o en desarrollo), rango de años, años promedio de estudio y países específicos.
- **Exploración de datos:** métricas (registros, países, promedio y variación típica de la esperanza de vida) y tabla filtrable.
- **Visualizaciones:** cinco gráficos de la Tarea 3 que se actualizan con los filtros.
- **Validación estadística:** la prueba *t* de Welch explicada en lenguaje sencillo.
- **Hallazgos:** narrativa para audiencia no técnica (¿qué analicé?, ¿qué encontré?, ¿qué significa?, ¿qué se recomendaría?).

## Hallazgos principales del EDA

1. En los países desarrollados se vive en promedio **12,1 años más** que en los países en desarrollo (79,2 frente a 67,1 años), y la diferencia es estadísticamente significativa.
2. La esperanza de vida mundial subió de **66,8 a 71,6 años** entre 2000 y 2015, pero la brecha entre los dos grupos se cierra muy despacio.
3. La escolaridad (r = 0,73) y el índice de ingresos (r = 0,70) son las variables que más se asocian con vivir más; la mortalidad adulta (r = −0,70) y el VIH/sida (r = −0,56), con vivir menos. Son asociaciones, no causas.
4. El dataset tiene errores de registro (escolaridad en 0, IMC imposibles, mortalidades casi nulas) que pueden fabricar hallazgos falsos si no se revisan.

## Estructura del repositorio

```
├── app.py                    # Código del dashboard
├── narrativa.md              # Texto de la sección de hallazgos
├── hallazgo_estudio.md       # Hallazgo en detalle (estudio y esperanza de vida)
├── life_expectancy_who.csv   # Dataset (OMS / Kaggle)
├── requirements.txt          # Librerías necesarias
├── img/captura_dashboard.png # Captura de pantalla
└── README.md
```

## Instalación y ejecución local

1. Instala [Python 3.10 o superior](https://www.python.org/downloads/).
2. Clona el repositorio y entra a la carpeta:
   ```bash
   git clone https://github.com/IngGesnary/dashboard-esperanza-de-vida.git
   cd dashboard-esperanza-de-vida
   ```
3. (Opcional) Crea y activa un entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```
4. Instala las librerías:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecuta el dashboard:
   ```bash
   streamlit run app.py
   ```
6. Abre en el navegador la dirección que aparece en la terminal (normalmente http://localhost:8501).

## Uso de inteligencia artificial

Este proyecto se hizo con apoyo de **Claude (Anthropic)**, y así está declarado en la Bitácora de IA del notebook de la Tarea 4:

- La base inicial de app.py salió del output del prompt específico del ejercicio T4-A (generado por Claude en un chat nuevo); la base se construyo  a partir de mi EDA de la Tarea 3, aplicó los cambios que yo decidí aceptar en la revisión del ejercicio T4-B, redactó este README y subió los archivos a este repositorio con mi autorización (por eso aparece como colaborador en los commits).
- Yo ejecuté los prompts de los ejercicios de IA, decidí qué sugerencias aceptar, rechazar o adaptar, escribí la narrativa de la sección 4 (`narrativa.md`) y el texto del hallazgo (`hallazgo_estudio.md`), y publiqué el dashboard en Streamlit Community Cloud.

## Fuente de los datos

Kumar Rajarshi. (2018). *Life Expectancy (WHO)* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who

## Autora

**Maira Gesnary Gómez Romero**
Programación para el análisis de datos (203238834) — Maestría en Ciencia de Datos y Analítica
Universidad Nacional Abierta y a Distancia (UNAD) — Diciembre de 2026
