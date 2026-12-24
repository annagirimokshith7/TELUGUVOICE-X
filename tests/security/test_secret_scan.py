from scripts.secret_scan import scan_text


def test_secret_scan_detects_sensitive_patterns() -> None:
    private_key = "-----BEGIN " + "PRIVATE KEY-----"
    token = "gh" + "p_" + "a" * 36
    assert "private_key" in scan_text(private_key)
    assert "github_token" in scan_text(token)


def test_secret_scan_allows_documentation() -> None:
    assert scan_text("API keys must be stored in GitHub secrets") == []
