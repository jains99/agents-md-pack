<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: the Angular workspace and its application under `src/`.
More specific AGENTS.md files take precedence within their directories.

## Project

Angular 21 standalone single-page application, TypeScript strict mode, RxJS and
signals. The Angular CLI builds the app; Vitest runs unit and component tests.
HTTP requests go through injectable services rather than components.

## Setup

Use a Node.js version supported by the installed Angular CLI (Node 22.12+).
Install the locked npm dependencies and start the development server:

```bash
npm ci
npm start -- --host 127.0.0.1
```

Open http://127.0.0.1:4200. Stop the development server before running the build.

## Commands

```bash
npm test -- --watch=false
npm run build -- --configuration development
```

Run both before submitting changes. For a focused unit test, pass
`--include=src/app/path/to/feature.spec.ts` to the test command.

## Layout

- `src/app/`: application components, routes and injectable services.
- `src/app/app.config.ts`: application-level providers.
- `src/app/app.routes.ts`: route configuration and lazy-loading boundaries.
- `src/app/features/`: feature-specific components and services.
- `src/app/shared/`: reusable UI and utilities, not feature business logic.
- `src/styles.scss` or `src/styles.css`: global styles.
- `public/`: static assets.
- `angular.json`: CLI targets and build options.

## Patterns

- Prefer standalone components and lazy feature routes; preserve existing APIs.
- Use `input()` and `output()` for new component contracts and `computed()`
  for derived signal state. Do not copy derived state into an effect.
- Prefer `@if`, `@for` and explicit stable tracking keys in new templates.
- Keep templates declarative; move business logic to pure functions or services.
- Use RxJS for asynchronous streams. Prefer `switchMap` for cancellable search
  and `takeUntilDestroyed()` when an imperative subscription is needed.
- Prefer typed reactive forms for complex forms. Surface validation errors
  accessibly; use semantic HTML and preserve keyboard focus.

## Testing

- Colocate unit/component tests as `*.spec.ts`.
- Use Angular TestBed to exercise component inputs, outputs and user interactions.
- For HTTP tests, set up `provideHttpClient()` before
  `provideHttpClientTesting()`; use `HttpTestingController` and verify no
  requests remain outstanding in teardown.
- Cover success, empty and error states when changing data-fetching behavior.
- Verify route behavior when changing guards or route parameters.
- For UI changes, check keyboard navigation and narrow viewport behavior.

## Boundaries

- Never edit generated files under `dist/`, `.angular/cache/` or `node_modules/`.
- Do not commit private keys, real tokens or credentials in environment files.
  Frontend environment files are bundled and cannot store secrets.
- Do not bypass TypeScript strictness with `any` or disable template checks.
- Do not introduce a new state-management library without approval.
- Avoid direct DOM manipulation when Angular bindings express the same behavior.
- Do not reformat unrelated files or change dependencies for a local fix.

## Done means

- `npm test -- --watch=false` and `npm run build -- --configuration development`
  both pass.
- Relevant behavior is covered by a regression test.
- UI and accessibility checks for changed screens are recorded in the PR.
- The PR describes what changed, why it changed and how it was verified.
