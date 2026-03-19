import streamlit as st
import pandas as pd
import os
import random

# ==========================================
# 1. CONFIGURACIÓN Y ESTILOS (Look Académico)
# ==========================================
st.set_page_config(page_title="Deutschlabor - Simulador de Alemán", page_icon="🇩🇪", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #f4f6f9; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    h1, h2, h3 { color: #2c3e50 !important; }
    
    /* Botones con acento alemán (Rojo y Oro) */
    .stButton>button { background-color: #c0392b; color: #ffffff; font-weight: bold; border-radius: 8px; border: none; transition: 0.3s; }
    .stButton>button:hover { background-color: #f1c40f; color: #2c3e50; }
    
    .header-box { background-color: #ffffff; padding: 20px; border-radius: 10px; border-left: 8px solid #c0392b; box-shadow: 0px 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }
    .formula-box { font-size: 1.2rem; padding: 15px; background-color: #e8f4f8; border-radius: 8px; color: #2c3e50; font-family: monospace; font-weight: bold; text-align: center; border: 1px dashed #2c3e50; margin-bottom: 15px;}
    
    /* Tablas de declinación */
    .dek-table { width: 100%; border-collapse: collapse; margin-bottom: 20px; background-color: white; text-align: center; }
    .dek-table th { background-color: #2c3e50; color: white; padding: 10px; border: 1px solid #ddd; }
    .dek-table td { padding: 10px; border: 1px solid #ddd; }
    .dek-nom { background-color: #e8f4ea; }
    .dek-akk { background-color: #e8f0f8; }
    .dek-dat { background-color: #fff3cd; }
    .dek-gen { background-color: #f8e8e8; }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. CARGA DE BASE DE DATOS (Wortschatz)
# ==========================================
@st.cache_data
def cargar_vocabulario():
    if not os.path.exists('wortschatz.csv'): return pd.DataFrame()
    try: return pd.read_csv('wortschatz.csv', encoding='utf-8')
    except: return pd.DataFrame()

df_vocab = cargar_vocabulario()

# ==========================================
# 3. MOTOR GRAMATICAL ALEMÁN
# ==========================================
gramatica = {
    "Präsens (Presente)": {
        "Indicativo": {
            "Afirmativa": {"f": "Sujeto + Verbo conjugado + (Dativ) + (Akkusativ) + Complemento", "e": "Der Lehrer erklärt dem Studenten die Lektion."},
            "Negativa": {"f": "Sujeto + Verbo conjugado + nicht/kein + Complemento", "e": "Der Lehrer erklärt die Lektion nicht."}
        },
        "Interrogativo": {
            "Afirmativa": {"f": "Verbo conjugado + Sujeto + Complemento + ?", "e": "Erklärt der Lehrer die Lektion?"},
            "Negativa": {"f": "Verbo conjugado + Sujeto + nicht + Complemento + ?", "e": "Erklärt der Lehrer die Lektion nicht?"}
        },
        "Imperativ": {
            "Afirmativa": {"f": "Verbo (raíz) + (Sujeto formal) + Complemento!", "e": "Erklären Sie die Lektion!"}
        }
    },
    "Perfekt (Pasado Hablado)": {
        "Indicativo": {
            "Afirmativa": {"f": "Sujeto + haben/sein + Complemento + PARTIZIP II", "e": "Ich habe einen Kaffee getrunken."},
            "Negativa": {"f": "Sujeto + haben/sein + nicht/kein + Complemento + PARTIZIP II", "e": "Ich habe keinen Kaffee getrunken."}
        },
        "Interrogativo": {
            "Afirmativa": {"f": "Haben/Sein + Sujeto + Complemento + PARTIZIP II + ?", "e": "Hast du einen Kaffee getrunken?"}
        }
    },
    "Futur I (Futuro)": {
        "Indicativo": {
            "Afirmativa": {"f": "Sujeto + werden (conjugado) + Complemento + VERBO INFINITIVO", "e": "Wir werden morgen nach Berlin fahren."},
            "Negativa": {"f": "Sujeto + werden + nicht + Complemento + VERBO INFINITIVO", "e": "Wir werden morgen nicht nach Berlin fahren."}
        },
        "Interrogativo": {
            "Afirmativa": {"f": "Werden + Sujeto + Complemento + VERBO INFINITIVO + ?", "e": "Werdet ihr morgen nach Berlin fahren?"}
        }
    }
}

# ==========================================
# 4. INTERFAZ PRINCIPAL
# ==========================================
st.markdown("""
<div class='header-box'>
    <h1 style='margin: 0;'>🇩🇪 Deutschlabor</h1>
    <p style='margin: 0; font-size: 1.1rem; color: #555;'>Simulador Estructural de Alemán: Vocabulario, Gramática y Casos.</p>
</div>
""", unsafe_allow_html=True)

tab_vocab, tab_gram, tab_cases, tab_reto = st.tabs(["📚 Wortschatz (Vocabulario)", "⚙️ Grammatik (Sintaxis)", "🧩 Deklinationen (Casos)", "🎲 Das Labor (Retos)"])

# --- PESTAÑA 1: VOCABULARIO Y BUSCADOR ---
with tab_vocab:
    st.markdown("### Buscador de Vocabulario")
    
    col_s, col_f = st.columns([2, 1])
    with col_s: busqueda = st.text_input("🔍 Buscar (Alemán o Español):", "")
    with col_f:
        cat_list = ["Todas"] + list(df_vocab["Categoría"].unique()) if not df_vocab.empty else ["Todas"]
        cat_filtro = st.selectbox("Filtrar por Categoría:", cat_list)
        
    if not df_vocab.empty:
        df_mostrar = df_vocab.copy()
        if busqueda:
            df_mostrar = df_mostrar[df_mostrar.apply(lambda row: row.astype(str).str.contains(busqueda, case=False).any(), axis=1)]
        if cat_filtro != "Todas":
            df_mostrar = df_mostrar[df_mostrar["Categoría"] == cat_filtro]
            
        st.dataframe(df_mostrar.reset_index(drop=True), use_container_width=True, height=450)
    else: st.warning("Por favor, sube el archivo 'wortschatz.csv' a tu repositorio.")

# --- PESTAÑA 2: GRAMÁTICA ---
with tab_gram:
    st.markdown("### Fórmulas Sintácticas Alemanas")
    
    c1, c2, c3 = st.columns(3)
    with c1: t_gen = st.selectbox("1. Zeit (Tiempo):", list(gramatica.keys()))
    with c2: m_gen = st.selectbox("2. Modus (Modo):", list(gramatica[t_gen].keys()))
    with c3: f_gen = st.radio("3. Form (Forma):", list(gramatica[t_gen][m_gen].keys()))
    
    datos_gram = gramatica[t_gen][m_gen][f_gen]
    
    st.markdown("#### 🧮 Fórmula Estructural")
    st.markdown(f"<div class='formula-box'>{datos_gram['f']}</div>", unsafe_allow_html=True)
    st.success(f"🇩🇪 **Beispiel (Ejemplo):** {datos_gram['e']}")

# --- PESTAÑA 3: CASOS Y DECLINACIONES (NUEVO) ---
with tab_cases:
    st.markdown("### Tablas Maestras de Declinación")
    st.write("El motor del alemán. El caso depende de la función de la palabra en la oración o de la preposición que la antecede.")
    
    st.markdown("#### 1. Artículos Definidos (der, die, das)")
    st.markdown("""
    <table class='dek-table'>
        <tr><th>Caso / Función</th><th>Maskulin (der)</th><th>Feminin (die)</th><th>Neutral (das)</th><th>Plural (die)</th></tr>
        <tr class='dek-nom'><td><b>Nominativ</b> (Sujeto)</td><td>der</td><td>die</td><td>das</td><td>die</td></tr>
        <tr class='dek-akk'><td><b>Akkusativ</b> (Objeto Directo)</td><td>den</td><td>die</td><td>das</td><td>die</td></tr>
        <tr class='dek-dat'><td><b>Dativ</b> (Objeto Indirecto)</td><td>dem</td><td>der</td><td>dem</td><td>den (+n)</td></tr>
        <tr class='dek-gen'><td><b>Genitiv</b> (Posesión)</td><td>des (+s)</td><td>der</td><td>des (+s)</td><td>der</td></tr>
    </table>
    """, unsafe_allow_html=True)

    st.markdown("#### 2. Pronombres Personales")
    st.markdown("""
    <table class='dek-table'>
        <tr><th>Nominativ (Sujeto)</th><th>Akkusativ (Obj. Directo)</th><th>Dativ (Obj. Indirecto)</th></tr>
        <tr class='dek-nom'><td>ich (yo)</td><td>mich (me)</td><td>mir (a mí)</td></tr>
        <tr class='dek-akk'><td>du (tú)</td><td>dich (te)</td><td>dir (a ti)</td></tr>
        <tr class='dek-dat'><td>er / sie / es</td><td>ihn / sie / es</td><td>ihm / ihr / ihm</td></tr>
        <tr class='dek-gen'><td>wir (nosotros)</td><td>uns (nos)</td><td>uns (a nosotros)</td></tr>
        <tr class='dek-nom'><td>ihr (ustedes)</td><td>euch (los)</td><td>euch (a ustedes)</td></tr>
        <tr class='dek-akk'><td>sie / Sie (ellos/Usted)</td><td>sie / Sie</td><td>ihnen / Ihnen</td></tr>
    </table>
    """, unsafe_allow_html=True)

# --- PESTAÑA 4: RETO AL AZAR ---
with tab_reto:
    st.markdown("### 🎲 Generador de Casos Prácticos")
    st.write("El sistema extraerá piezas de tu base de datos. Tu misión es unirlas respetando el tiempo verbal, el género y los casos (Akkusativ/Dativ).")
    
    if st.button("Generar Reto Estructural", use_container_width=True):
        if not df_vocab.empty:
            verbos = df_vocab[df_vocab["Categoría"] == "Verbo"]
            sustantivos = df_vocab[df_vocab["Categoría"] == "Sustantivo"]
            adjetivos = df_vocab[df_vocab["Categoría"] == "Adjetivo"]
            
            if not verbos.empty and not sustantivos.empty:
                v_azar = verbos.sample(1).iloc[0]
                s1_azar = sustantivos.sample(1).iloc[0]
                s2_azar = sustantivos.sample(1).iloc[0]
                adj_azar = adjetivos.sample(1).iloc[0] if not adjetivos.empty else None
                tiempo_azar = random.choice(list(gramatica.keys()))
                
                st.info(f"🎯 **Misión:** Redacta una oración lógica en **{tiempo_azar}**.")
                
                c_r1, c_r2 = st.columns(2)
                with c_r1:
                    st.markdown(f"**Verbo principal:** `{v_azar['Palabra']}` *(Tipo: {v_azar['Detalles']})*")
                    if adj_azar is not None:
                        st.markdown(f"**Adjetivo:** `{adj_azar['Palabra']}`")
                with c_r2:
                    st.markdown(f"**Sustantivo 1:** `{s1_azar['Detalles']} {s1_azar['Palabra']}`")
                    st.markdown(f"**Sustantivo 2:** `{s2_azar['Detalles']} {s2_azar['Palabra']}`")
                    
                st.warning("💡 **Tip:** Revisa si el verbo exige Dativo o Acusativo en la pestaña de Vocabulario para declinar correctamente los artículos de los sustantivos.")
        else: st.error("Carga el archivo CSV primero.")