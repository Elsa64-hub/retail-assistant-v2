import json

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from retail import SOURCE, load, priorities, snapshot, status, coverage, variation


def test_source():
    data = load()
    for r in data.itertuples():
        assert round(variation(r.ventes_7j_unites, r.ventes_7j_precedentes_unites), 1) == r.variation_ventes_pct
        assert (r.alerte == "Rupture") == (r.stock_actuel_unites == 0)
        assert (r.alerte == "Stock faible") == (0 < r.stock_actuel_unites < r.seuil_alerte_unites)


def test_boundaries():
    assert coverage(1, 0) is None and variation(1, 0) is None
    assert status(20, 20) == "Aucune alerte de stock"
    row = load().iloc[0]
    assert snapshot(row)[3] == "Rupture"
    assert snapshot(row, 12) == (12, -8, 1, "Stock faible")
    for invalid in [-1, 0.5]:
        with pytest.raises(ValueError):
            snapshot(row, invalid)


def test_ranking():
    data = load()
    for store, expected in [("Paris République", [1,4,8]), ("Lyon Part-Dieu", [1,4,5])]:
        ranked = priorities(data[data.magasin == store])
        assert ranked.id_produit.head(3).tolist() == [f"SKU-{i:03}" for i in expected]
    data.loc[1, "ventes_7j_unites"] = 0
    assert pd.isna(priorities(data).query("priorite == 'Élevée'").jours.iloc[-1])


def test_dashboard_and_actions():
    app = AppTest.from_file("app.py", default_timeout=20).run()
    for store, expected, first, count in [
        ("Paris République", [1,4,2,396], [0,84], 7),
        ("Lyon Part-Dieu", [0,5,1,357], [14,72], 6)]:
        app.sidebar.selectbox[0].select(store).run()
        assert not app.exception
        assert [int(m.value) for m in app.metric] == expected
        assert len(app.dataframe[0].value) == count
        assert [json.loads(c.proto.spec)["data"][0]["x"][0] for c in app.get("plotly_chart")] == first
    app.radio[0].set_value("Actions prioritaires").run()
    assert not app.exception
    assert any("03" in m.value and "Café moulu" in m.value for m in app.markdown)


def test_simulation():
    original = SOURCE.read_bytes()
    app = AppTest.from_file("app.py", default_timeout=20).run()
    app.radio[0].set_value("Simulateur").run()
    assert app.number_input[0].min == 0
    app.number_input[0].set_value(20).run()
    assert [m.value for m in app.metric] == ["0 u.", "20 u."]
    assert any("Aucune alerte de stock" in m.value for m in app.markdown)
    app.sidebar.selectbox[0].select("Lyon Part-Dieu").run()
    assert [m.value for m in app.metric] == ["14 u.", "14 u."]
    app.number_input[0].set_value(11).run()
    app.main.selectbox[0].select("Huile d'olive 1 L").run()
    assert app.number_input[0].value == 0
    assert any("Hausse des ventes" in m.value for m in app.markdown)
    assert not app.exception
    assert SOURCE.read_bytes() == original


def test_shortcuts_lyon():
    app = AppTest.from_file("app.py", default_timeout=20).run()
    app.sidebar.selectbox[0].select("Lyon Part-Dieu").run()
    assert app.metric[3].delta == "+9,8 %"
    assert [b.key for b in app.button if b.key] == ["sim-SKU-001", "sim-SKU-004", "sim-SKU-005"]
    app.button[0].click().run()
    assert app.radio[0].value == "Actions prioritaires"
    assert len(app.button) == 5
    app.button(key="sim-SKU-005").click().run()
    assert app.sidebar.selectbox[0].value == "Lyon Part-Dieu"
    assert app.main.selectbox[0].value == "Café moulu 250 g"
    assert app.metric[0].value == "8 u."
    app.radio[0].set_value("Tableau de bord").run()
    app.radio[0].set_value("Simulateur").run()
    assert app.main.selectbox[0].value == "Café moulu 250 g"
    assert not app.exception


def test_dashboard_milk_and_reset():
    original = SOURCE.read_bytes()
    app = AppTest.from_file("app.py", default_timeout=20).run()
    assert app.metric[3].delta == "+7,6 %"
    app.button(key="sim-SKU-001").click().run()
    assert app.radio[0].value == "Simulateur"
    app.number_input[0].set_value(30).run()
    fig = json.loads(app.get("plotly_chart")[0].proto.spec)
    assert fig["data"][0]["x"] == [0, 30]
    assert fig["layout"]["shapes"][0]["x0"] == 20
    content = " ".join(m.value for m in app.markdown)
    for expected in ["+30 u.", "+2,50 j", "+10 u.", "Aucune alerte de stock"]:
        assert expected in content
    app.button[0].click().run()
    assert app.number_input[0].value == 0
    assert [m.value for m in app.metric] == ["0 u.", "0 u."]
    assert not app.exception
    assert SOURCE.read_bytes() == original
