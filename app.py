"""
Dashboard interactivo: ¿De qué depende cuánto vive la gente? (OMS, 2000-2015)

Extensión comunicativa del EDA de la Tarea 3 (Dataset E: Life Expectancy WHO).
Mismos datos, misma limpieza y mismas conclusiones, presentados para una
audiencia no técnica.

Autora: Maira Gesnary Gómez Romero
Curso: Programación para el análisis de datos (203238834) - UNAD
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Esperanza de vida en el mundo (OMS 2000-2015)",
    page_icon="🌎",
    layout="wide",
)

CARPETA = Path(__file__).parent
RUTA_DATOS = CARPETA / "life_expectancy_who.csv"
RUTA_NARRATIVA = CARPETA / "narrativa.md"

# Colores fijos para que cada grupo se vea igual en todos los gráficos
COLORES = {"Desarrollado": "#1f77b4", "En desarrollo": "#d62728"}
CATEGORIAS = ["Baja (menos de 60)", "Media (60 a 69)", "Alta (70 a 79)", "Muy alta (80 o más)"]
COLORES_CAT = ["#c6dbef", "#6baed6", "#2171b5", "#08306b"]  # un solo tono (azul claro a oscuro): legible con daltonismo

sns.set_theme(style="whitegrid")


def fmt(x: float, d: int = 1) -> str:
    """Número en formato colombiano: punto de miles y coma decimal (2.928 / 71,6)."""
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


# ---------------------------------------------------------------------------
# Carga y limpieza (la misma de la Tarea 3)
# ---------------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta: Path) -> pd.DataFrame:
    """Lee el CSV y aplica la limpieza de la Tarea 3.

    1. Quita espacios sobrantes en los nombres de las columnas.
    2. Elimina los registros sin esperanza de vida (variable objetivo).
    3. Imputa faltantes con la mediana del país y, si el país no tiene
       ningún dato, con la mediana de su grupo (Status) en ese año.
    4. Crea la variable categorizada de la Parte 2 y nombres en español.
    """
    df = pd.read_csv(ruta)
    df.columns = df.columns.str.strip().str.replace(r"\s+", " ", regex=True)
    df = df.dropna(subset=["Life expectancy"]).copy()

    numericas = [c for c in df.select_dtypes("number").columns if c != "Year"]
    for col in numericas:
        df[col] = df.groupby("Country")[col].transform(lambda s: s.fillna(s.median()))
        df[col] = df[col].fillna(df.groupby(["Status", "Year"])[col].transform("median"))

    # Categorías de esperanza de vida (mismos cortes de la Parte 2 de la Tarea 3)
    df["Categoría"] = pd.cut(df["Life expectancy"], bins=[0, 60, 70, 80, 100],
                             labels=CATEGORIAS, right=False)

    # Nombres claros para la audiencia no técnica
    df["Estado"] = df["Status"].map({"Developed": "Desarrollado", "Developing": "En desarrollo"})
    df = df.rename(columns={
        "Country": "País", "Year": "Año", "Life expectancy": "Esperanza de vida",
        "Adult Mortality": "Mortalidad adulta", "Schooling": "Escolaridad",
        "GDP": "PIB per cápita", "HIV/AIDS": "VIH/sida",
    })
    return df


if not RUTA_DATOS.exists():
    st.error("No se encontró el archivo life_expectancy_who.csv junto a app.py.")
    st.stop()
df = cargar_datos(RUTA_DATOS)

# ---------------------------------------------------------------------------
# Barra lateral: filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("🔎 Filtros")
    st.caption("Todo el tablero se actualiza con lo que elijas aquí.")

    tipo = st.selectbox(
        "Tipo de país",
        options=["Todos"] + list(COLORES),
        help="La OMS clasifica a cada país como desarrollado o en desarrollo.",
    )
    estados = list(COLORES) if tipo == "Todos" else [tipo]  # lista de tipos que se muestran
    anio_min, anio_max = int(df["Año"].min()), int(df["Año"].max())
    anios = st.slider("Años", anio_min, anio_max, (anio_min, anio_max))
    esc_max = float(np.ceil(df["Escolaridad"].max()))
    escolaridad = st.slider(
        "Años promedio de estudio de la población",
        0.0, esc_max, (0.0, esc_max), step=0.5,
        help="Cuántos años, en promedio, estudian las personas en cada país. "
             "Algunos países aparecen con 0 años por falta de dato; para verlos, deja el mínimo en 0.",
    )
    paises = st.multiselect(
        "Países (opcional)",
        options=sorted(df.loc[df["Estado"].isin(estados), "País"].unique()),  # solo los del tipo elegido
        placeholder="Todos los países",
    )
    st.divider()
    st.caption("Fuente: Organización Mundial de la Salud (OMS), vía Kaggle. "
               "Cada fila es un país en un año.")

# Aplicación de los filtros
filtro = (
    df["Estado"].isin(estados)
    & df["Año"].between(*anios)
    & df["Escolaridad"].between(*escolaridad)
)
if paises:
    filtro &= df["País"].isin(paises)
dff = df[filtro]

# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
st.title("🌎 ¿De qué depende cuánto vive la gente?")
st.markdown(
    f"**Esperanza de vida en {df['País'].nunique()} países entre {anio_min} y {anio_max}** (datos de la OMS). "
    "Este tablero resume el análisis exploratorio de la Tarea 3 para personas que "
    "no trabajan con estadística: usa los filtros de la izquierda para explorar."
)

if dff.empty:
    st.warning("Con estos filtros no quedan datos. Amplía el rango de años o de estudio, "
               "o marca al menos un tipo de país.")
    st.stop()

st.caption(f"Mostrando {dff['País'].nunique()} países ({', '.join(estados).lower()}) "
           f"entre {anios[0]} y {anios[1]}.")
st.info("**En resumen:** en los países desarrollados se vive unos 12 años más que en los países en "
        "desarrollo. La vida se alarga en todo el mundo, pero esa brecha se cierra muy despacio. "
        "Los detalles y las recomendaciones están en la sección 4.")

# ---------------------------------------------------------------------------
# 1. Exploración de datos
# ---------------------------------------------------------------------------
st.header("1. Exploración de los datos")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Datos analizados", fmt(len(dff), 0),
          help="Cada dato es un país en un año (por ejemplo, Colombia en 2010).")
c2.metric("Países", dff["País"].nunique())
c3.metric("Esperanza de vida promedio", f"{fmt(dff['Esperanza de vida'].mean())} años")
c4.metric(
    "Variación típica",
    f"± {fmt(desv)} años" if pd.notna(desv := dff['Esperanza de vida'].std()) else "—",
    help="Desviación estándar: cuánto se alejan, en promedio, los valores del promedio. "
         "Entre más grande, más diferencias hay entre países.",
)

columnas_tabla = ["País", "Año", "Estado", "Esperanza de vida", "Categoría",
                  "Mortalidad adulta", "Escolaridad", "PIB per cápita", "VIH/sida"]
with st.expander("Ver la tabla de datos filtrados", expanded=False):
    st.dataframe(
        dff[columnas_tabla].sort_values(["País", "Año"]),
        hide_index=True, width="stretch",
        column_config={
            "Esperanza de vida": st.column_config.NumberColumn(format="%.1f años"),
            "Mortalidad adulta": st.column_config.NumberColumn(
                help="Muertes de adultos entre 15 y 60 años por cada 1.000 personas"),
            "Escolaridad": st.column_config.NumberColumn(format="%.1f años"),
            "PIB per cápita": st.column_config.NumberColumn(format="$ %.0f"),
            "VIH/sida": st.column_config.NumberColumn(
                help="Muertes de niños pequeños (0 a 4 años) por VIH/sida, por cada 1.000 nacidos"),
        },
    )
    st.download_button("⬇️ Descargar estos datos (CSV)",
                       dff[columnas_tabla].to_csv(index=False).encode("utf-8"),
                       "esperanza_de_vida_filtrado.csv", "text/csv")

# ---------------------------------------------------------------------------
# 2. Visualizaciones (gráficos de la Parte 3 de la Tarea 3, ahora filtrables)
# ---------------------------------------------------------------------------
st.header("2. Visualizaciones")
t1, t2, t3, t4, t5 = st.tabs([
    "📈 Evolución en el tiempo", "🎓 Estudio y años de vida",
    "🏥 Muertes de adultos", "📊 Niveles de esperanza de vida", "💰 Riqueza y salud",
])

with t1:  # Gráfico 7 de la Tarea 3
    anual = dff.groupby(["Año", "Estado"])["Esperanza de vida"].mean().reset_index()
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.lineplot(data=anual, x="Año", y="Esperanza de vida", hue="Estado",
                 palette=COLORES, marker="o", ax=ax)
    # El título solo afirma que sube si eso es cierto con los filtros actuales
    cambio = anual.sort_values("Año").groupby("Estado")["Esperanza de vida"].agg(lambda s: s.iloc[-1] - s.iloc[0])
    ax.set_title("La esperanza de vida sube en el periodo elegido" if len(cambio) and (cambio > 0).all()
                 else "Evolución de la esperanza de vida promedio")
    ax.set_xlabel("Año")
    ax.set_ylabel("Años que se espera vivir (promedio)")
    ax.legend(title="Tipo de país")
    st.pyplot(fig, clear_figure=True)  # libera memoria en cada recarga
    st.caption("Cada punto es el promedio de los países de ese grupo en ese año.")

with t2:  # Gráfico 4 de la Tarea 3, simplificado para el gerente
    datos = dff[dff["Escolaridad"] > 0].copy()  # escolaridad 0 = dato faltante, no real
    datos["Grupo de estudio"] = pd.cut(datos["Escolaridad"], bins=[0, 6, 9, 12, 15, 21],
                                       labels=["Hasta 6", "6 a 9", "9 a 12", "12 a 15", "Más de 15"])
    resumen = (datos.groupby("Grupo de estudio", observed=True)["Esperanza de vida"]
               .mean().reset_index())
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.barplot(data=resumen, x="Grupo de estudio", y="Esperanza de vida",
                color="#7f8c8d", ax=ax)  # gris: no confundir con los colores de categoría
    for barra in ax.patches:
        ax.annotate(f"{barra.get_height():.0f} años",
                    (barra.get_x() + barra.get_width() / 2, barra.get_height()),
                    ha="center", va="bottom", fontsize=10)
    ax.set_title("Donde la gente estudia más años, también se vive más")
    ax.set_xlabel("Años promedio de estudio de la población")
    ax.set_ylabel("Años que se espera vivir (promedio)")
    st.pyplot(fig, clear_figure=True)  # libera memoria en cada recarga
    st.caption("Ojo: que vayan juntas no prueba que estudiar más, por sí solo, alargue la vida. "
               "Los países con más estudio también suelen tener más ingresos y mejores servicios de salud.")
    with st.expander("Ver todos los puntos (versión detallada)"):
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.scatterplot(data=datos, x="Escolaridad", y="Esperanza de vida", hue="Estado",
                        palette=COLORES, alpha=.45, ax=ax)
        ax.set_xlabel("Años promedio de estudio")
        ax.set_ylabel("Años que se espera vivir")
        ax.set_title("Cada punto es un país en un año")
        ax.legend(title="Tipo de país")
        st.pyplot(fig, clear_figure=True)  # libera memoria en cada recarga

with t3:  # Gráfico 2 de la Tarea 3
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.boxplot(data=dff, x="Estado", y="Mortalidad adulta", hue="Estado",
                palette=COLORES, legend=False, ax=ax)
    ax.set_title("En los países en desarrollo mueren más adultos, y con más diferencias entre ellos")
    ax.set_xlabel("Tipo de país")
    ax.set_ylabel("Muertes de adultos (15-60 años)\npor cada 1.000 personas")
    st.pyplot(fig, clear_figure=True)  # libera memoria en cada recarga
    st.caption("La caja muestra dónde está la mitad de los países; los puntos sueltos son casos "
               "extremos, como países con epidemias de VIH. Los valores cercanos a cero son "
               "errores de registro de la fuente.")

with t4:  # Gráfico 1 de la Tarea 3
    # Se cuenta cada país una sola vez: su valor en el último año del filtro
    anio_niv = int(dff["Año"].max())
    conteo = (dff[dff["Año"] == anio_niv]["Categoría"].value_counts()
              .reindex(CATEGORIAS).fillna(0))
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(conteo.index.astype(str), conteo.values, color=COLORES_CAT)
    total = conteo.sum()
    for i, v in enumerate(conteo.values):
        ax.annotate(f"{v / total:.0%}" if total else "", (i, v), ha="center", va="bottom", fontsize=11)
    ax.set_title(f"¿Cuántos países hay en cada nivel de esperanza de vida? ({anio_niv})")
    ax.set_xlabel("Nivel de esperanza de vida (años)")
    ax.set_ylabel("Número de países")
    st.pyplot(fig, clear_figure=True)  # libera memoria en cada recarga

with t5:  # Gráfico 8 de la Tarea 3
    anio_ref = int(dff["Año"].max())
    ult = dff[(dff["Año"] == anio_ref) & (dff["PIB per cápita"] > 0)]
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.scatterplot(data=ult, x="PIB per cápita", y="Esperanza de vida", hue="Estado",
                    palette=COLORES, size="Mortalidad adulta", sizes=(20, 400), alpha=.6, ax=ax)
    ax.set_xscale("log")
    ax.set_title(f"Más riqueza va de la mano con más años de vida ({anio_ref})")
    ax.set_xlabel("Ingreso promedio por habitante (USD; cada marca es 10 veces más)")
    ax.set_ylabel("Años que se espera vivir")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", title="Tipo de país / muertes adultas")
    st.pyplot(fig, clear_figure=True)  # libera memoria en cada recarga
    st.caption("El efecto es grande al salir de la pobreza y se va aplanando en los países ricos. "
               "Algunos puntos raros (países ricos con ingreso muy bajo) son errores de la fuente.")

# ---------------------------------------------------------------------------
# 3. Validación estadística (prueba t de Welch de la Parte 1 de la Tarea 3)
# ---------------------------------------------------------------------------
st.header("3. ¿La diferencia entre países es real o puede ser casualidad?")
# Promedio por país: cada país cuenta una sola vez (como en la Tarea 3, t = 13,4),
# para no tratar los 16 años de un mismo país como observaciones independientes.
por_pais = dff.groupby(["País", "Estado"], as_index=False)["Esperanza de vida"].mean()
g_des = por_pais.loc[por_pais["Estado"] == "Desarrollado", "Esperanza de vida"]
g_en = por_pais.loc[por_pais["Estado"] == "En desarrollo", "Esperanza de vida"]

if len(g_des) >= 2 and len(g_en) >= 2:
    t_stat, p_val = stats.ttest_ind(g_des, g_en, equal_var=False)  # t de Welch
    brecha = g_des.mean() - g_en.mean()
    v1, v2, v3 = st.columns(3)
    v1.metric(f"Países desarrollados ({len(g_des)})", f"{fmt(g_des.mean())} años")
    v2.metric(f"Países en desarrollo ({len(g_en)})", f"{fmt(g_en.mean())} años")
    v3.metric("Diferencia", f"{fmt(brecha)} años")
    prob = "menos de 1 vez en 1.000" if p_val < 0.001 else "menos de 5 veces en 100"
    if p_val < 0.05:
        st.success(
            f"**Sí, la diferencia es real.** Con los filtros actuales, en los países desarrollados "
            f"se vive en promedio {fmt(abs(brecha))} años "
            f"{'más' if brecha > 0 else 'menos'} que en los países en desarrollo. Comparamos el promedio de cada país y comprobamos con una "
            "prueba estadística: si en realidad no hubiera diferencia, encontrar una brecha así de "
            f"grande por pura casualidad pasaría {prob}."
        )
    else:
        st.info(
            "**Con estos filtros no se puede afirmar que haya una diferencia real.** "
            "Los grupos quedaron muy pequeños o muy parecidos, y la diferencia que se ve "
            "podría deberse al azar."
        )
    with st.expander("Detalle técnico (para quien lo necesite)"):
        st.markdown(
            f"- Prueba: *t* de Welch para dos grupos con varianzas distintas, α = 0,05.\n"
            f"- H₀: la esperanza de vida promedio es igual en ambos grupos.\n"
            f"- Resultado con los filtros actuales (promedio por país, {len(g_des)} vs {len(g_en)} países): t = {t_stat:.2f}; p = {p_val:.2e}.\n"
            "- Resultado de la Tarea 3 con todos los datos: t = 47,9 por registro y t = 13,4 "
            "usando el promedio de cada país (para no contar 16 veces al mismo país). "
            "En ambos casos p < 0,05: se rechaza H₀."
        )
else:
    st.info("Para comparar, el filtro debe incluir países de los dos tipos.")

# ---------------------------------------------------------------------------
# 4. Hallazgos para la toma de decisiones (narrativa de la Tarea 4)
# ---------------------------------------------------------------------------
st.header("4. Hallazgos: qué encontramos y qué recomendamos")
st.caption("Esta sección resume el análisis completo (2000-2015, todos los países); "
           "no cambia con los filtros.")

@st.cache_data
def leer_narrativa(ruta: Path) -> tuple[str, str]:
    """Lee narrativa.md y la divide en dos partes para intercalar los gráficos de apoyo."""
    if not ruta.exists():
        return "*No se encontró el archivo narrativa.md.*", ""
    antes, sep, despues = ruta.read_text(encoding="utf-8").partition("<!-- GRAFICOS -->")
    return (antes, despues) if sep else (antes, "")


antes, despues = leer_narrativa(RUTA_NARRATIVA)
st.markdown(antes)

n1, n2 = st.columns(2)
with n1:
    brecha_anual = df.groupby(["Año", "Estado"])["Esperanza de vida"].mean().unstack()
    fig, ax = plt.subplots(figsize=(6, 4))
    for estado, color in COLORES.items():
        ax.plot(brecha_anual.index, brecha_anual[estado], marker="o", color=color, label=estado)
    ax.fill_between(brecha_anual.index, brecha_anual["En desarrollo"],
                    brecha_anual["Desarrollado"], color="grey", alpha=.15)
    ax.set_title("La brecha de unos 12 años se cierra muy despacio")
    ax.set_xlabel("Año")
    ax.set_ylabel("Años que se espera vivir")
    ax.legend(title="Tipo de país")
    st.pyplot(fig, clear_figure=True)  # libera memoria en cada recarga
with n2:
    ultimo = df[df["Año"] == df["Año"].max()]
    prom = ultimo.groupby("Categoría", observed=False)["Escolaridad"].mean().reindex(CATEGORIAS)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh(prom.index.astype(str), prom.values, color=COLORES_CAT)
    for i, v in enumerate(prom.values):
        ax.annotate(f"{v:.1f} años", (v, i), va="center", ha="left", fontsize=10)
    ax.set_title("Más años de estudio en los países donde se vive más")
    ax.set_xlabel("Años promedio de estudio (2015)")
    ax.set_ylabel("Nivel de esperanza de vida")
    st.pyplot(fig, clear_figure=True)  # libera memoria en cada recarga

st.markdown(despues)

# Hallazgo en detalle: texto final del ejercicio de IA T4-C (reescrito por la autora)
RUTA_HALLAZGO = CARPETA / "hallazgo_estudio.md"
if RUTA_HALLAZGO.exists():
    with st.container(border=True):
        st.markdown(RUTA_HALLAZGO.read_text(encoding="utf-8"))

st.divider()
st.caption("Elaborado por Maira Gesnary Gómez Romero · Programación para el análisis de datos · "
           "Maestría en Ciencia de Datos y Analítica · UNAD · 2026.")
