# 书 · Libros sobre China en España (1592–2021)

Dashboard interactivo del corpus de traducciones del chino al español y catalán publicadas en España desde 1592 hasta 2021.

**→ [Ver dashboard en vivo](https://libros-china-dashboard-rainvare.streamlit.app/)** 

---

## Qué muestra

| Sección | Contenido |
|---|---|
| 📅 Línea de tiempo | Publicaciones por año/década, por género y lengua meta |
| 📖 Géneros | Distribución, evolución temporal, notas y paratextos |
| ✍️ Autores & traductores | Top autores, brecha de género, traducción directa/indirecta |
| 🏛️ Editoriales & geografía | Top editoriales, ciudades, períodos históricos originales |
| 🔍 Explorar corpus | Búsqueda libre + descarga CSV |

## Dataset

- **Fuente:** Grupo de investigación TXICC — Traducción del chino al catalán/castellano
- **Registros:** 736 traducciones
- **Variables:** 44 columnas
- **Período:** 1592–2021

## Stack

`Python` · `Streamlit` · `Plotly` · `pandas` · `openpyxl`

---

## Deploy en Streamlit Cloud (recomendado — gratis)

### Paso 1: Crear repo en GitHub

```
libros-china-dashboard/
├── app.py
├── requirements.txt
├── litchintraesp_a2021m12.xlsx   ← el dataset
└── README.md
```

### Paso 2: Subir archivos al repo

En GitHub.com → tu repo → `Add file → Upload files`:
- Subir `app.py`, `requirements.txt`, `litchintraesp_a2021m12.xlsx`, `README.md`

### Paso 3: Deploy en Streamlit Cloud

1. Ir a **[share.streamlit.io](https://share.streamlit.io)**
2. Iniciar sesión con tu cuenta de GitHub
3. Click en **"New app"**
4. Completar:
   - **Repository:** `rainvare/libros-china-dashboard`
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Click **"Deploy"** → en 2–3 minutos tenés la URL

La URL tendrá el formato:
`https://rainvare-libros-china-dashboard-app-XXXX.streamlit.app`

---

## Deploy en Hugging Face Spaces (alternativa)

### Paso 1: Crear un Space

1. Ir a **[huggingface.co/spaces](https://huggingface.co/spaces)**
2. Click **"Create new Space"**
3. Configurar:
   - **Name:** `libros-china`
   - **SDK:** `Streamlit`
   - **Visibility:** Public

### Paso 2: Subir archivos

Opción A — desde la web de HuggingFace:
- Files → `Add file` → subir `app.py`, `requirements.txt`, `litchintraesp_a2021m12.xlsx`

Opción B — desde terminal con git:
```bash
git clone https://huggingface.co/spaces/rainvare/libros-china
cp app.py requirements.txt litchintraesp_a2021m12.xlsx libros-china/
cd libros-china
git add .
git commit -m "Initial deploy"
git push
```

La URL queda:
`https://huggingface.co/spaces/rainvare/libros-china`

---

## Ejecutar localmente

```bash
# Clonar el repo
git clone https://github.com/rainvare/libros-china-dashboard
cd libros-china-dashboard

# Instalar dependencias
pip install -r requirements.txt

# Correr
streamlit run app.py
```

Abre en `http://localhost:8501`

---

## Autor

**R. Indira Valentina Réquiz Molina**  
[GitHub](https://github.com/rainvare) · [Portfolio](https://rainvare.github.io/portfolio/)
