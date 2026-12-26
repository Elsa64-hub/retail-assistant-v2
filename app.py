import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from retail import COMMERCIAL, load, priorities, snapshot, variation

st.set_page_config(page_title="Retail Assistant", page_icon="📊", layout="wide")
st.markdown("""<style>
.block-container{padding-top:3.8rem;max-width:1450px}
h1{letter-spacing:-.04em;font-size:2rem}
[data-testid="stMetric"],[data-testid="stVerticalBlockBorderWrapper"]{
 background:white;border:1px solid #e1e7ef;border-radius:15px;
 box-shadow:0 3px 8px #18335805}
[data-testid="stMetric"]{padding:14px 18px}
[data-testid="stMetricValue"]{font-weight:650;letter-spacing:-.04em}
[data-testid="stSidebar"]{border-right:1px solid #e1e7ef}
[data-testid="stSidebar"] [role=radiogroup] label{
 padding:10px;width:100%;border-radius:9px}
[data-testid="stSidebar"] label:has(input:checked){background:#def4ef;color:#00685e}
[data-testid="stMetric"]{min-height:132px}
.st-key-kpi0 [data-testid="stMetric"]{border-top:4px solid #b42332}
.st-key-kpi1 [data-testid="stMetric"]{border-top:4px solid #b45309}
</style>""", unsafe_allow_html=True)


def days(value):
    return "Non calculable" if pd.isna(value) else f"{value:.2f} j".replace(".", ",")


def chart(frame, title, series):
    with st.container(border=True):
        st.markdown(f"**{title}**")
        labels = frame.produit.tolist()
        if series[0][0] == "ventes_7j_unites":
            labels = [f"{r.produit}  {trend(r.ventes_7j_unites, r.ventes_7j_precedentes_unites)}"
                      for r in frame.itertuples()]
        fig = go.Figure()
        for field, name, color in series:
            fig.add_bar(y=labels, x=frame[field].tolist(),
                        orientation="h", name=name, marker_color=color,
                        hovertemplate="%{y} · %{x} unités<extra>%{fullData.name}</extra>")
        fig.update_layout(height=395, margin=dict(t=0, b=0, l=0, r=10),
                          legend=dict(orientation="h", y=1.13), bargap=.32,
                          font=dict(color="#42546a"), plot_bgcolor="white",
                          xaxis=dict(gridcolor="#edf1f6", rangemode="tozero"),
                          yaxis=dict(autorange="reversed", automargin=True))
        st.plotly_chart(fig, theme=None, use_container_width=True)


def dashboard(frame, alerts):
    stock = frame.stock_actuel_unites
    values = [
        ("Ruptures", stock.eq(0).sum()),
        ("Stocks faibles", ((stock > 0) & (stock < frame.seuil_alerte_unites)).sum()),
        ("Alertes commerciales", frame.alerte.isin(COMMERCIAL).sum()),
        ("Unités vendues · 7 j", frame.ventes_7j_unites.sum()),
    ]
    for i, (col, (name, value)) in enumerate(zip(st.columns(4), values)):
        delta = trend(value, frame.ventes_7j_precedentes_unites.sum()) if name.startswith("Unités") else None
        col.container(key=f"kpi{i}").metric(name, int(value), delta=delta, delta_color="off",
                   help="Variation par rapport aux 7 jours précédents" if delta else None)
    heading, link = st.columns([2, 1])
    heading.subheader("À traiter en premier")
    link.button("Voir les actions prioritaires", on_click=navigate,
                args=("Actions prioritaires",), type="primary", use_container_width=True)
    if alerts.empty:
        st.info("Aucune alerte dans ce magasin.")
    else:
        for index, (col, row) in enumerate(zip(st.columns(3), alerts.head(3).itertuples()), 1):
            with col:
                intervention(index, row, compact=True)
    st.subheader("Stocks et ventes")
    left, right = st.columns(2)
    with left:
        chart(frame, "Stock et seuil de surveillance · unités", [
            ("stock_actuel_unites", "Disponible", "#08796D"),
            ("seuil_alerte_unites", "Seuil", "#B6C7DC")])
    with right:
        chart(frame, "Ventes par période · unités", [
            ("ventes_7j_unites", "7 derniers jours", "#4168BC"),
            ("ventes_7j_precedentes_unites", "7 jours précédents", "#B6C7DC")])
    st.subheader(f"Alertes du magasin · {len(alerts)}")
    table = alerts[["produit", "alerte", "priorite", "jours"]].copy()
    table["jours"] = table.jours.map(days)
    table.columns = ["Produit", "Alerte source", "Priorité", "Couverture estimée"]
    table["Variation sur 7 j"] = [trend(r.ventes_7j_unites, r.ventes_7j_precedentes_unites)
                                for r in alerts.itertuples()]
    st.dataframe(table, hide_index=True, use_container_width=True)


def navigate(page, product=None):
    st.session_state.nav = page
    if product:
        st.session_state.selection = product


def trend(current, previous):
    change = variation(current, previous)
    return "Non calculable" if change is None else f"{change:+.1f} %".replace(".", ",")


def intervention(rank, r, compact=False):
    color = {"Critique": "red", "Élevée": "orange", "Moyenne": "blue"}[r.priorite]
    with st.container(border=True):
        st.markdown(f"**{rank:02} · {r.produit}**")
        st.markdown(f":{color}-badge[{r.alerte}]　Priorité {r.priorite.lower()}")
        st.markdown(f"**{days(r.jours)}** de couverture estimée")
        st.write(f"Stock **{r.stock_actuel_unites} u.** · Seuil **{r.seuil_alerte_unites} u.**")
        if not compact:
            st.write(f"Ventes sur 7 jours · **{r.ventes_7j_unites} u.** "
                     f"({trend(r.ventes_7j_unites, r.ventes_7j_precedentes_unites)}) "
                     f"· Promotion · {r.en_promotion}")
            st.write(r.action_suggeree)
        if r.alerte in ("Rupture", "Stock faible"):
            st.button("Simuler un réapprovisionnement", key=f"sim-{r.id_produit}",
                      on_click=navigate, args=("Simulateur", r.produit),
                      use_container_width=compact)


