from functools import lru_cache
from typing import Any
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient
from app.config import settings

bearer_scheme = HTTPBearer(auto_error=False)

@lru_cache(maxsize=1)
def get_jwks_client() -> PyJWKClient:
    if not settings.cognito_issuer:
        raise RuntimeError("Cognito User Pool is not configured")
    return PyJWKClient(f"{settings.cognito_issuer}/.well-known/jwks.json", cache_keys=True)

def unauthorized(detail: str = "Invalid or missing access token"):
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authenticate": "Bearer"})

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> dict[str, Any]:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized()
    if not settings.cognito_issuer or not settings.cognito_app_client_id:
        raise HTTPException(status_code=503, detail="Cognito authentication is not configured")
    try:
        signing_key = get_jwks_client().get_signing_key_from_jwt(credentials.credentials)
        claims = jwt.decode(
            credentials.credentials,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.cognito_issuer,
            options={"verify_aud": False},
            leeway=30,
        )
    except Exception as exc:
        raise unauthorized() from exc
    # Cognito access tokens use client_id; ID tokens use aud.
    if claims.get("token_use") != "access":
        raise unauthorized("An access token is required")
    if claims.get("client_id") != settings.cognito_app_client_id:
        raise unauthorized("Unexpected Cognito app client")
    if not claims.get("sub"):
        raise unauthorized("Token is missing subject")
    return {"sub": claims["sub"], "groups": claims.get("cognito:groups", []), "scope": claims.get("scope", "")}

def require_group(*allowed_groups: str):
    def dependency(user: dict[str, Any] = Depends(get_current_user)):
        if not set(user.get("groups", [])).intersection(allowed_groups):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return dependency
