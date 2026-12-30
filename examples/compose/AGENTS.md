<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole Android project. The single app module is `:app` unless the task names another module.

## Project

Kotlin Android app with Jetpack Compose and Material 3. State lives in ViewModels and reaches the UI as immutable state. Features sit under `app/src/main/java/<package>/feature/<feature>/`. Network and database access stay behind repositories.

## Setup

```bash
./gradlew assembleDebug
./gradlew installDebug
adb devices
```

Use JDK 17 or the version named in `gradle/libs.versions.toml`. Open the project in Android Studio once so the SDK path lands in `local.properties`. Never commit `local.properties`.

## Commands

```bash
./gradlew assembleDebug        # debug APK
./gradlew testDebugUnitTest    # local unit tests
./gradlew lintDebug            # Android lint
./gradlew connectedDebugAndroidTest  # instrumented tests, needs a device or emulator
```

Run the smallest command that proves the change first. Run `lintDebug` before calling UI or resource work done.

## Layout

- `feature/<feature>/ui/`: screens, composables and UI state.
- `feature/<feature>/domain/`: use cases and plain Kotlin models. No Android imports here.
- `feature/<feature>/data/`: repositories, Room DAOs, Retrofit or Ktor services.
- `core/ui/`: theme, shared composables and design tokens.
- `core/di/`: Hilt modules. Bind interfaces here, not inside features.
- `app/src/test/`: unit tests. `app/src/androidTest/`: Compose UI tests.

## Patterns

- Hoist state. Screens take state and event lambdas. They do not read repositories or start network calls.
- Collect flows with `collectAsStateWithLifecycle()`. Do not collect a flow in a plain `LaunchedEffect` just to copy it into state.
- Keep one `UiState` per screen. Loading, empty and error are states, not separate booleans that can disagree.
- Navigation routes are typed objects or sealed entries. No raw route strings scattered through screens.
- Strings live in `res/values/strings.xml`. No hardcoded user facing text in composables.
- Use `Modifier` parameters on reusable composables and pass them through to the root layout.
- Preview every new screen composable with fake state. Previews must not need a ViewModel or network.
- Coroutines run in `viewModelScope`. Do not create a bare `CoroutineScope` in UI code.
- Room and network errors map to a small error type before they reach the UI. Never show a raw exception message to the user.

## Testing

- Unit test every ViewModel state change: loading, success and error.
- Compose UI test for every new screen: content shows, main action works, error state shows.
- Use `createComposeRule` from the v2 test package where the project BOM supports it.
- Fake repositories in tests. No live network, no real Firebase project.
- Name tests by behaviour, for example `loginShowsErrorWhenPasswordIsEmpty`.

## Boundaries

- Never edit generated files under `app/build/` or `build/` by hand.
- Do not change dependency versions in `gradle/libs.versions.toml` unless the task is an upgrade.
- Never commit `google-services.json` for a release build, keystores, or API keys. Read keys from `local.properties` or CI secrets.
- Do not add a new library for something Compose, Room or the standard library already does.
- Keep minSdk and targetSdk changes out of feature work. Ask first.

## Code Review Rules

- No Android framework import appears in a domain class.
- No composable calls a repository, DAO or network service directly.
- Every new screen has a preview and at least one UI test.
- User facing text comes from string resources, not literals.

## Done means

- `./gradlew assembleDebug` passes.
- `./gradlew testDebugUnitTest` passes, including new ViewModel tests.
- `./gradlew lintDebug` reports no new errors.
- The changed screen was checked on an emulator or device in light and dark theme.
- No secret, keystore or `local.properties` file is in the diff.
