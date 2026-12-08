# Commit and PR rules

Paste this into your `AGENTS.md` and adjust the prefixes to your team's convention.

## Commits and PRs

- One logical change per commit. If the message needs "and", split it.
- Conventional prefixes: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`. The subject line states the user-visible effect, not the file you touched.
- Write the body only when the reason is not obvious: what broke, why this approach, what you rejected.
- Never commit generated files, lockfile churn or formatting-only changes mixed with a real change.
- A PR description answers three questions: what changed, why now, how you verified it. Paste the exact commands you ran.
- If you could not verify something, say so in the PR instead of implying it works.
