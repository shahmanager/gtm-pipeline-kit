from gtmkit.io import read_accounts
from gtmkit.models import Account
from gtmkit.signals import build_hook, signal_status


def test_all_sample_accounts_have_verified_signals():
    accounts = read_accounts("data/accounts.csv")
    for account in accounts:
        status, url, signal_date = signal_status(account)
        assert status == "verified", account.company
        assert url == account.signal_url
        assert signal_date == account.signal_date


def test_unverified_account_does_not_build_hook():
    account = Account(company="Example", public_signal="Has a signal but no URL or date")
    status, url, signal_date = signal_status(account)
    hook = build_hook(account)
    assert status == "unverified"
    assert url is None
    assert signal_date is None
    assert hook.verified is False
    assert "Unverified" in hook.text
    assert "No hook was built" in hook.text


def test_verified_hook_contains_source_url():
    accounts = read_accounts("data/accounts.csv")
    hook = build_hook(accounts[0])
    assert hook.verified is True
    assert hook.source_url == accounts[0].signal_url
    assert hook.source_date == accounts[0].signal_date
    assert accounts[0].signal_url in hook.text or accounts[0].company in hook.text