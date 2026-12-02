# SECURE-FOOD — Hour 2 FastAPI starter

## Included
- FastAPI order API
- Amazon Cognito access-token verification (RS256/JWKS, issuer, expiry, token_use, client_id)
- Customer ownership enforcement using verified `sub`
- Admin-only order status update using Cognito group claims
- SQLAlchemy persistence: SQLite locally; PostgreSQL/RDS URL supported

## Windows setup
```powershell
cd C:\Projects\secure-food
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Set `AWS_REGION`, `COGNITO_USER_POOL_ID`, and `COGNITO_APP_CLIENT_ID` in `.env`.

## Run
```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000/docs. Health routes are public; order routes require a real Cognito access token. Use Swagger Authorize with `Bearer <ACCESS_TOKEN>`.

## Production hardening still required
This is a teaching scaffold, not a production order/payment platform. Add Alembic migrations, database constraints, idempotency, rate limits, structured redacted logs, restaurant-to-order authorization, audit events, secure payment-provider integration, and robust readiness checks. Never accept owner identity, price, or role from client JSON. Never commit `.env`, tokens, keys, or database passwords. Do not let users self-assign `platform_admin`.

## AWS mapping
- Identity: Amazon Cognito User Pool
- Compute: Amazon EKS (later stage)
- Database: Amazon RDS for PostgreSQL in private subnets
- Secrets: AWS Secrets Manager
- Encryption: AWS KMS
- Logs: Amazon CloudWatch
- Images: Amazon ECR

The included code validates real Cognito access tokens. The automated authorization tests for this stage should override the identity dependency to test ownership logic; they are not a substitute for a real Cognito token-validation test.
