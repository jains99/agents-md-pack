# Security rules

Paste this into your `AGENTS.md` before letting any agent touch code that handles user data.

## Security

- Never commit secrets, tokens, private keys or production connection strings. Read them from environment variables or a secret manager.
- Never log request bodies, authorization headers, session ids or personal data. Log ids and outcomes instead.
- All database access is parameterized. String-built SQL is a defect, even in an admin tool.
- Validate input at the boundary with the schema layer, and treat validation errors as 4xx, never as 500s that leak stack traces.
- Authorization is checked on the server for every request. Hiding a button is not access control.
- File uploads: validate type by content, cap size, store outside the web root, and never trust the client filename.
- Dependencies: do not add one without checking it is actively maintained. Never paste install commands from a random README without reading the package name.
- If a task appears to require disabling auth, CSP or TLS verification "just for testing", stop and ask.
