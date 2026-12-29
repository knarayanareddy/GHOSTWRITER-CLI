import logging
import stat
from pathlib import Path

from gw.config import ConfigManager
from gw.eraser import Eraser
from gw.logging import configure_logging
from gw.models import ApprovedDraft, VoiceProfile


def test_eraser_does_not_follow_symlinks(tmp_path: Path):
    outside = tmp_path / "outside.txt"
    outside.write_text("do not touch", encoding="utf-8")
    session = tmp_path / "session"
    session.mkdir()
    link = session / "link.tmp"
    link.symlink_to(outside)

    Eraser().erase_tree(session)

    assert not session.exists()
    assert outside.read_text(encoding="utf-8") == "do not touch"


def test_erase_file_on_symlink_only_removes_link(tmp_path: Path):
    outside = tmp_path / "outside.txt"
    outside.write_text("keep", encoding="utf-8")
    link = tmp_path / "link.tmp"
    link.symlink_to(outside)

    Eraser().erase_file(link)

    assert not link.exists()
    assert outside.read_text(encoding="utf-8") == "keep"


def test_config_and_drafts_use_private_permissions(tmp_path: Path):
    config_dir = tmp_path / "config"
    manager = ConfigManager(config_dir)
    manager.ensure()

    assert stat.S_IMODE(manager.config_path.stat().st_mode) == 0o600
    assert stat.S_IMODE(config_dir.stat().st_mode) == 0o700
    assert stat.S_IMODE(manager.drafts_dir.stat().st_mode) == 0o700

    draft_path = manager.drafts_dir / "staged.json"
    ApprovedDraft(content="private draft", platforms=["mastodon"]).save(draft_path)
    assert stat.S_IMODE(draft_path.stat().st_mode) == 0o600

    profile_path = manager.profiles_dir / "voice.json"
    VoiceProfile(schema_version="1.0", created_at="2026-01-01T00:00:00Z", corpus_hash="abc", metrics={}).save(profile_path)
    assert stat.S_IMODE(profile_path.stat().st_mode) == 0o600


def test_log_file_is_owner_only(tmp_path: Path):
    log_path = tmp_path / "ghostwriter.log"
    configure_logging("info", log_path)
    try:
        logging.getLogger("gw.test").info("message")
        assert stat.S_IMODE(log_path.stat().st_mode) == 0o600
    finally:
        configure_logging("info")
