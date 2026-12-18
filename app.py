import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os

st.set_page_config(page_title="Legális Szürkezóna & Manipuláció-Detektor", page_icon="⚖️", layout="wide")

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
Ez az alkalmazás olyan üzleti, spirituális és digitális modelleket boncolgat, amelyek **súlyos anyagi vagy lelki kárt okoznak**, 
mégis **teljesen legálisak** maradnak a jogi kiskapuk és a pszichológiai manipuláció miatt.
""")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📚 Katalógus & Kedvenc Érveik",
    "🔍 Élő Manipuláció-Detektor",
    "💸 'Megérési' Kalkulátor (Loser vs. Ötletgazda)",
    "📊 Jogi vs. Morális Mátrix",
    "➕ Új Taktika Hozzáadása"
])

df = pd.DataFrame(st.session_state["taktikak"])

# --- 1. FÜL: KATALÓGUS & KEDVENC ARGUMENTÁCIÓIK ---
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

                st.markdown("---")
                st.markdown("**🗣️ Kedvenc argumentációik (Top érvek és a valódi jelentésük):**")
                ervelesek = row.get("top_argumentaciok", [])
                for erv in ervelesek:
                    st.markdown(f"- {erv}")

# --- 2. FÜL: ÉLŐ MANIPULÁCIÓ-DETEKTOR ---
with tab2:
    st.subheader("🔍 Élő Szövegelemző & Manipuláció-Detektor")
    st.markdown("Illessz be ide egy gyanús toborzó üzenetet, reklámszöveget, e-mailt vagy prédikációt, és a motor megkeresi benne a tipikus manipulatív paneleket!")

    minta_szoveg = (
        "Szia! Nem akarlak zavarni, de eszembe jutottál! Egy olyan exkluzív projektben vagyok benne, "
        "amivel 6 hónap alatt elérheted az anyagi függetlenséget és a passzív jövedelmet. "
        "A munkahelyed a legnagyobb piramisjáték, itt viszont a saját főnököd lehetsz! "
        "Csak ma éjfélig tudok még 2 embert bevenni a mentorprogramba, utána bezárul a kapu. "
        "Ha nem lépsz most, 5 év múlva is ugyanott leszel, ahol most!"
    )

    vizsgalt_szoveg = st.text_area("Vizsgálandó szöveg:", value=minta_szoveg, height=160)

    MINTAK = {
        "Hamis sürgetés / FOMO (Mesterséges határidő)": [
            "csak ma", "éjfélig", "utolsó lehetőség", "bezárul a kapu", "korlátozott számú", "most vagy soha", "lemaradsz"
        ],
        "Passzív jövedelem / Könnyű meggazdagodás ígérete": [
            "passzív jövedelem", "anyagi függetlenség", "saját főnököd", "tengerpartról", "aludj és keress", "garantált", "tízszeresen"
        ],
        "Bűntudatkeltés / Az áldozat hibáztatása": [
            "nem akarod eléggé", "kifogások", "negatív", "hit kérdése", "szűk látókörű", "ugyanott leszel", "rabszolga"
        ],
        "Exkluzivitás / Hamis bizalomépítés (Love bombing)": [
            "eszembe jutottál", "exkluzív", "kiválasztott", "titkos módszer", "benne vagy a belső körben", "család vagyunk"
        ],
        "Kognitív átkeretezés (A termék/pénz elkendőzése)": [
            "nem eladunk", "lehetőséget adunk", "vess magot", "életminőség", "befektetés önmagadba", "mentorprogram"
        ]
    }

    if st.button("🔎 Szöveg átvilágítása", type="primary"):
        szoveg_lower = vizsgalt_szoveg.lower()
        talalatok = []
        osszes_talalat = 0

        for kategoria, kulcsszavak in MINTAK.items():
            megtalalt_szavak = [kw for kw in kulcsszavak if kw in szoveg_lower]
            if megtalalt_szavak:
                osszes_talalat += len(megtalalt_szavak)
                talalatok.append((kategoria, megtalalt_szavak))

        manipulacios_index = min(100, osszes_talalat * 18)

        col_d1, col_d2 = st.columns([1, 2])
        with col_d1:
            st.metric("Manipulációs Kockázati Index", f"{manipulacios_index} / 100")
            if manipulacios_index >= 60:
                st.error("🔴 MAGAS MANIPULÁCIÓS VESZÉLY: Több klasszikus pszichológiai csapda is azonosítható.")
            elif manipulacios_index >= 25:
                st.warning("🟡 KÖZEPES KOCKÁZAT: Gyanús marketing-panelek találhatók benne.")
            else:
                st.success("🟢 ALACSONY KOCKÁZAT: Nem tartalmaz tipikus szürkezónás hívószavakat.")

        with col_d2:
            if talalatok:
                st.markdown("**Azonosított manipulációs technikák:**")
                for kat, szavak in talalatok:
                    st.markdown(f"- **{kat}** → *Talált hívószavak:* `{', '.join(szavak)}`")
            else:
                st.info("A megadott minták alapján nem találtam tipikus manipulációs kulcsszavakat.")
# --- 3. FÜL: "MEGÉRÉSI" KALKULÁTOR (LOSER VS. ÖTLETGAZDA) ---
with tab3:
    st.subheader("💸 'Megérési' Kalkulátor: Mennyit bukik a 'Loser' vs. Mennyit nyer az Ötletgazda?")
    st.markdown("Modellezd, mennyibe kerül egy átlagos résztvevőnek a rendszer az **'ébredésig' (awakening)**, és mekkora vagyon koncentrálódik közben a piramis csúcsán!")

    model_nevek = [item["nev"] for item in st.session_state["taktikak"]]
    valasztott_modell_nev = st.selectbox("Válassz alapmodellt (vagy állítsd át a számokat kézzel):", model_nevek)
    aktiv_modell = next(item for item in st.session_state["taktikak"] if item["nev"] == valasztott_modell_nev)

    k_col1, k_col2 = st.columns(2)
    with k_col1:
        st.markdown("#### 👤 Az Átlagos Belépő ('Loser') Paraméterei")
        belepo_dij = st.number_input("Belépési / kezdőcsomag / kurzus díja (Ft):", min_value=0, max_value=10000000, value=int(aktiv_modell.get("def_belepo_koltseg", 150000)), step=10000)
        havi_kiadas = st.number_input("Havi kötelező vásárlás / adomány / előfizetés (Ft/hó):", min_value=0, max_value=2000000, value=int(aktiv_modell.get("def_havi_kiadas", 50000)), step=5000)
        havi_bevetel = st.number_input("Átlagos havi visszaosztás / jutalék (Ft/hó):", min_value=0, max_value=2000000, value=int(aktiv_modell.get("def_havi_bevetel", 10000)), step=2000)
        ebredes_honap = st.slider("Hány hónap alatt 'ébred fel' (mikor száll ki)?", min_value=1, max_value=120, value=int(aktiv_modell.get("def_ebredes_honap", 12)))

    with k_col2:
        st.markdown("#### 👑 Az Ötletgazda / Rendszergazda Skálázása")
        halozat_meret = st.number_input("Hány belépőt / áldozatot ér el a rendszer összesen (fő)?", min_value=10, max_value=1000000, value=int(aktiv_modell.get("def_halozat_meret", 2500)), step=100)
        otletgazda_reszesedes = st.slider("Ötletgazda(k) tiszta haszonkulcsa a befizetéseken (%):", min_value=10, max_value=95, value=65)
        jogvedelmi_koltseg = st.number_input("Ügyvédek, PR és 'jótékonysági' mosdatás éves költsége (M Ft):", min_value=0, max_value=500, value=15)

    # Számítások
    havi_netto_buko = havi_kiadas - havi_bevetel
    eves_loser_veszteseg = belepo_dij + (havi_netto_buko * min(12, ebredes_honap))
    teljes_loser_veszteseg = belepo_dij + (havi_netto_buko * ebredes_honap)

    osszes_befolyt_penz = halozat_meret * (belepo_dij + (havi_kiadas * ebredes_honap))
    otletgazda_brutto_nyeresege = osszes_befolyt_penz * (otletgazda_reszesedes / 100.0)
    otletgazda_netto_nyeresege = otletgazda_brutto_nyeresege - (jogvedelmi_koltseg * 1_000_000 * (ebredes_honap / 12.0))

    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Loser 1. évi vesztesége", f"-{eves_loser_veszteseg:,.0f} Ft".replace(",", " "))
    m2.metric(f"Loser teljes bukása ({ebredes_honap} hó)", f"-{teljes_loser_veszteseg:,.0f} Ft".replace(",", " "), delta="Ébredésig realizált kár", delta_color="inverse")
    m3.metric("Rendszer teljes bevétele", f"{osszes_befolyt_penz / 1_000_000:,.1f} M Ft".replace(",", " "))
    m4.metric("Ötletgazda(k) tiszta profitja", f"+{otletgazda_netto_nyeresege / 1_000_000:,.1f} M Ft".replace(",", " "), delta="Teljesen legális haszon")

    # Kumulatív görbe az ébredésig
    honapok = list(range(0, ebredes_honap + 1))
    loser_egyenleg = [-belepo_dij - (havi_netto_buko * h) for h in honapok]
    otletgazda_egyenleg_m = [((halozat_meret * (belepo_dij + havi_kiadas * h) * (otletgazda_reszesedes / 100.0)) / 1_000_000) for h in honapok]

    g_col1, g_col2 = st.columns(2)
    with g_col1:
        fig_loser = go.Figure()
        fig_loser.add_trace(go.Scatter(x=honapok, y=loser_egyenleg, mode="lines+markers", name="Belépő egyenlege (Ft)", line=dict(color="#ef4444", width=3)))
        fig_loser.add_vline(x=ebredes_honap, line_dash="dash", line_color="gray", annotation_text="Awakening (Kiszállás)")
        fig_loser.update_layout(title="👤 A 'Loser' pénzügyi lejtmenete az ébredésig (Ft)", xaxis_title="Hónapok száma", yaxis_title="Kumulatív egyenleg (Ft)", height=380)
        st.plotly_chart(fig_loser, use_container_width=True)

    with g_col2:
        fig_guru = go.Figure()
        fig_guru.add_trace(go.Scatter(x=honapok, y=otletgazda_egyenleg_m, mode="lines+markers", name="Ötletgazda profitja (M Ft)", line=dict(color="#10b981", width=3)))
        fig_guru.update_layout(title="👑 Az Ötletgazda(k) vagyongyarapodása (Millió Ft)", xaxis_title="Hónapok száma", yaxis_title="Kumulatív profit (M Ft)", height=380)
        st.plotly_chart(fig_guru, use_container_width=True)

# --- 4. FÜL: MÁTRIX GRAFIKON ---
with tab4:
    st.subheader("A 'Tökéletes Szürkezóna' Térképe")
    if not df.empty:
        fig = px.scatter(
            df,
            x="jogi_kockazat_1_10",
            y="moralis_kar_1_10",
            text="nev",
            color="kategoria",
            size=[18]*len(df),
            labels={
                "jogi_kockazat_1_10": "Jogi kockázat (1 = Teljesen legális, 10 = Határeset)",
                "moralis_kar_1_10": "Morális és anyagi kár (1 = Enyhe, 10 = Egzisztenciális pusztítás)"
            },
            range_x=[0, 11],
            range_y=[0, 11],
            height=520
        )
        fig.update_traces(textposition="top center")
        st.plotly_chart(fig, use_container_width=True)

# --- 5. FÜL: BŐVÍTÉS ---
with tab5:
    st.subheader("Új amorális üzleti elv rögzítése")
    with st.form("uj_taktika_form", clear_on_submit=True):
        nev = st.text_input("Taktika / Modell neve:")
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
        top_ervek_raw = st.text_area("Kedvenc argumentációik (soronként 1 érv, opcionálisan '→' jellel a fordítással):")

        col_s1, col_s2 = st.columns(2)
        with col_s1:
            jogi_kockazat = st.slider("Jogi kockázat (1–10):", 1, 10, 2)
        with col_s2:
            moralis_kar = st.slider("Morális / anyagi kár (1–10):", 1, 10, 8)

        submitted = st.form_submit_button("Hozzáadás a listához")
        if submitted and nev:
            ervek_lista = [sor.strip() for sor in top_ervek_raw.split("\n") if sor.strip()]
            uj_elem = {
                "id": f"custom_{len(st.session_state['taktikak'])+1}",
                "nev": nev,
                "kategoria": kategoria,
                "jogi_hatarvonal": jogi_hatarvonal,
                "pszichologiai_mechanizmus": pszichologiai_mechanizmus,
                "karosultak": karosultak,
                "jogi_kockazat_1_10": jogi_kockazat,
                "moralis_kar_1_10": moralis_kar,
                "tipikus_beveteli_modell": tipikus_beveteli_modell,
                "top_argumentaciok": ervek_lista,
                "def_belepo_koltseg": 100000,
                "def_havi_kiadas": 30000,
                "def_havi_bevetel": 0,
                "def_ebredes_honap": 12,
                "def_halozat_meret": 1000
            }
            st.session_state["taktikak"].append(uj_elem)
            st.success(f"Sikeresen hozzáadva: {nev}! Töltsd le alább a frissített JSON fájlt a GitHubhoz.")

    json_str = json.dumps(st.session_state["taktikak"], ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 Frissített taktikak.json letöltése (GitHub frissítéshez)",
        data=json_str,
        file_name="taktikak.json",
        mime="application/json"
    )
