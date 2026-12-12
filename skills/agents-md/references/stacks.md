# Stack detection and templates

Match the first row whose marker files exist at the repository root (or in the main app folder of a monorepo). Fetch the template from the URL and adapt it; never copy its commands unchanged.

| Marker files | Stack | Template |
|---|---|---|
| `pnpm-workspace.yaml`, `turbo.json`, `nx.json`, or `workspaces` in `package.json` | JS/TS monorepo | https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/monorepo/AGENTS.md |
| `next.config.js`, `next.config.mjs`, `next.config.ts` | Next.js | https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/nextjs-app/AGENTS.md |
| `package.json` with `main`, `exports` or `types` and no app framework | TypeScript library | https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/typescript-library/AGENTS.md |
| `package.json` (no Next.js) | Node / TypeScript app | start from the Next.js template and drop the React and Playwright rules |
| `pyproject.toml`, `requirements.txt`, `setup.py` with FastAPI, Django or Flask | Python web service | https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/fastapi-service/AGENTS.md |
| `pyproject.toml` (library or CLI) | Python library | https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/python-library/AGENTS.md |
| `build.gradle.kts`, `build.gradle` or `pom.xml` with Spring Boot | Spring Boot | https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/spring-boot-service/AGENTS.md |
| `go.mod` | Go | https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/go-service/AGENTS.md |
| `pubspec.yaml` | Flutter / Dart | https://raw.githubusercontent.com/jains99/agents-md-pack/main/examples/flutter-app/AGENTS.md |
| anything else | other | use the section list in SKILL.md step 2 and the closest template for structure only |

## Where the real commands live

| Stack | Read these first |
|---|---|
| Node / TypeScript | `package.json` `scripts`, lockfile for the package manager, `.github/workflows/*.yml` |
| Python | `pyproject.toml` (`[tool.pytest.ini_options]`, `[tool.ruff]`, `[project.scripts]`), `Makefile`, `noxfile.py`, `tox.ini`, CI |
| Go | `Makefile`, `.golangci.yml`, `go.mod` for the Go version, CI |
| Flutter | `pubspec.yaml`, `analysis_options.yaml`, `melos.yaml`, CI |
| Rust | `Cargo.toml` (`[workspace]`), `rust-toolchain.toml`, `Makefile` or `justfile`, CI |

## Package manager by lockfile

| Lockfile | Use |
|---|---|
| `pnpm-lock.yaml` | `pnpm` |
| `package-lock.json` | `npm` |
| `yarn.lock` | `yarn` |
| `bun.lockb` or `bun.lock` | `bun` |
| `uv.lock` | `uv run`, `uv sync` |
| `poetry.lock` | `poetry run`, `poetry install` |

Name only the package manager the lockfile shows. Commands for a different one make the agent create a second lockfile; the linter's repo match flags this.
