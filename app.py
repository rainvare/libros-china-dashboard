import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import re

# ── Configuración ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Libros sobre China en España",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Estilos ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif:ital,wght@0,400;0,700;1,400&family=Inter:wght@300;400;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

h1, h2, h3 { font-family: 'Noto Serif', serif; }

.main { background-color: #faf8f5; }

.kpi-box {
    background: white;
    border-left: 4px solid #c0392b;
    border-radius: 6px;
    padding: 1.2rem 1.4rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.07);
    margin-bottom: 0.5rem;
}
.kpi-num {
    font-size: 2.2rem;
    font-weight: 700;
    color: #c0392b;
    font-family: 'Noto Serif', serif;
    line-height: 1;
}
.kpi-label {
    font-size: 0.78rem;
    color: #666;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.3rem;
}
.section-title {
    font-family: 'Noto Serif', serif;
    font-size: 1.3rem;
    color: #2c2c2c;
    border-bottom: 2px solid #c0392b;
    padding-bottom: 0.4rem;
    margin: 2rem 0 1rem 0;
}
.sidebar-note {
    font-size: 0.75rem;
    color: #888;
    margin-top: 1rem;
    line-height: 1.5;
}
.char-display {
    font-size: 3rem;
    color: #c0392b;
    text-align: center;
    line-height: 1;
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)

# ── Carga y limpieza de datos ──────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_excel("litchintraesp_a2021m12.xlsx")

    # ── Año de primera edición ──
    def extract_first_year(val):
        if pd.isna(val):
            return None
        years = re.findall(r'\b(1[5-9]\d{2}|20[012]\d)\b', str(val))
        return int(min(years)) if years else None

    df['año_primera_ed'] = df['Año(s) de ediciones'].apply(extract_first_year)

    # ── Década ──
    df['decada'] = df['año_primera_ed'].apply(
        lambda y: f"{int(y)//10*10}s" if pd.notna(y) else None
    )

    # ── Género limpio (tomar primer valor) ──
    df['genero_limpio'] = df['Género'].apply(
        lambda x: str(x).split(';')[0].strip().capitalize() if pd.notna(x) else None
    )

    # ── Ciudad de publicación (primera) ──
    df['ciudad_pub'] = df['Lugar de publicación traducción'].apply(
        lambda x: str(x).split(';')[0].strip() if pd.notna(x) else None
    )

    # ── Editorial (primera) ──
    df['editorial_limpia'] = df['Editorial Traducción'].apply(
        lambda x: str(x).split(';')[0].strip() if pd.notna(x) else None
    )

    # ── Sexo autor simplificado ──
    def simplify_sex(val):
        if pd.isna(val):
            return 'Desconocido'
        val = str(val)
        if val.strip() in ['h', 'h ']:
            return 'Hombre'
        if val.strip() in ['m', 'm ']:
            return 'Mujer'
        if 'Anónimo' in val or 'anónim' in val.lower():
            return 'Anónimo'
        # Antologías/colectivos
        parts = [p.strip() for p in val.split(';') if p.strip()]
        if len(parts) > 1:
            return 'Colectivo/Antología'
        return 'Desconocido'

    df['sexo_autor_simple'] = df['Sexo autor'].apply(simplify_sex)

    # ── Sexo traductor simplificado ──
    def simplify_trad_sex(val):
        if pd.isna(val):
            return 'Desconocido'
        val = str(val).strip()
        if val == 'h':
            return 'Hombre'
        if val == 'm':
            return 'Mujer'
        parts = [p.strip() for p in val.split(';') if p.strip()]
        if len(parts) > 1:
            return 'Equipo mixto'
        return 'Desconocido'

    df['sexo_trad_simple'] = df['Sexo traductor'].apply(simplify_trad_sex)

    # ── Período histórico del original ──
    def periodo(val):
        if pd.isna(val):
            return 'Desconocido'
        v = str(val)
        if re.search(r'Zhou|Primaveras|Otoños|Reinos Combatientes|Warring', v):
            return 'Clásico antiguo (Zhou/Reinos)'
        if re.search(r'Han', v):
            return 'Han (206 a.C.–220 d.C.)'
        if re.search(r'Tang', v):
            return 'Tang (618–907)'
        if re.search(r'Song', v):
            return 'Song (960–1279)'
        if re.search(r'Ming', v):
            return 'Ming (1368–1644)'
        if re.search(r'Qing', v):
            return 'Qing (1644–1912)'
        if re.search(r'Republic|República', v):
            return 'República (1912–1949)'
        try:
            y = int(float(v))
            if y >= 1949:
                return f'RPC (desde 1949)'
            if y >= 1912:
                return 'República (1912–1949)'
        except:
            pass
        return 'Otro/Sin fechar'

    df['periodo_historico'] = df['Año original'].apply(periodo)

    return df

