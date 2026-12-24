from intel.config import normalize_phone, session_path_for, session_stem, telegram_accounts
from intel.paths import SESSIONS_DIR


def test_normalize_phone_strips_spaces():
    assert normalize_phone("+1 628 800 7728") == "+16288007728"


def test_session_stem_strips_telethon_suffixes():
    assert session_stem("kingshark615") == "kingshark615"
    assert session_stem("kingshark615.session") == "kingshark615"
    assert session_stem("kingshark615.session-journal") == "kingshark615"


def test_session_path_stays_inside_sessions_folder():
    path = session_path_for("kingshark615")
    assert path == str((SESSIONS_DIR / "kingshark615").resolve())


def test_telegram_accounts_reads_acc_blocks(monkeypatch):
    monkeypatch.setenv("ACC1_SESSION_NAME", "kingshark615")
    monkeypatch.setenv("ACC1_API_ID", "12345")
    monkeypatch.setenv("ACC1_API_HASH", "hash")
    monkeypatch.setenv("ACC1_PHONE", "+1 628 800 7728")
    monkeypatch.delenv("ACC2_SESSION_NAME", raising=False)
    accounts = telegram_accounts()
    match = [item for item in accounts if item["name"] == "kingshark615"]
    assert match
    assert match[0]["api_id"] == 12345
    assert match[0]["phone"] == "+16288007728"
    assert match[0]["session"].endswith("sessions\\kingshark615") or match[0]["session"].endswith("sessions/kingshark615")