def actions(alerts):
    st.caption("Priorité source puis couverture estimée croissante à priorité égale.")
    if alerts.empty:
        st.info("Aucune alerte dans ce magasin.")
    for rank, r in enumerate(alerts.itertuples(), 1):
        if rank == 1:
            st.subheader("À traiter en premier")
        if rank == 4:
            st.subheader("Autres interventions")
        intervention(rank, r)


def simulator(frame, store):
    st.caption("Réception hypothétique immédiate, sans autre mouvement. Ventes constantes "
               "au rythme des 7 derniers jours. Aucune commande ni prévision. Le CSV reste intact.")
    left, right, reset = st.columns([2, 1, 1], vertical_alignment="bottom")
    products = frame.produit.tolist()
    key = f"produit-{store}"
    if key not in st.session_state:
        st.session_state[key] = st.session_state.get("selection", products[0])
    product = left.selectbox("Produit", products, key=key)
    st.session_state.selection = product
    row = frame[frame.produit == product].iloc[0]
    qty_key = f"q-{store}-{row.id_produit}"
    qty = right.number_input("Unités reçues", min_value=0, step=1, key=qty_key)
    reset.button("Réinitialiser", on_click=st.session_state.update, args=({qty_key: 0},))
    threshold = int(row.seuil_alerte_unites)
    st.caption(f"{row.id_produit} · Seuil de surveillance · {threshold} u. "
               f"　 |　 Ventes sur 7 jours · {row.ventes_7j_unites} u.")
    before, after = snapshot(row), snapshot(row, qty)
    gain = "non calculable" if before[2] is None else "+" + days(after[2] - before[2])
    for col, title, result in zip(st.columns(2), [":blue-badge[Source] Avant",
                                      ":violet-badge[Simulation] Après réception"], [before, after]):
        stock, gap, duration, state = result
        color = {"Rupture": "red", "Stock faible": "orange"}.get(state, "green")
        with col.container(border=True):
            st.markdown(f"### {title}")
            st.metric("Stock disponible", f"{stock} u.")
            st.markdown(f":{color}-badge[{state}]")
            st.write(f"Écart au seuil · {gap:+d} u.")
            st.write(f"Couverture estimée · {days(duration)}")
    st.markdown(f"**Gains simulés**　 +{qty} u. de stock　 ·　 {gain} de couverture estimée")
    if row.alerte in COMMERCIAL:
        st.write(f"Alerte commerciale source inchangée · {row.alerte}")
    with st.container(border=True):
        st.markdown(f"**Stock en unités**　 ·　 Seuil de surveillance en pointillés · {threshold} u.")
        fig = go.Figure(go.Bar(x=[before[0], after[0]], y=["Source", "Simulation"],
                               orientation="h", marker_color=["#4168BC", "#7056B3"],
                               text=[before[0], after[0]], textposition="outside",
                               hovertemplate="%{y} · %{x} u.<extra></extra>"))
        fig.add_vline(x=threshold, line_dash="dash", line_color="#172A43")
        fig.update_layout(height=185, margin=dict(t=5, b=5, l=0, r=10), bargap=.48,
                          xaxis=dict(range=[0, max(1, threshold, after[0])*1.2], gridcolor="#edf1f6"),
                          yaxis=dict(autorange="reversed", automargin=True), plot_bgcolor="white")
        st.plotly_chart(fig, theme=None, use_container_width=True)


try:
    data = load()
except ValueError as error:
    st.error(str(error))
    st.stop()

pages = ["Tableau de bord", "Actions prioritaires", "Simulateur"]
with st.sidebar:
    st.markdown("## :material/storefront: Retail Assistant")
    st.caption("PILOTAGE DES STOCKS")
    store = st.selectbox("Magasin", data.magasin.unique().tolist())
    if st.session_state.get("active_store") != store:
        st.session_state.pop("selection", None)
        st.session_state.active_store = store
    page = st.radio("Navigation", pages, key="nav")
    st.divider()
    st.caption("Jeu de données fictif · Lecture seule")

frame = data[data.magasin == store]
alerts = priorities(frame)
st.caption(f"{store.upper()}　 /　 {len(frame)} références　 ·　 Dernière mise à jour "
           f"{frame.date_maj_stock.max():%d/%m/%Y à %H:%M}　 ·　 Données fictives")
st.title(page)
if page == pages[0]:
    dashboard(frame, alerts)
elif page == pages[1]:
    actions(alerts)
else:
    simulator(frame, store)
with st.expander("Sources et règles de calcul"):
    st.markdown("""
Source unique · `retail_assistant_magasin.csv`, filtrée par magasin. Ventes en unités cumulées.
Stock déclaré nul = rupture. Stock positif inférieur au seuil = stock faible.
Les alertes commerciales et priorités proviennent du fichier.

- Stock simulé = stock déclaré + réception saisie. Écart = stock − seuil.
- Couverture estimée en jours = 7 × stock / ventes sur 7 jours à rythme constant.
- Variation = 100 × (ventes récentes − précédentes) / ventes précédentes sur 7 jours.
- Diviseur nul = non calculable. Tri avant arrondi, couvertures inconnues en dernier
  dans chaque priorité, égalités départagées par identifiant produit.
""")
