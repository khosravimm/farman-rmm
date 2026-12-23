"""Farman OAuth resource verifier, 0.2.0-rc.14."""
import asyncio
import logging
import jwt
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings

ISSUER = "https://mcp.mmkhosravi.ir/oidc"
RESOURCE = "https://mcp.mmkhosravi.ir/mcp"
SCOPE = "farman:admin"
auth_settings = AuthSettings(issuer_url=ISSUER, resource_server_url=RESOURCE,
                             required_scopes=[SCOPE], validate_token_resource=True)

class FarmanTokenVerifier:
    def __init__(self):
        self.keys = jwt.PyJWKClient(ISSUER + "/jwks", timeout=10)
    async def verify_token(self, token: str):
        try:
            key = await asyncio.to_thread(self.keys.get_signing_key_from_jwt, token)
            claims = jwt.decode(token, key.key, algorithms=["ES384"],
                                issuer=ISSUER, audience=RESOURCE,
                                options={"require": ["exp", "iss", "aud", "sub"]})
            scopes = claims.get("scope", "").split()
            client = claims.get("client_id") or claims.get("azp")
            if not client or SCOPE not in scopes:
                return None
            return AccessToken(token=token, client_id=client, scopes=scopes,
                               expires_at=claims["exp"], resource=RESOURCE,
                               subject=claims["sub"])
        except (jwt.PyJWTError, ValueError, TypeError, AttributeError, OSError):
            logging.getLogger(__name__).warning("Farman access token rejected")
            return None
