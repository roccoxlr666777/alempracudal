import streamlit as st
import pandas as pd
import os
import random

# ==========================================
# 1. CONFIGURACIÓN Y ESTILOS
# ==========================================
st.set_page_config(page_title="Deutschlabor - Simulador de Alemán", page_icon="🇩🇪", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #f4f6f9; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    h1, h2, h3, h4 { color: #2c3e50 !important; }
    
    .stButton>button { background-color: #c0392b; color: #ffffff; font-weight: bold; border-radius: 8px; border: none; transition: 0.3s; width: 100%;}
    .stButton>button:hover { background-color: #f1c40f; color: #2c3e50; }
    
    .header-box { background-color: #ffffff; padding: 20px; border-radius: 10px; border-left: 8px solid #c0392b; box-shadow: 0px 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }
    .formula-box { font-size: 1.1rem; padding: 15px; background-color: #e8f4f8; border-radius: 8px; color: #2c3e50; font-family: monospace; font-weight: bold; text-align: center; border: 1px dashed #2c3e50; margin-bottom: 15px;}
    
    /* Tablas de declinación */
    .dek-table { width: 100%; border-collapse: collapse; margin-bottom: 30px; background-color: white; text-align: center; font-size: 0.95rem; }
    .dek-table th { background-color: #2c3e50; color: white; padding: 10px; border: 1px solid #ddd; }
    .dek-table td { padding: 10px; border: 1px solid #ddd; }
    .dek-nom { background-color: #e8f4ea; }
    .dek-akk { background-color: #e8f0f8; }
    .dek-dat { background-color: #fff3cd; }
    .dek-gen { background-color: #f8e8e8; }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. CARGA DE BASE DE DATOS
# ==========================================
@st.cache_data
def cargar_vocabulario():
    if not os.path.exists('wortschatz.csv'): return pd.DataFrame()
    try: return pd.read_csv('wortschatz.csv', encoding='utf-8')
    except: return pd.DataFrame()

df_vocab = cargar_vocabulario()

# ==========================================
# 3. MOTOR GRAMATICAL (AHORA CON NICHT vs KEIN)
# ==========================================
gramatica = {
    "Präsens (Presente)": {
        "Indicativo": {
            "Afirmativa": {"f": "Sujeto + Verbo conjugado + (Dativ) + (Akkusativ) + Comp.", "e": "Der Anwalt schreibt dem Richter den Brief."},
            "Negativa con 'nicht' (Acciones)": {"f": "Sujeto + Verbo conjugado + Comp. + nicht", "e": "Der Anwalt schreibt den Brief nicht. (El abogado no escribe la carta)."},
            "Negativa con 'kein' (Cosas)": {"f": "Sujeto + Verbo conjugado + kein- + Sustantivo", "e": "Der Anwalt schreibt keinen Brief. (El abogado no escribe ninguna carta)."}
        },
        "Interrogativo": {
            "Afirmativa": {"f": "Verbo conjugado + Sujeto + Comp. + ?", "e": "Schreibt der Anwalt den Brief?"},
            "Negativa": {"f": "Verbo conjugado + Sujeto + Comp. + nicht + ?", "e": "Schreibt der Anwalt den Brief nicht?"}
        },
        "Imperativ (Órdenes)": {
            "Afirmativa": {"f": "Verbo (raíz) + (Sujeto formal) + Comp.!", "e": "Schreiben Sie den Brief!"},
            "Negativa": {"f": "Verbo (raíz) + (Sujeto) + Comp. + nicht!", "e": "Schreiben Sie den Brief nicht!"}
        }
    },
    "Perfekt (Pasado Hablado)": {
        "Indicativo": {
            "Afirmativa": {"f": "Sujeto + haben/sein + Comp. + PARTIZIP II", "e": "Wir haben den Vertrag unterschrieben."},
            "Negativa con 'nicht'": {"f": "Sujeto + haben/sein + Comp. + nicht + PARTIZIP II", "e": "Wir haben den Vertrag nicht unterschrieben."},
            "Negativa con 'kein'": {"f": "Sujeto + haben/sein + kein- + Sustantivo + PARTIZIP II", "e": "Wir haben keinen Vertrag unterschrieben."}
        },
        "Interrogativo": {
            "Afirmativa": {"f": "Haben/Sein + Sujeto + Comp. + PARTIZIP II + ?", "e": "Habt ihr den Vertrag unterschrieben?"}
        }
    },
    "Futur I (Futuro)": {
        "Indicativo": {
            "Afirmativa": {"f": "Sujeto + werden (conjugado) + Comp. + VERBO INFINITIVO", "e": "Ich werde morgen das Geld bezahlen."},
            "Negativa con 'nicht'": {"f": "Sujeto + werden + Comp. + nicht + VERBO INFINITIVO", "e": "Ich werde morgen das Geld nicht bezahlen."},
            "Negativa con 'kein'": {"f": "Sujeto + werden + morgen + kein- + Sustantivo + INFINITIVO", "e": "Ich werde morgen kein Geld bezahlen."}
        },
        "Interrogativo": {
            "Afirmativa": {"f": "Werden + Sujeto + Comp. + VERBO INFINITIVO + ?", "e": "Wirst du das Geld bezahlen?"}
        }
    }
}

# ==========================================
# 4. INTERFAZ PRINCIPAL
# ==========================================
st.markdown("<div class='header-box'><h1 style='margin: 0;'>🇩🇪 Deutschlabor</h1><p style='margin: 0; font-size: 1.1rem; color: #555;'>Simulador Estructural de Alemán</p></div>", unsafe_allow_html=True)

tab_vocab, tab_gram, tab_cases, tab_reto = st.tabs(["📚 Wortschatz", "⚙️ Grammatik", "🧩 Deklinationen", "🎲 Das Labor"])

# --- PESTAÑA 1: VOCABULARIO ---
with tab_vocab:
    st.markdown("### Buscador de Vocabulario")
    col_s, col_f = st.columns([2, 1])
    with col_s: busqueda = st.text_input("🔍 Buscar (Alemán o Español):", "")
    with col_f:
        cat_list = ["Todas"] + list(df_vocab["Categoría"].unique()) if not df_vocab.empty else ["Todas"]
        cat_filtro = st.selectbox("Filtrar por Categoría:", cat_list)
        
    if not df_vocab.empty:
        df_mostrar = df_vocab.copy()
        if busqueda: df_mostrar = df_mostrar[df_mostrar.apply(lambda row: row.astype(str).str.contains(busqueda, case=False).any(), axis=1)]
        if cat_filtro != "Todas": df_mostrar = df_mostrar[df_mostrar["Categoría"] == cat_filtro]
        st.dataframe(df_mostrar.reset_index(drop=True), use_container_width=True, height=450)
    else: st.warning("Sube el archivo 'wortschatz.csv'.")

# --- PESTAÑA 2: GRAMÁTICA ---
with tab_gram:
    st.markdown("### Fórmulas Sintácticas Alemanas")
    c1, c2, c3 = st.columns(3)
    with c1: t_gen = st.selectbox("1. Zeit (Tiempo):", list(gramatica.keys()))
    with c2: m_gen = st.selectbox("2. Modus (Modo):", list(gramatica[t_gen].keys()))
    with c3: f_gen = st.radio("3. Form (Forma):", list(gramatica[t_gen][m_gen].keys()))
    
    datos_gram = gramatica[t_gen][m_gen][f_gen]
    st.markdown(f"<div class='formula-box'>{datos_gram['f']}</div>", unsafe_allow_html=True)
    st.success(f"🇩🇪 **Beispiel (Ejemplo):** {datos_gram['e']}")

# --- PESTAÑA 3: CASOS Y DECLINACIONES (EXPANDIDO) ---
with tab_cases:
    st.markdown("### Tablas Maestras de Declinación")
    
    st.markdown("#### 1. Artículos Definidos (El, La, Los)")
    st.markdown("""<table class='dek-table'>
        <tr><th>Caso</th><th>Maskulin (der)</th><th>Feminin (die)</th><th>Neutral (das)</th><th>Plural (die)</th></tr>
        <tr class='dek-nom'><td><b>Nominativ</b></td><td>der</td><td>die</td><td>das</td><td>die</td></tr>
        <tr class='dek-akk'><td><b>Akkusativ</b></td><td>den</td><td>die</td><td>das</td><td>die</td></tr>
        <tr class='dek-dat'><td><b>Dativ</b></td><td>dem</td><td>der</td><td>dem</td><td>den (+n)</td></tr>
        <tr class='dek-gen'><td><b>Genitiv</b></td><td>des (+s)</td><td>der</td><td>des (+s)</td><td>der</td></tr>
    </table>""", unsafe_allow_html=True)

    st.markdown("#### 2. Artículos Indefinidos (Un, Una) y Negativos (kein)")
    st.markdown("""<table class='dek-table'>
        <tr><th>Caso</th><th>Maskulin (ein/kein)</th><th>Feminin (eine/keine)</th><th>Neutral (ein/kein)</th><th>Plural (Solo keine)</th></tr>
        <tr class='dek-nom'><td><b>Nominativ</b></td><td>ein / kein</td><td>eine / keine</td><td>ein / kein</td><td>keine</td></tr>
        <tr class='dek-akk'><td><b>Akkusativ</b></td><td>einen / keinen</td><td>eine / keine</td><td>ein / kein</td><td>keine</td></tr>
        <tr class='dek-dat'><td><b>Dativ</b></td><td>einem / keinem</td><td>einer / keiner</td><td>einem / keinem</td><td>keinen (+n)</td></tr>
    </table>""", unsafe_allow_html=True)

    st.markdown("#### 3. Pronombres Posesivos (Modelo: 'mein' - mi/mío)")
    st.info("💡 La terminación de *mein* aplica exactamente igual para *dein* (tu), *sein* (su de él), *ihr* (su de ella), *unser* (nuestro), etc.")
    st.markdown("""<table class='dek-table'>
        <tr><th>Caso</th><th>Maskulin</th><th>Feminin</th><th>Neutral</th><th>Plural</th></tr>
        <tr class='dek-nom'><td><b>Nominativ</b></td><td>mein</td><td>meine</td><td>mein</td><td>meine</td></tr>
        <tr class='dek-akk'><td><b>Akkusativ</b></td><td>meinen</td><td>meine</td><td>mein</td><td>meine</td></tr>
        <tr class='dek-dat'><td><b>Dativ</b></td><td>meinem</td><td>meiner</td><td>meinem</td><td>meinen (+n)</td></tr>
        <tr class='dek-gen'><td><b>Genitiv</b></td><td>meines (+s)</td><td>meiner</td><td>meines (+s)</td><td>meiner</td></tr>
    </table>""", unsafe_allow_html=True)

    st.markdown("#### 4. Pronombres Personales")
    st.markdown("""<table class='dek-table'>
        <tr><th>Nominativ (Sujeto)</th><th>Akkusativ (Obj. Directo)</th><th>Dativ (Obj. Indirecto)</th></tr>
        <tr class='dek-nom'><td>ich (yo)</td><td>mich (me)</td><td>mir (a mí)</td></tr>
        <tr class='dek-akk'><td>du (tú)</td><td>dich (te)</td><td>dir (a ti)</td></tr>
        <tr class='dek-dat'><td>er / sie / es</td><td>ihn / sie / es</td><td>ihm / ihr / ihm</td></tr>
        <tr class='dek-gen'><td>wir (nosotros)</td><td>uns (nos)</td><td>uns (a nosotros)</td></tr>
        <tr class='dek-nom'><td>ihr (ustedes)</td><td>euch (los)</td><td>euch (a ustedes)</td></tr>
        <tr class='dek-akk'><td>sie / Sie (ellos/Usted)</td><td>sie / Sie</td><td>ihnen / Ihnen</td></tr>
    </table>""", unsafe_allow_html=True)

# --- PESTAÑA 4: RETO AL AZAR ---
with tab_reto:
    st.markdown("### 🎲 Generador de Casos Prácticos")
    if st.button("Generar Reto Estructural"):
        if not df_vocab.empty:
            verbos = df_vocab[df_vocab["Categoría"] == "Verbo"]
            sustantivos = df_vocab[df_vocab["Categoría"] == "Sustantivo"]
            
            if not verbos.empty and len(sustantivos) > 1:
                v_azar = verbos.sample(1).iloc[0]
                s1_azar = sustantivos.sample(1).iloc[0]
                s2_azar = sustantivos.sample(1).iloc[0]
                tiempo_azar = random.choice(list(gramatica.keys()))
                
                st.info(f"🎯 **Misión:** Redacta una oración lógica en **{tiempo_azar}**.")
                c_r1, c_r2 = st.columns(2)
                with c_r1: st.markdown(f"**Verbo:** `{v_azar['Palabra']}` *(Exige: {v_azar['Detalles']})*")
                with c_r2:
                    st.markdown(f"**Sustantivo 1:** `{s1_azar['Detalles']} {s1_azar['Palabra']}`")
                    st.markdown(f"**Sustantivo 2:** `{s2_azar['Detalles']} {s2_azar['Palabra']}`")
                st.warning("💡 **Tip:** Revisa la pestaña de 'Deklinationen' si el verbo exige Dativ o Akkusativ.")
        else: st.error("Carga el archivo CSV primero.")
