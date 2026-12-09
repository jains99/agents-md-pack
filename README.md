# agents-md-pack

[![ci](https://github.com/jains99/agents-md-pack/actions/workflows/ci.yml/badge.svg)](https://github.com/jains99/agents-md-pack/actions/workflows/ci.yml)

Battle-tested `AGENTS.md` files for real stacks, plus a linter that scores your own.

[Growth playbook](docs/index.html): every tactic for growing this repo in one living page, updated as new ones arrive.

Coding agents start every task blind: they guess your package manager, invent test commands, and copy conventions from the wrong corner of the repo. An `AGENTS.md` at the repo root fixes most of that in one file. This pack gives you a working starting point instead of a blank page.

## Use one

```bash
cp examples/nextjs-app/AGENTS.md ./AGENTS.md
```

Then edit two things: your package manager and your test command. Everything else is a sane default you can trim.

## What's inside

| Example | Stack | What it enforces |
|---|---|---|
| `nextjs-app` | Next.js App Router, TypeScript, pnpm, Playwright | Server components by default, typed boundaries, screenshot proof for UI changes |
| `fastapi-service` | FastAPI, SQLAlchemy, Alembic, pytest, ruff, mypy | Routers stay thin, migrations are reversible, every endpoint has 4xx tests |
| `go-service` | Go, chi, sqlc, golangci-lint | Error wrapping, context propagation, generated code is never hand-edited |
| `monorepo` | pnpm, Turborepo | Change only the target package and its dependents, no cross-app imports |
| `flutter-app` | Flutter, Riverpod, go_router | Feature folders, no build context across async gaps, widget test per screen |

Each file is 50-90 lines. Long enough to be useful, short enough that an agent actually follows it.

## Score your own

See [SCORECARD.md](SCORECARD.md) for a snapshot of how the AGENTS.md files in five large open-source repos score.

```bash
python3 scripts/check_agents.py AGENTS.md
```

```
score 84/100  AGENTS.md
  ok    project section
  ok    commands section with a fenced block
  ok    testing section
  ok    boundaries section
  ok    definition of done
  warn  vague rule: "follow best practices" (line 31)
  ok    length 72 lines
```

Exit code is non-zero below the threshold, so you can run it in CI.

## What the linter checks

- Required sections: project, commands, testing, boundaries, definition of done.
- At least one fenced block with real commands.
- Vague rules that an agent cannot act on: "write clean code", "follow best practices", "be careful".
- Length budget, because nobody reads a 600-line policy file.
- That your examples pass too: `python3 scripts/check_agents.py --all --min 70`.

## What good looks like
1. **Commands over prose.** `pnpm test -- --run` beats "make sure tests pass".
2. **Boundaries beat preferences.** "Never edit `src/generated/**`" is followed; "prefer clean architecture" is not.
3. **A definition of done** the agent can check itself: lint, typecheck, tests, one end-to-end flow.
4. **Scope notes** for the odd corners: where the legacy code lives, what not to refactor.
5. **Short.** If it takes five minutes to read, it will not be followed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New examples should use real commands from a real project and pass the linter at 80 or above.

## License

MIT
