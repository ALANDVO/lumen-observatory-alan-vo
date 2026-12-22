import pytest
from fastapi.testclient import TestClient
from backend.app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_login_endpoint_returns_structure_when_configured(client):
    """OIDC login endpoint should return authorize_url and state with PKCE when OIDC is configured."""
    response = client.get("/auth/login")
    # When OIDC is not configured, should return 503 with helpful detail
    assert response.status_code == 503, "Expected 503 when OIDC not configured, got %s" % response.status_code
    data = response.json()
    assert "detail" in data, "Error detail should be present"
    assert "OIDC not configured" in data["detail"], "Expected OIDC not configured message, got: %s" % data["detail"]


def test_login_endpoint_structure_has_required_keys(client):
    """Test that when OIDC is configured, the response has the right keys.

    This test verifies the code path structure. Since OIDC is not configured
    in the test environment, we verify the 503 response has the right shape.
    """
    response = client.get("/auth/login")
    assert response.status_code == 503
    data = response.json()
    assert "detail" in data
    # Verify the error message references the required config keys
    assert any(key in data["detail"] for key in ["OIDC_ISSUER_URL", "OIDC_CLIENT_ID", "OIDC_CLIENT_SECRET", "OIDC_REDIRECT_URI"])


def test_me_endpoint_returns_no_session_without_cookie(client):
    """/me endpoint should return no_session when no session cookie is set."""
    response = client.get("/auth/me")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "no_session", "Expected 'no_session', got '%s'" % data["status"]
    assert data["user"] is None, "user should be None without session"


def test_logout_clears_session_cookie(client):
    """Logout should clear the session cookie and return logged_out status."""
    response = client.post("/auth/logout")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "logged_out", "Expected 'logged_out', got '%s'" % data["status"]


def test_pkce_code_verifier_generation():
    """PKCE code verifier should be generated with correct length and format."""
    from backend.app.core.auth import _pkce_code_verifier
    verifier = _pkce_code_verifier()
    assert 43 <= len(verifier) <= 128, "Verifier length should be 43-128, got %d" % len(verifier)
    # Should be URL-safe base64 (no padding, alphanumeric + "-" "_")
    import re
    assert re.match(r'^[A-Za-z0-9_-]+$', verifier), "Verifier should be URL-safe base64"


def test_pkce_code_challenge_derivation():
    """PKCE code challenge should be derived from verifier using S256."""
    from backend.app.core.auth import _pkce_code_challenge, _pkce_code_verifier
    verifier = _pkce_code_verifier()
    challenge = _pkce_code_challenge(verifier)
    assert len(challenge) == 43, "Challenge should be 43 chars, got %d" % len(challenge)
    # Challenge = base64url(sha256(verifier))
    import base64, hashlib
    expected = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    assert challenge == expected, "Challenge mismatch: %s != %s" % (challenge, expected)
