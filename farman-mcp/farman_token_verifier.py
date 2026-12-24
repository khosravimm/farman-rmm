"""Farman OAuth resource verifier (Logto / OIDC compatible).

Reads all deployment-specific OAuth parameters from environment variables so
the public product source contains no hardcoded operational domain.
"""
import asyncio
import logging
import os

import jwt
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings

ISSUER = os.getenv("FARMAN_OIDC_ISSUER", "").strip().rstrip("/")
RESOURCE = os.getenv("FARMAN_MCP_RESOURCE", "").strip()
SCOPE = os.getenv("FARMAN_OAUTH_SCOPE", "farman:admin").strip()
JWKS_URL = os.getenv("FARMAN_OIDC_JWKS_URL", "").strip() or (ISSUER + "/jwks" if ISSUER else "")
ALGORITHMS = [a.strip() for a in os.getenv("FARMAN_JWT_ALGORITHMS", "ES384").split(",") if a.strip()]

if not ISSUER or not RESOURCE:
    raise RuntimeError(
        "FARMAN_OIDC_ISSUER and FARMAN_MCP_RESOURCE must be configured in the environment "
        "(see /etc/farman-mcp/farman-mcp.env)"
    )

auth_settings = AuthSettings(
    issuer_url=ISSUER,
    resource_server_url=RESOURCE,
    required_scopes=[SCOPE],
    validate_token_resource=True,
)


class FarmanTokenVerifier:
    def __init__(self, jwks_url: str | None = None, issuer: str | None = None, resource: str | None = None, scope: str | None = None, algorithms: list[str] | None = None):
        self.issuer = (issuer or ISSUER).rstrip("/")
        self.resource = resource or RESOURCE
        self.scope = scope or SCOPE
        self.algorithms = algorithms or ALGORITHMS
        self.keys = jwt.PyJWKClient(jwks_url or JWKS_URL, timeout=10)

    async def verify_token(self, token: str):
        try:
            key = await asyncio.to_thread(self.keys.get_signing_key_from_jwt, token)
            claims = jwt.decode(
                token,
                key.key,
                algorithms=self.algorithms,
                issuer=self.issuer,
                audience=self.resource,
                options={"require": ["exp", "iss", "aud", "sub"]},
            )
            scopes = claims.get("scope", "").split()
            client = claims.get("client_id") or claims.get("azp")
            if not client or self.scope not in scopes:
                return None
            return AccessToken(
                token=token,
                client_id=client,
                scopes=scopes,
                expires_at=claims["exp"],
                resource=self.resource,
                subject=claims["sub"],
            )
        except (jwt.PyJWTError, ValueError, TypeError, AttributeError, OSError):
            logging.getLogger(__name__).warning("Farman access token rejected")
            return None
