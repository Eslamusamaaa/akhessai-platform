"""Provider selection for the report LLM (no network calls)."""
import llm.client as c


def _set(monkeypatch, **kw):
    for k, v in kw.items():
        monkeypatch.setattr(c.settings, k, v)


def test_cloudflare_first_then_fallback_model_then_openrouter(monkeypatch):
    _set(monkeypatch, LLM_PROVIDER="cloudflare", CLOUDFLARE_API_TOKEN="t", CLOUDFLARE_ACCOUNT_ID="acc",
         OPENROUTER_API_KEY="k", LLM_MODEL="@cf/a", LLM_FALLBACK_MODEL="@cf/b")
    got = [(p, m) for p, _, _, m in c._llm_attempts()]
    assert got == [("cloudflare", "@cf/a"), ("cloudflare", "@cf/b"), ("openrouter", c.OPENROUTER_SAFETY_MODEL)]
    url = c._llm_attempts()[0][1]
    assert url == "https://api.cloudflare.com/client/v4/accounts/acc/ai/v1/chat/completions"


def test_missing_cloudflare_credentials_fall_back_to_openrouter(monkeypatch):
    _set(monkeypatch, LLM_PROVIDER="cloudflare", CLOUDFLARE_API_TOKEN="", CLOUDFLARE_ACCOUNT_ID="",
         OPENROUTER_API_KEY="k", LLM_MODEL="@cf/a", LLM_FALLBACK_MODEL="@cf/b")
    assert [(p, m) for p, _, _, m in c._llm_attempts()] == [("openrouter", c.OPENROUTER_SAFETY_MODEL)]


def test_openrouter_provider_and_no_keys(monkeypatch):
    _set(monkeypatch, LLM_PROVIDER="openrouter", OPENROUTER_API_KEY="k",
         LLM_MODEL="google/gemini-2.5-flash", LLM_FALLBACK_MODEL="")
    assert [(p, m) for p, _, _, m in c._llm_attempts()] == [("openrouter", "google/gemini-2.5-flash")]
    _set(monkeypatch, LLM_PROVIDER="cloudflare", CLOUDFLARE_API_TOKEN="", OPENROUTER_API_KEY="")
    assert c._llm_attempts() == []


def test_strip_code_fence():
    assert c._strip_code_fence('```json\n{"a": 1}\n```') == '{"a": 1}'
    assert c._strip_code_fence(' {"a": 1} ') == '{"a": 1}'
