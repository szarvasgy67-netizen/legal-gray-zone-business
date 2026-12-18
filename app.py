import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os

st.set_page_config(page_title="Legális Szürkezóna Katalógus", page_icon="⚖️", layout="wide")

DATA_FILE = "taktikak.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

if "taktikak" not in st.session_state:
    st.session_state["taktikak"] = load_data()

st.title("⚖️ Legális Szürkezóna: Amorális, de Büntetlen Üzleti Elvek")
st.markdown("""
Ez az alkalmazás olyan üzleti és manipulációs modelleket rendszerez, amelyek **súlyos anyagi vagy lelki kárt okoznak**, 
mégis **teljesen legálisak** maradnak a jogi kiskapuk, az önkéntesség látszata vagy az információs aszimmetria miatt.
""")

tab1, tab2, tab3 = st.tabs([
    "📚 Katalógus & Elemzés", 
    "📊 Jogi Kockázat vs. Morális Kár Mátrix", 
    "➕ Új Taktika Hozzáadása"
])

df = pd.DataFrame(st.session_state["taktikak"])

# --- 1. FÜL: KATALÓGUS ---
with tab1:
    if not df.empty:
        kategoriak = ["Összes kategória"] + sorted(df["kategoria"].unique().tolist())
        valasztott_kat = st.selectbox("Szűrés kategória szerint:", kategoriak)
        
        szurt_df = df if valasztott_kat == "Összes kategória" else df[df["kategoria"] == valasztott_kat]
        
        for _, row in szurt_df.iterrows():
            with st.expander(f"🚨 {row['nev']}  |  Jogi kockázat: {row['jogi_kockazat_1_10']}/10  |  Morális kár: {row['moralis_kar_1_10']}/10", expanded=True):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f"**🛡️ Miért nem bünteti a jog?**\n{row['jogi_hatarvonal']}")
                    st.markdown(f"**💰 Bevételi modell:** `{row['tipikus_beveteli_modell']}`")
                with c2:
                    st.markdown(f"**🧠 Pszichológiai trükk:**\n{row['pszichologiai_mechanizmus']}")
                    st.markdown(f"**🎯 Kik a károsultak?**\n{row['karosultak']}")

# --- 2. FÜL: MÁTRIX GRAFIKON ---
with tab2:
    st.subheader("A 'Tökéletes Szürkezóna' Térképe")
    st.caption("A bal felső sarokba eső modellek a legveszélyesebbek: minimális jogi kockázat mellett maximális társadalmi/egyéni kárt okoznak.")
    
    if not df.empty:
        fig = px.scatter(
            df,
            x="jogi_kockazat_1_10",
            y="moralis_kar_1_10",
            text="nev",
            color="kategoria",
            size=[18]*len(df),
            labels={
                "jogi_kockazat_1_10": "Jogi / Büntetőjogi kockázat (1 = Teljesen legális, 10 = Határeset)",
                "moralis_kar_1_10": "Morális és anyagi kár (1 = Enyhe, 10 = Egzisztenciális pusztítás)"
            },
            range_x=[0, 11],
            range_y=[0, 11],
            height=550
        )
        fig.update_traces(textposition="top center")
        st.plotly_chart(fig, use_container_width=True)

# --- 3. FÜL: BŐVÍTÉS ---
with tab3:
    st.subheader("Új amorális üzleti elv rögzítése")
    with st.form("uj_taktika_form", clear_on_submit=True):
        nev = st.text_input("Taktika / Modell neve (pl. 'Ingyenes termékbemutató nyugdíjasoknak'):")
        kategoria = st.selectbox("Kategória:", [
            "Közösségi és hálózati manipuláció",
            "Érzelmi és transzcendens kizsákmányolás",
            "Digitális és szerződéses csapdák",
            "Információs aszimmetria",
            "Pénzügyi és hitelkonstrukciók",
            "Egyéb szürkezóna"
        ])
        jogi_hatarvonal = st.text_area("Miért nem bünteti a jog? (Jogi kiskapu):")
        pszichologiai_mechanizmus = st.text_area("Milyen pszichológiai gyengeségre épít?")
        karosultak = st.text_input("Kik a tipikus károsultak?")
        tipikus_beveteli_modell = st.text_input("Hogyan keletkezik belőle a pénz?")
        
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            jogi_kockazat = st.slider("Jogi kockázat (1–10):", 1, 10, 2)
        with col_s2:
            moralis_kar = st.slider("Morális / anyagi kár (1–10):", 1, 10, 8)
            
        submitted = st.form_submit_button("Hozzáadás a listához")
        if submitted and nev:
            uj_elem = {
                "id": f"custom_{len(st.session_state['taktikak'])+1}",
                "nev": nev,
                "kategoria": kategoria,
                "jogi_hatarvonal": jogi_hatarvonal,
                "pszichologiai_mechanizmus": pszichologiai_mechanizmus,
                "karosultak": karosultak,
                "jogi_kockazat_1_10": jogi_kockazat,
                "moralis_kar_1_10": moralis_kar,
                "tipikus_beveteli_modell": tipikus_beveteli_modell
            }
            st.session_state["taktikak"].append(uj_elem)
            st.success(f"Sikeresen hozzáadva: {nev}! Töltsd le alább a frissített JSON fájlt, hogy a GitHub repódban is megmaradjon.")

    # Letöltés gomb, hogy a Streamlit Cloudon hozzáadott elemeket visszamenthesd GitHubra
    json_str = json.dumps(st.session_state["taktikak"], ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 Frissített taktikak.json letöltése (GitHub frissítéshez)",
        data=json_str,
        file_name="taktikak.json",
        mime="application/json"
    )
