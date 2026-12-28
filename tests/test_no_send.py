from pathlib import Path

FORBIDDEN = ("smtplib", "sendmail", "send_message", "SMTP(", "requests.post", "requests.put")


def test_no_send_code_paths():
    root = Path(__file__).resolve().parents[1]
    for path in (root / "gtmkit").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in FORBIDDEN:
            assert token not in text, f"{token} found in {path}"


def test_stage_command_does_not_send(monkeypatch, tmp_path):
    import gtmkit.cli as cli

    network_called = {"value": False}

    def fail(*args, **kwargs):
        network_called["value"] = True
        raise RuntimeError("network should not be called")

    monkeypatch.setattr("urllib.request.urlopen", fail, raising=False)
    args = type("Args", (), {})()
    args.log = str(tmp_path / "stages.jsonl")
    args.company = "Acme"
    args.to = "drafted"
    args.from_stage = None
    args.note = "test"
    args.demo = True
    assert cli.cmd_stage(args) == 0
    assert network_called["value"] is False