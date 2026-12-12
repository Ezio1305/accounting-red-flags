import json
from pathlib import Path

import pytest

from redflags import checks, edgar, footnotes, loaders
from redflags.model import Financials

ROOT = Path(__file__).resolve().parents[1]


def neutral_pair():
    base = dict(revenue=100, cogs=60, sga=20, depreciation=5, net_income=10, cfo=10,
                receivables=10, current_assets=40, ppe_net=40, total_assets=100,
                current_liabilities=20, long_term_debt=20)
    return Financials("x", years={"2023": dict(base), "2024": dict(base)})


def test_beneish_neutral_company_scores_minus_2_48():
    # All indices 1.0 and zero accruals -> constant + sum of weights.
    res, _ = checks.beneish_components(neutral_pair(), "2023", "2024")
    assert res["m_score"] == pytest.approx(-2.48, abs=1e-9)
    assert checks.beneish_m_score(neutral_pair()).status == "OK"


def test_beneish_dsri_jump_raises_score():
    f = neutral_pair()
    f.years["2024"]["receivables"] = 30  # receivables triple, sales flat
    res, _ = checks.beneish_components(f, "2023", "2024")
    assert res["DSRI"] == pytest.approx(3.0)
    assert res["m_score"] > checks.BENEISH_FLAG


def test_beneish_missing_optional_items_are_neutral():
    f = neutral_pair()
    for y in f.years.values():
        del y["sga"], y["depreciation"]
    res, _ = checks.beneish_components(f, "2023", "2024")
    assert set(res["assumed_neutral"]) == {"SGAI", "DEPI"}
    assert res["m_score"] == pytest.approx(-2.48, abs=1e-9)


def test_groupon_style_adjusted_profit_with_official_loss_flags():
    # Groupon 2010 (S-1, 2011): ACSOI ~ +$61m vs operating loss ~ -$420m.
    f = Financials("Groupon-like", years={"2010": {
        "revenue": 713e6, "adjusted_profit": 61e6, "gaap_profit_for_adjusted": -420e6}})
    assert checks.adjusted_vs_gaap(f).status == "FLAG"


def test_examples_give_expected_verdicts():
    good = [r.status for r in checks.run_all(loaders.load_any(ROOT / "examples/steady_traders_ltd.xlsx"))]
    bad = {r.check: r.status for r in checks.run_all(loaders.load_any(ROOT / "examples/fast_growth_ltd.xlsx"))}
    assert "FLAG" not in good
    assert bad["cash_vs_profit"] == bad["receivables_vs_sales"] == bad["beneish_m_score"] == "FLAG"


def test_loader_understands_labels_and_brackets(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("company,Test Co\nLine item,FY2023,FY2024\nTurnover,\"1,000\",\"1,200\"\n"
                 "Profit after tax,(50),80\nTrade receivables,100,130\n")
    f = loaders.load_any(p)
    assert f.name == "Test Co"
    assert f.years["2023"]["net_income"] == -50
    assert f.years["2024"]["revenue"] == 1200


def test_edgar_parser_merges_tags_and_skips_quarters():
    usd = lambda items: {"units": {"USD": items}}
    fy = lambda s, e, v, filed="2025-02-01", form="10-K": dict(start=s, end=e, val=v, form=form, filed=filed)
    facts = {"entityName": "Demo Inc", "cik": 1, "facts": {"us-gaap": {
        "SalesRevenueNet": usd([fy("2022-01-01", "2022-12-31", 900)]),
        "RevenueFromContractWithCustomerExcludingAssessedTax": usd([
            fy("2023-01-01", "2023-12-31", 1000),
            fy("2023-10-01", "2023-12-31", 300, form="10-Q")]),
        "NetIncomeLoss": usd([fy("2022-01-01", "2022-12-31", 90),
                              fy("2023-01-01", "2023-12-31", 80, filed="2024-02-01"),
                              fy("2023-01-01", "2023-12-31", 85, filed="2025-02-01")]),  # restated
        "Assets": usd([dict(end="2022-12-31", val=500, form="10-K", filed="2023-02-01"),
                       dict(end="2023-12-31", val=550, form="10-K", filed="2024-02-01")]),
    }}}
    f = edgar.parse_facts(facts)
    assert f.sorted_years() == ["2022", "2023"]
    assert f.years["2022"]["revenue"] == 900 and f.years["2023"]["revenue"] == 1000
    assert f.years["2023"]["net_income"] == 85
    assert f.years["2023"]["total_assets"] == 550


def test_footnote_scan_finds_wirecard_style_language():
    text = ("Cash of EUR 1.9 billion is held in trust accounts with third-party banks. "
            "The auditor identified a material weakness. Transactions with related parties "
            "are described in Note 12.")
    res = footnotes.scan(text)
    cats = res["by_category"]
    assert "Receivables / cash" in cats and "Auditor / controls" in cats and "Related parties" in cats
