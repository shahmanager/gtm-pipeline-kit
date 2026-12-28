from datetime import date

from gtmkit.io import read_accounts
from gtmkit.scoring import score_account


def test_score_range_and_breakdown():
    accounts = read_accounts("data/accounts.csv")
    assert accounts
    for account in accounts:
        score = score_account(account, as_of=date(2026, 12, 28))
        assert 0 <= score.total <= 100
        assert set(score.breakdown) == {"icp_fit", "signal_recency", "persona_clarity", "evidence_quality", "wedge_fit"}
        assert all(0 <= value <= 20 for value in score.breakdown.values())
        assert score.reasons


def test_recent_signal_scores_full_recency():
    accounts = read_accounts("data/accounts.csv")
    account = accounts[0]
    score = score_account(account, as_of=date(2025, 10, 10))
    assert score.breakdown["signal_recency"] == 20


def test_missing_signal_scores_zero_evidence():
    from gtmkit.models import Account

    account = Account(company="Example", segment="AI startup")
    score = score_account(account)
    assert score.breakdown["evidence_quality"] == 0
    assert score.breakdown["signal_recency"] == 0