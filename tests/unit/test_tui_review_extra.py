from gw.models import APPROVED, REJECTED
from gw.tui import review as review_module
from gw.tui.review import DraftReviewTUI, ReviewResult


def test_review_uses_textual_app_when_interactive(monkeypatch):
    class FakeApp:
        def __init__(self, draft):
            self.draft = draft

        def run(self):
            return ReviewResult(APPROVED, f"{self.draft}!".strip())

    monkeypatch.setattr(review_module, "is_interactive", lambda: True)
    monkeypatch.setattr(review_module, "_DraftReviewApp", FakeApp)
    result = DraftReviewTUI().review("draft")
    assert result == ReviewResult(APPROVED, "draft!")


def test_review_falls_back_when_textual_returns_none(monkeypatch):
    class FakeApp:
        def __init__(self, draft):
            self.draft = draft

        def run(self):
            return None

    monkeypatch.setattr(review_module, "is_interactive", lambda: True)
    monkeypatch.setattr(review_module, "_DraftReviewApp", FakeApp)
    result = DraftReviewTUI().review("draft")
    assert result == ReviewResult(REJECTED, "draft")


def test_fallback_review_handles_cancelled_edit_then_reject(monkeypatch):
    choices = iter(["e", "r"])
    monkeypatch.setattr(review_module.click, "prompt", lambda *a, **k: next(choices))
    monkeypatch.setattr(review_module.click, "edit", lambda content: None)
    result = DraftReviewTUI()._fallback_review("draft")
    assert result == ReviewResult(REJECTED, "draft")
