# Security Notes

## Local demo mode

Default local mode is designed for demos and development speed:

- `APP_ENV=development`
- `AUTH_ENABLED=false`
- `/health`, `/ui`, `/docs` stay open

This mode is convenient, but not production-grade.

## Production API key mode

For production-style deployment:

- set `APP_ENV=production`
- set `AUTH_ENABLED=true`
- set a non-empty `API_KEY`

Supported inbound headers:

- `Authorization: Bearer <API_KEY>`
- `X-API-Key: <API_KEY>`

## CORS

The app reads allowed origins from `CORS_ALLOW_ORIGINS`.

Production rules:

- `*` is not allowed
- use explicit frontend origins only

## Upload restrictions

`/kb/upload` checks:

- filename is not empty
- suffix must be `.pdf`
- content type must be allowed
- size must be within `MAX_UPLOAD_SIZE_MB`
- file header must start with `%PDF`

## Still not production-grade

This repository still does **not** include:

- full user identity system
- RBAC
- tenant isolation
- audit trail hardening
- secret rotation
- full security testing
