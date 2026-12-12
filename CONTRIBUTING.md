# Contributing

Thanks for considering a contribution. This pack lives on real commands and real constraints, so a little care goes a long way.

## Adding an example

Start with the "New stack example" issue form so the stack and its real commands are agreed before you write the file.

1. Create `examples/<stack-name>/AGENTS.md`, lowercase and hyphenated.
2. Use commands from a project you actually run: the package manager, the test runner, the build command. Placeholders like `npm run test` that do not exist are worse than nothing.
3. Keep it between 50 and 120 lines. Long files are skimmed by humans and truncated by agents.
4. State boundaries explicitly: what the agent must never edit, generated folders, secrets, files owned by another repo.
5. Add a "Done means" section the agent can verify itself.
6. Run `python3 scripts/stamp_examples.py` to add the version line at the top. Never write or edit that line by hand.
7. Run the linter and fix what it lists:

```bash
python3 scripts/check_agents.py examples/<stack-name>/AGENTS.md
```

A new example must score 80 or above. CI enforces this for every file.

## Editing an existing example

Keep the structure: Scope, Project, Setup, Commands, Layout or Architecture, Patterns, Testing, Boundaries, Done means. If you disagree with a rule, say what you would replace it with in the PR body; do not just delete it.

## Rules snippets

`rules/*.md` are paste-in blocks. They should stay under 25 lines, use imperative sentences, and avoid burying the point in a paragraph. Each file starts with one sentence telling the reader where to paste it.

## Pull requests

- One example or one rule change per PR.
- Description: what changed, which stack it was tested against, and the linter output.
- Do not reformat unrelated files.

## What we will decline

- Rewrites that turn an example into a generic essay.
- Rules an agent cannot act on ("follow best practices").
- Examples for stacks you have not run.
- Marketing links, affiliate links, or "powered by" badges.