df = load_data()

# ── Sidebar: filtros ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="char-display">📚</div>', unsafe_allow_html=True)
    st.markdown("## Filtros")

    generos_disponibles = sorted(df['genero_limpio'].dropna().unique())
    generos_sel = st.multiselect(
        "Género literario",
        options=generos_disponibles,
        default=generos_disponibles,
    )

    lenguas_disponibles = sorted(df['Lengua meta'].dropna().unique())
    lenguas_sel = st.multiselect(
        "Lengua meta",
        options=lenguas_disponibles,
        default=lenguas_disponibles,
    )

    años_validos = df['año_primera_ed'].dropna()
    if len(años_validos):
        año_min, año_max = int(años_validos.min()), int(años_validos.max())
        rango_años = st.slider(
            "Período de publicación",
            min_value=año_min,
            max_value=año_max,
            value=(año_min, año_max),
        )
    else:
        rango_años = (1900, 2021)

    st.markdown("""
    <div class="sidebar-note">
    Datos: Grupo TXICC — Traducción del chino al catalán/castellano.<br>
    Corpus: 1592–2021. 736 registros, 44 variables.<br><br>
    Autor: R. Indira Valentina Réquiz Molina
    </div>
    """, unsafe_allow_html=True)

# ── Aplicar filtros ────────────────────────────────────────────────────────────
dff = df[
    df['genero_limpio'].isin(generos_sel) &
    df['Lengua meta'].isin(lenguas_sel)
].copy()

if 'año_primera_ed' in dff.columns:
    mask_años = (
        dff['año_primera_ed'].isna() |
        ((dff['año_primera_ed'] >= rango_años[0]) &
         (dff['año_primera_ed'] <= rango_años[1]))
    )
    dff = dff[mask_años]

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-family:'Noto Serif',serif; color:#2c2c2c; margin-bottom:0.2rem;">
    书 · Libros sobre China publicados en España
</h1>
<p style="color:#888; font-size:0.9rem; margin-bottom:1.5rem;">
    Corpus de traducciones del chino · 1592–2021 · España
</p>
""", unsafe_allow_html=True)

# ── KPIs ───────────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-num">{len(dff):,}</div>
        <div class="kpi-label">Traducciones</div>
    </div>""", unsafe_allow_html=True)

with k2:
    n_autores = dff['Autor pinyin'].dropna().nunique()
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-num">{n_autores}</div>
        <div class="kpi-label">Autores únicos</div>
    </div>""", unsafe_allow_html=True)

with k3:
    n_editoriales = dff['editorial_limpia'].dropna().nunique()
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-num">{n_editoriales}</div>
        <div class="kpi-label">Editoriales</div>
    </div>""", unsafe_allow_html=True)

with k4:
    n_traductores = dff['Traductor/a'].dropna().nunique()
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-num">{n_traductores}</div>
        <div class="kpi-label">Traductores</div>
    </div>""", unsafe_allow_html=True)

with k5:
    pct_directa = (dff['Directa/Indirecta'] == 'sí').sum() / len(dff) * 100 if len(dff) else 0
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-num">{pct_directa:.0f}%</div>
        <div class="kpi-label">Traducción directa</div>
    </div>""", unsafe_allow_html=True)

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📅 Línea de tiempo",
    "📖 Géneros",
    "✍️ Autores & traductores",
    "🏛️ Editoriales & geografía",
    "🔍 Explorar corpus",
])

