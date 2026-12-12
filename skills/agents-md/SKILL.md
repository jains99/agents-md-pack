---
name: agents-md
description: Write, score and fix the AGENTS.md for the current repository. Use when the user asks to create, improve, audit or lint an AGENTS.md (or agent instructions for Codex, Claude Code, Cursor, Copilot or Gemini CLI), or when a repo has no AGENTS.md and an agent keeps guessing its commands.
license: MIT
---

# AGENTS.md: write it, score it, fix it

Produce an `AGENTS.md` at the repository root that a coding agent can act on without guessing, then prove it with the agents-md-pack linter. Target: score 90 or more, and no "not found" findings you cannot explain.

## 1. Read the repo before writing anything

Collect facts, not guesses. Every command you write must come from a file in this repo.

- Stack and package manager: look for the files in [references/stacks.md](references/stacks.md) and the lockfile (`pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`, `bun.lockb`, `uv.lock`, `poetry.lock`).
- Real commands: `scripts` in `package.json`, targets in `Makefile` or `justfile`, `[tool.*]` and `[project.scripts]` in `pyproject.toml`, the steps in `.github/workflows/*.yml`. CI is the most reliable source of the test and lint commands.
- Layout: top-level folders, where tests live, generated code (`generated`, `gen`, `__generated__`, files with a "do not edit" header), vendored code.
- Existing guidance: `CLAUDE.md`, `.cursorrules`, `.github/copilot-instructions.md`, `CONTRIBUTING.md`. Merge what is true into AGENTS.md instead of contradicting it.

If an `AGENTS.md` already exists, score it first (step 3) and improve it in place. Keep the author's rules; fix structure and fill gaps.

## 2. Start from the closest template

Pick the template for the detected stack from [references/stacks.md](references/stacks.md) and fetch it:

```bash
curl -fsSL https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/nextjs-app/AGENTS.md -o /tmp/agents-template.md
```

Use it for structure only. Replace every command, path and rule with what you found in step 1. Delete any rule that does not apply; never keep a placeholder. Keep the template's first line, the `<!-- agents-md-pack template ... -->` comment: it tells the user when a newer template exists and contains no tracking. The file should have these sections:

1. `Scope:` line, then `## Project`: what the repo is, language, framework, in two sentences.
2. `## Commands`: a fenced `bash` block with install, dev, lint, typecheck, test and how to run one test.
3. `## Testing`: where tests live, what must pass, how to add one.
4. `## Boundaries`: at least two rules that start with "Never" or "Do not" (generated code, secrets, migrations, vendored folders).
5. `## Done means`: a numbered list of checks the agent runs before it says it is finished.

Keep it between 40 and 150 lines. Write rules an agent can check ("run `pnpm lint` and fix every error"), not wishes ("write clean code").

## 3. Score it and check it against the repo

```bash
curl -fsSL https://raw.githubusercontent.com/jains99/agents-md-pack/main/scripts/check_agents.py -o /tmp/check_agents.py
python3 /tmp/check_agents.py AGENTS.md --repo .
```

The linter needs only Python 3.9+. It prints a score out of 100, one line per check, a `fix:` line under every failed check, and a "repo match" section listing commands and paths in the file that were not found in the repo.

## 4. Fix until it passes

- Apply each `fix:` line, then rerun step 3.
- For each "not found" finding: correct the command or path if it is wrong; leave it if it names a file the agent is meant to create, and say so to the user.
- Stop when the score is 90 or more and every remaining finding is explained. Do not pad the file to raise the score: a longer file is not a better one.

## 5. Report back

Tell the user, in a few lines: the final score, the checks still failing and why, any "not found" findings you left on purpose, and the commands you could not confirm from the repo (ask the user about those rather than inventing them).

Optional, if the user wants it kept passing in CI:

```yaml
- uses: jains99/agents-md-pack@v1
  with:
    files: AGENTS.md
    min-score: 80
```
