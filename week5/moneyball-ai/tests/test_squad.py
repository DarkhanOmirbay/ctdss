"""Formation requirements and review heuristics use transparent rules."""
import pandas as pd

from scout import squad


def test_formations_require_eleven_players():
    for formation in squad.FORMATION_SLOTS:
        slots = squad.starters(formation)
        assert sum(slots.values()) == 11
        assert slots["Goalkeeper"] == 1
    assert squad.starters("3-5-2")["Centre-back"] == 3
    assert squad.starters("3-5-2")["Attacking midfield / wing"] == 0
    assert squad.starters("4-3-3 Attacking")["Central midfield"] == 3
    assert squad.starters(None) == squad.starters("4-2-3-1")


def test_sale_and_loan_reviews_do_not_treat_unknown_growth_as_decline():
    players = pd.DataFrame({
        "name": ["Older fringe", "Older key", "Unknown", "Young fringe", "Young regular"],
        "age": [30., 31., 30., 21., 22.], "pred_growth_pct": [-20., -30., float("nan"), 30., 10.],
        "minutes_share": [0.1, 0.7, 0.1, 0.1, 0.8], "minutes": [300, 2200, 300, 300, 2500],
        "contract_expiration_date": ["2028-06-30"] * 5, "value_t": [2e6] * 5,
    })
    assert squad.sell_candidates(players)["name"].tolist() == ["Older fringe"]
    assert squad.loan_candidates(players)["name"].tolist() == ["Young fringe"]
