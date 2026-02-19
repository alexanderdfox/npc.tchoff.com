# Security

## Production checklist

- [ ] **JWT_SECRET**: Set to a random 32+ char value. Generate with `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- [ ] **CORS_ORIGINS**: Set to explicit origins (e.g. `https://tchoff.com`). Avoid `*` when using credentials.
- [ ] **XAI_API_KEY**: Required for chat. Never commit to source.
- [ ] **DATABASE_URL**: Use PostgreSQL in production. SQLite is for development only.
- [ ] **HTTPS**: Run behind a reverse proxy (nginx, Caddy) with TLS.
- [ ] **DEBUG**: Must be `false` in production.

## Auth

- **Chat**: Requires authentication (JWT or API key). No anonymous chat.
- **JWT**: 7-day expiry. Stored in `localStorage` (consider httpOnly cookies for XSS mitigation).
- **API keys**: Prefer `X-Api-Key` header over `?api_key=` (query params can leak in logs).
- **Passwords**: bcrypt hashed. Min 6 chars (consider increasing for production).

## Rate limiting

- **Chat**: 30 requests/minute per user (in-memory). Use Redis for multi-instance.
- **Auth**: 10 attempts per 5 minutes per IP for login/register.

## Input validation

- Pydantic schemas validate all API inputs.
- Slugs: `[a-z0-9_-]+` only.
- Message/history: Max 4096 chars per message, 20 history items.
- NPC system_prompt: Max 8192 chars.
- Login password: Max 200 chars.

## Security headers

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Strict-Transport-Security` (HSTS) when `DEBUG=false`

## Reporting

Report vulnerabilities to security@tchoff.com (or your contact).
