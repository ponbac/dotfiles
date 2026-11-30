# Effect Lint

Use this when adding or changing Effect lint rules, wiring `@effect/tsgo` into oxlint, or deciding a rule's severity.

A convention that only lives in a doc drifts. Put it in a rule that fails the gate.

## Setup

`@effect/tsgo` exposes the Effect diagnostics as type-aware oxlint rules named `effecttsgo/*`. They exist only after the patch step, so run it on install:

```json
"prepare": "effect-tsgo patch --oxlint"
```

```jsonc
// .oxlintrc.json
{
  "$schema": "./node_modules/@effect/tsgo/oxlint-schema.json",
  "extends": [
    "./node_modules/@effect/tsgo/oxlint-presets/strict.json",
    "./node_modules/@effect/tsgo/oxlint-presets/effect-native.json",
  ],
  "plugins": ["typescript", "effecttsgo"],
  "options": { "typeAware": true, "reportUnusedDisableDirectives": "error" },
  "rules": {
    // effect-native ships at warn: raise each rule you keep.
    "effecttsgo/global-fetch-in-effect": "error",
    // `effect/http` and `effect/http-api` are marked unstable and are the normal surface.
    "effecttsgo/unstable-api-usage": "off",
  },
}
```

Run the gate with `oxlint --deny-warnings`.

## Policy

- Every rule is `error` or `off`. Write the reason beside each `off`.
- A `warn` rule enforces nothing once the gate tolerates warnings, and `--quiet` hides them entirely. The `recommended` preset is mostly `warn`; extend `strict` (all `error`) and add `effect-native` for the host-global rules (`fetch`, `Date`, `process.env`, `console`, timers, `JSON`).
- Before adopting a rule, run the gate with `--format json` and count hits per rule. Fix where the count is small or the bug class is real; turn a style-only rule with hundreds of hits `off` with its reason.
- Suppress one site with `// oxlint-disable-next-line <rule> -- <specific reason>`.
- After bumping `@effect/tsgo`, diff the presets against the config so every new rule gets a decision.

## Usual Decisions

Rules commonly turned `off`, with the reason to record:

- `unstable-api-usage`: `effect/http`, `effect/http-api` and `@effect/vitest` are the normal surface.
- `schema-number`: a blanket finite check turns a computed `NaN` into a decode failure.
- `global-date`: parsing or formatting with `new Date(ts)` is pure. Keep `global-date-in-effect`.
- `schema-sync`: sync decodes at non-Effect boundaries are fine. Keep `schema-sync-in-effect`.
- `async-function`, `node-builtin-import`: where Promise-based SDK callbacks or Node/Bun APIs are the intended boundary.
- `schema-class-missing-brand`.
- `prefer-effect-array`, `prefer-effect-record`, `prefer-effect-string`: adopt only as a deliberate house style; they touch every collection call.

Rules worth keeping at `error` because each catches a real mistake: `floating-effect`, `leaking-requirements`, `run-effect-inside-effect`, `instance-of-schema`, `overridden-schema-constructor`, `unnecessary-fail-yieldable-error`, `any-unknown-in-error-context`, `unknown-in-effect-catch`, `prefer-typed-schema-decoder`, `multiple-effect-provide`, `schema-sync-in-effect`, `strict-effect-provide`.

## Overrides

Give tests and scripts their own override block instead of loosening the whole config:

- Tests may use host globals, inline sync decodes, partial layers and `yield*` inside call arguments.
- Scripts, benches and build configs run as plain async programs.

## Local Rules

- A rule that bans `try`/`catch` and one that bans `Effect.die` without a reasoned disable keep failures in the typed channel.
- Leave `if`, early return and ternary alone. A rule that forces `Match` or `Option.match` for a boolean produces `Match.value(flag).pipe(Match.when(true, ...))`.
- Lint tests too: a test that pins a constant, only asserts that something exists, or greps source text cannot catch a bug.