COLORS = {
    'Novela': '#c0392b',
    'Filosofía': '#2c3e50',
    'Cuento': '#e67e22',
    'Poesía': '#8e44ad',
    'Cómic': '#16a085',
    'Ensayo': '#2980b9',
    'Teatro': '#27ae60',
}

# ──────────────────────────────────────────────────────────────────────────────
# TAB 1: Línea de tiempo
# ──────────────────────────────────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-title">Publicaciones por año</div>', unsafe_allow_html=True)

    timeline_df = dff[dff['año_primera_ed'].notna()].copy()
    timeline_df['año_primera_ed'] = timeline_df['año_primera_ed'].astype(int)

    col_a, col_b = st.columns([3, 1])
    with col_b:
        agrupar = st.radio("Agrupar por", ["Año", "Década"], horizontal=True)
        color_by = st.radio("Color", ["Género", "Lengua meta"], horizontal=True)

    if agrupar == "Año":
        grp_col = 'año_primera_ed'
    else:
        grp_col = 'decada'

    color_col = 'genero_limpio' if color_by == "Género" else 'Lengua meta'

    counts = (
        timeline_df.groupby([grp_col, color_col])
        .size()
        .reset_index(name='n')
        .dropna()
    )

    fig_time = px.bar(
        counts, x=grp_col, y='n', color=color_col,
        color_discrete_map=COLORS if color_by == "Género" else None,
        labels={grp_col: '', 'n': 'Traducciones', color_col: color_by},
        template='plotly_white',
    )
    fig_time.update_layout(
        legend_title_text=color_by,
        font_family='Inter',
        plot_bgcolor='#faf8f5',
        paper_bgcolor='#faf8f5',
        margin=dict(t=20, b=20),
        height=380,
    )
    with col_a:
        st.plotly_chart(fig_time, use_container_width=True)

    # Hitos editoriales
    st.markdown('<div class="section-title">Hitos del corpus</div>', unsafe_allow_html=True)
    hitos = [
        ("1592", "Primera traducción al castellano", "明心宝鉴 de Ming Xin Bao Jian, traducida por Juan Cobo."),
        ("1925", "Primera editorial especializada", "Salvador Bonavia publica en catalán 'Poesia xinesa'."),
        ("1929", "Primer cuento en español", "Revista de Occidente publica 'Chung-Kuei, domador de demonios'."),
        ("1980s", "Boom editorial post-apertura", "Crecimiento sostenido tras la apertura de China en 1978."),
        ("2012", "Récord de publicaciones", "Año con mayor número de traducciones registradas en el corpus."),
    ]
    cols = st.columns(len(hitos))
    for col, (año, titulo, desc) in zip(cols, hitos):
        with col:
            st.markdown(f"""
            <div style="background:white;border-radius:8px;padding:1rem;
                        border-top:3px solid #c0392b;height:100%;
                        box-shadow:0 1px 3px rgba(0,0,0,0.06)">
                <div style="font-size:1.1rem;font-weight:700;color:#c0392b;
                            font-family:'Noto Serif',serif;">{año}</div>
                <div style="font-size:0.82rem;font-weight:600;margin:0.3rem 0;
                            color:#2c2c2c;">{titulo}</div>
                <div style="font-size:0.75rem;color:#666;line-height:1.4;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# TAB 2: Géneros
# ──────────────────────────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-title">Distribución por género</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        gen_counts = dff['genero_limpio'].value_counts().reset_index()
        gen_counts.columns = ['Género', 'n']

        fig_pie = px.pie(
            gen_counts, names='Género', values='n',
            color='Género', color_discrete_map=COLORS,
            hole=0.45,
            template='plotly_white',
        )
        fig_pie.update_traces(textposition='outside', textinfo='label+percent')
        fig_pie.update_layout(
            showlegend=False,
            font_family='Inter',
            paper_bgcolor='#faf8f5',
            height=380,
            margin=dict(t=20, b=20, l=20, r=20),
            annotations=[dict(text=f"<b>{len(dff)}</b><br>libros", x=0.5, y=0.5,
                              font_size=14, showarrow=False)]
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with col2:
        # Evolución de géneros por década
        gen_dec = (
            dff[dff['decada'].notna() & dff['genero_limpio'].notna()]
            .groupby(['decada', 'genero_limpio'])
            .size().reset_index(name='n')
        )
        fig_gen_dec = px.line(
            gen_dec, x='decada', y='n', color='genero_limpio',
            color_discrete_map=COLORS,
            markers=True,
            labels={'decada': 'Década', 'n': 'Traducciones', 'genero_limpio': 'Género'},
            template='plotly_white',
        )
        fig_gen_dec.update_layout(
            font_family='Inter',
            paper_bgcolor='#faf8f5',
            plot_bgcolor='#faf8f5',
            height=380,
            margin=dict(t=20, b=20),
            legend_title_text='Género',
        )
        st.plotly_chart(fig_gen_dec, use_container_width=True)

    # Notas y paratextos
    st.markdown('<div class="section-title">Complejidad textual: notas y paratextos</div>',
                unsafe_allow_html=True)

    col3, col4 = st.columns(2)
    with col3:
        notas = dff['Notas (sí/no)'].value_counts().reset_index()
        notas.columns = ['Notas', 'n']
        fig_notas = px.bar(
            notas, x='Notas', y='n',
            color='Notas', color_discrete_sequence=['#c0392b', '#bdc3c7'],
            text='n', template='plotly_white',
            labels={'n': 'Libros'},
        )
        fig_notas.update_traces(textposition='outside')
        fig_notas.update_layout(
            showlegend=False, font_family='Inter',
            paper_bgcolor='#faf8f5', plot_bgcolor='#faf8f5',
            height=280, margin=dict(t=10, b=10),
            title_text='¿Incluye notas?'
        )
        st.plotly_chart(fig_notas, use_container_width=True)

    with col4:
        intro = dff['Introducción-Prólogo'].value_counts().reset_index()
        intro.columns = ['Prólogo', 'n']
        fig_intro = px.bar(
            intro, x='Prólogo', y='n',
            color='Prólogo', color_discrete_sequence=['#2c3e50', '#bdc3c7'],
            text='n', template='plotly_white',
            labels={'n': 'Libros'},
        )
        fig_intro.update_traces(textposition='outside')
        fig_intro.update_layout(
            showlegend=False, font_family='Inter',
            paper_bgcolor='#faf8f5', plot_bgcolor='#faf8f5',
            height=280, margin=dict(t=10, b=10),
            title_text='¿Incluye prólogo/introducción?'
        )
        st.plotly_chart(fig_intro, use_container_width=True)

# ──────────────────────────────────────────────────────────────────────────────
# TAB 3: Autores & Traductores
# ──────────────────────────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-title">Top autores más traducidos</div>',
                unsafe_allow_html=True)

    # Explotar autores múltiples
    all_authors = []
    for _, row in dff.iterrows():
        val = row.get('Autor portada', '')
        if pd.notna(val):
            for a in str(val).split(';'):
                a = a.strip()
                if a and a not in ['', 'nan']:
                    all_authors.append({
                        'autor': a,
                        'genero': row.get('genero_limpio', ''),
                    })

    df_authors = pd.DataFrame(all_authors)
    top_authors = (
        df_authors.groupby('autor').size()
        .reset_index(name='n')
        .sort_values('n', ascending=False)
        .head(20)
    )
    # Excluir anónimos para el chart principal
    top_named = top_authors[~top_authors['autor'].isin(['Anónimo', 'VV.AA.', 'nan'])]

    fig_authors = px.bar(
        top_named.head(15), x='n', y='autor',
        orientation='h',
        color='n', color_continuous_scale=['#f5d0ce', '#c0392b'],
        text='n',
        labels={'n': 'Traducciones', 'autor': ''},
        template='plotly_white',
    )
    fig_authors.update_traces(textposition='outside')
    fig_authors.update_layout(
        font_family='Inter', paper_bgcolor='#faf8f5',
        plot_bgcolor='#faf8f5', showlegend=False,
        coloraxis_showscale=False,
        height=420, margin=dict(t=10, b=10),
        yaxis=dict(autorange='reversed'),
    )
    st.plotly_chart(fig_authors, use_container_width=True)

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="section-title">Género del autor</div>',
                    unsafe_allow_html=True)
        sex_counts = dff['sexo_autor_simple'].value_counts().reset_index()
        sex_counts.columns = ['Género', 'n']
        fig_sex = px.bar(
            sex_counts, x='Género', y='n',
            color='Género',
            color_discrete_map={
                'Hombre': '#2c3e50', 'Mujer': '#c0392b',
                'Colectivo/Antología': '#e67e22', 'Desconocido': '#bdc3c7',
            },
            text='n', template='plotly_white',
            labels={'n': 'Libros', 'Género': ''},
        )
        fig_sex.update_traces(textposition='outside')
        fig_sex.update_layout(
            showlegend=False, font_family='Inter',
            paper_bgcolor='#faf8f5', plot_bgcolor='#faf8f5',
            height=300, margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig_sex, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">Género del traductor/a</div>',
                    unsafe_allow_html=True)
        sex_trad = dff['sexo_trad_simple'].value_counts().reset_index()
        sex_trad.columns = ['Género', 'n']
        fig_sext = px.bar(
            sex_trad, x='Género', y='n',
            color='Género',
            color_discrete_map={
                'Hombre': '#2c3e50', 'Mujer': '#c0392b',
                'Equipo mixto': '#8e44ad', 'Desconocido': '#bdc3c7',
            },
            text='n', template='plotly_white',
            labels={'n': 'Libros', 'Género': ''},
        )
        fig_sext.update_traces(textposition='outside')
        fig_sext.update_layout(
            showlegend=False, font_family='Inter',
            paper_bgcolor='#faf8f5', plot_bgcolor='#faf8f5',
            height=300, margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig_sext, use_container_width=True)

    st.markdown('<div class="section-title">Top traductores</div>', unsafe_allow_html=True)

    all_trad = []
    for val in dff['Traductor/a'].dropna():
        for t in str(val).split(';'):
            t = t.strip()
            if t and t not in ['no consta', 'nan', '']:
                all_trad.append(t)

    top_trad = (
        pd.Series(Counter(all_trad))
        .reset_index()
        .rename(columns={'index': 'Traductor', 0: 'n'})
        .sort_values('n', ascending=False)
        .head(12)
    )
    top_trad.columns = ['Traductor', 'n']

    fig_trad = px.bar(
        top_trad, x='n', y='Traductor',
        orientation='h',
        color='n', color_continuous_scale=['#d5e8f5', '#2980b9'],
        text='n', template='plotly_white',
        labels={'n': 'Traducciones', 'Traductor': ''},
    )
    fig_trad.update_traces(textposition='outside')
    fig_trad.update_layout(
        font_family='Inter', paper_bgcolor='#faf8f5',
        plot_bgcolor='#faf8f5', showlegend=False,
        coloraxis_showscale=False,
        height=380, margin=dict(t=10, b=10),
        yaxis=dict(autorange='reversed'),
    )
    st.plotly_chart(fig_trad, use_container_width=True)

    # Traducción directa vs indirecta
    st.markdown('<div class="section-title">Traducción directa vs. indirecta</div>',
                unsafe_allow_html=True)

    dir_gen = (
        dff[dff['genero_limpio'].notna() & dff['Directa/Indirecta'].notna()]
        .groupby(['genero_limpio', 'Directa/Indirecta'])
        .size().reset_index(name='n')
    )
    fig_dir = px.bar(
        dir_gen, x='genero_limpio', y='n',
        color='Directa/Indirecta',
        color_discrete_map={'sí': '#c0392b', 'no': '#bdc3c7', 'desconocido': '#ecf0f1'},
        barmode='group',
        labels={'genero_limpio': 'Género', 'n': 'Libros', 'Directa/Indirecta': 'Directa'},
        template='plotly_white',
    )
    fig_dir.update_layout(
        font_family='Inter', paper_bgcolor='#faf8f5',
        plot_bgcolor='#faf8f5', height=300,
        margin=dict(t=10, b=10),
        legend_title_text='¿Directa del chino?',
    )
    st.plotly_chart(fig_dir, use_container_width=True)

# ──────────────────────────────────────────────────────────────────────────────
# TAB 4: Editoriales & Geografía
# ──────────────────────────────────────────────────────────────────────────────
with tab4:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-title">Top editoriales</div>',
                    unsafe_allow_html=True)
        all_eds = []
        for val in dff['Editorial Traducción'].dropna():
            for e in str(val).split(';'):
                e = e.strip()
                if e and e not in ['nan', '']:
                    all_eds.append(e)

        top_eds = (
            pd.Series(Counter(all_eds))
            .reset_index()
            .rename(columns={'index': 'Editorial', 0: 'n'})
            .sort_values('n', ascending=False)
            .head(15)
        )
        top_eds.columns = ['Editorial', 'n']

        fig_eds = px.bar(
            top_eds, x='n', y='Editorial',
            orientation='h',
            color='n', color_continuous_scale=['#fdecea', '#c0392b'],
            text='n', template='plotly_white',
            labels={'n': 'Traducciones', 'Editorial': ''},
        )
        fig_eds.update_traces(textposition='outside')
        fig_eds.update_layout(
            font_family='Inter', paper_bgcolor='#faf8f5',
            plot_bgcolor='#faf8f5', showlegend=False,
            coloraxis_showscale=False,
            height=460, margin=dict(t=10, b=10),
            yaxis=dict(autorange='reversed'),
        )
        st.plotly_chart(fig_eds, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Ciudades de publicación</div>',
                    unsafe_allow_html=True)
        all_cities = []
        for val in dff['Lugar de publicación traducción'].dropna():
            for c in str(val).split(';'):
                c = c.strip()
                if c and c not in ['nan', '']:
                    all_cities.append(c)

        top_cities = (
            pd.Series(Counter(all_cities))
            .reset_index()
            .rename(columns={'index': 'Ciudad', 0: 'n'})
            .sort_values('n', ascending=False)
            .head(12)
        )
        top_cities.columns = ['Ciudad', 'n']

        fig_cities = px.bar(
            top_cities, x='n', y='Ciudad',
            orientation='h',
            color='n', color_continuous_scale=['#eaf4fb', '#2980b9'],
            text='n', template='plotly_white',
            labels={'n': 'Traducciones', 'Ciudad': ''},
        )
        fig_cities.update_traces(textposition='outside')
        fig_cities.update_layout(
            font_family='Inter', paper_bgcolor='#faf8f5',
            plot_bgcolor='#faf8f5', showlegend=False,
            coloraxis_showscale=False,
            height=460, margin=dict(t=10, b=10),
            yaxis=dict(autorange='reversed'),
        )
        st.plotly_chart(fig_cities, use_container_width=True)

    # Período histórico del original
    st.markdown('<div class="section-title">Período histórico de los originales</div>',
                unsafe_allow_html=True)

    periodo_counts = (
        dff['periodo_historico'].value_counts()
        .reset_index()
    )
    periodo_counts.columns = ['Período', 'n']

    PERIODO_ORDER = [
        'Clásico antiguo (Zhou/Reinos)', 'Han (206 a.C.–220 d.C.)',
        'Tang (618–907)', 'Song (960–1279)', 'Ming (1368–1644)',
        'Qing (1644–1912)', 'República (1912–1949)', 'RPC (desde 1949)',
        'Otro/Sin fechar', 'Desconocido',
    ]
    periodo_counts['order'] = periodo_counts['Período'].apply(
        lambda x: PERIODO_ORDER.index(x) if x in PERIODO_ORDER else 99
    )
    periodo_counts = periodo_counts.sort_values('order')

    fig_periodo = px.bar(
        periodo_counts, x='Período', y='n',
        color='n', color_continuous_scale=['#fdecea', '#c0392b'],
        text='n', template='plotly_white',
        labels={'n': 'Traducciones', 'Período': ''},
    )
    fig_periodo.update_traces(textposition='outside')
    fig_periodo.update_layout(
        font_family='Inter', paper_bgcolor='#faf8f5',
        plot_bgcolor='#faf8f5', showlegend=False,
        coloraxis_showscale=False,
        height=320, margin=dict(t=10, b=10),
        xaxis_tickangle=-30,
    )
    st.plotly_chart(fig_periodo, use_container_width=True)

    # Lengua meta
    st.markdown('<div class="section-title">Lengua meta de la traducción</div>',
                unsafe_allow_html=True)

    lengua_gen = (
        dff[dff['genero_limpio'].notna()]
        .groupby(['Lengua meta', 'genero_limpio'])
        .size().reset_index(name='n')
    )
    fig_lengua = px.bar(
        lengua_gen, x='Lengua meta', y='n',
        color='genero_limpio', color_discrete_map=COLORS,
        labels={'n': 'Traducciones', 'Lengua meta': '', 'genero_limpio': 'Género'},
        template='plotly_white',
    )
    fig_lengua.update_layout(
        font_family='Inter', paper_bgcolor='#faf8f5',
        plot_bgcolor='#faf8f5', height=320,
        margin=dict(t=10, b=10),
        legend_title_text='Género',
    )
    st.plotly_chart(fig_lengua, use_container_width=True)

# ──────────────────────────────────────────────────────────────────────────────
# TAB 5: Explorar corpus
# ──────────────────────────────────────────────────────────────────────────────
with tab5:
    st.markdown('<div class="section-title">Explorar el corpus</div>',
                unsafe_allow_html=True)

    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        busqueda = st.text_input("🔍 Buscar en título traducido", placeholder="Ej: Confucio, Sun Tzu, poema...")
    with col_s2:
        genero_exp = st.selectbox("Género", ['Todos'] + generos_disponibles)
    with col_s3:
        lengua_exp = st.selectbox("Lengua", ['Todas'] + lenguas_disponibles)

    cols_show = [
        'Título traducido', 'Autor portada', 'genero_limpio',
        'año_primera_ed', 'editorial_limpia', 'ciudad_pub',
        'Lengua meta', 'Directa/Indirecta', 'Notas (sí/no)',
    ]

    df_exp = dff[cols_show].copy()
    df_exp.columns = [
        'Título', 'Autor', 'Género', 'Año ed.',
        'Editorial', 'Ciudad', 'Lengua', 'Directa', 'Notas',
    ]

    if busqueda:
        df_exp = df_exp[df_exp['Título'].str.contains(busqueda, case=False, na=False)]
    if genero_exp != 'Todos':
        df_exp = df_exp[df_exp['Género'] == genero_exp]
    if lengua_exp != 'Todas':
        df_exp = df_exp[df_exp['Lengua'] == lengua_exp]

    st.markdown(f"**{len(df_exp)} registros** encontrados")
    st.dataframe(
        df_exp.sort_values('Año ed.', ascending=False),
        use_container_width=True,
        height=500,
    )

    # Descarga
    csv = df_exp.to_csv(index=False).encode('utf-8')
    st.download_button(
        "⬇️ Descargar selección como CSV",
        csv, "libros_china_seleccion.csv", "text/csv",
    )

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<hr style="margin-top:3rem;border-color:#eee;">
<p style="text-align:center;color:#aaa;font-size:0.75rem;padding:1rem 0;">
    Datos: Grupo TXICC — Traducción del chino al catalán/castellano (España, 2021) ·
    Dashboard: R. Indira Valentina Réquiz Molina ·
    <a href="https://github.com/rainvare" style="color:#c0392b;">GitHub</a>
</p>
""", unsafe_allow_html=True)
