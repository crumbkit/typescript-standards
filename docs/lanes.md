# Lanes

This document lists the checks that run on every pull request of a project
that adopts typescript-standards, the checks that run on a schedule or at
release, and the checks this repository runs before a push.

## Pull-request lane

Every project runs these steps on each pull request (BASE-16). Each step
except `workflows` and `install` is a script in `package.json`, so CI and a
person or agent at a terminal run it by the same name, such as
`pnpm run lint`.

The baseline has no `schemas` script, because the generator depends on the
program that owns the wire types. A project that commits generated schemas
(BASE-21) adds a `schemas` script that runs its generator and then fails
when `git status` reports a change under `src/api/generated/`.

Within one job the steps run cheapest first, so a pull request fails as early
as it can. `workflows` reads only the workflow files and runs before the
install. A project may split the steps across parallel jobs instead.

| Step | Command | Runs when |
| --- | --- | --- |
| `workflows` | `zizmor .` | the project has `.github/workflows/` |
| `install` | `pnpm install --frozen-lockfile` | always |
| `schemas` | the project's generator, then a `git status` that must report nothing under `src/api/generated/` | the project commits generated schemas (BASE-21) |
| `lint` | `biome ci --error-on-warnings .`, which checks formatting, import order and lint | always |
| `typecheck` | `tsc` | always |
| `knip` | `knip` | always |
| `test` | `vitest run` | always |
| `build` | `vite build` | always |
| `bundle` | a `git status` that must report nothing under `dist/` | the project adopts `embedded` (EMB-1) |
| `size` | `size-limit` | the project adopts `app` (APP-3) |
| `acceptance` | `playwright test` | the project adopts `app` (APP-7) |

[templates/ci.yml](../templates/ci.yml) runs these steps in this order. Before
a push, a person or agent runs `pnpm run fix`, which formats the code and
applies Biome's safe fixes, and then the steps from `lint` on.

## Scheduled and release checks

These checks run outside the pull-request lane, because their result can
change while the project does not.

| Check | Command | Runs |
| --- | --- | --- |
| `advisories` | `pnpm audit` | daily on main, and in the release lane, which it blocks (BASE-17) |

## This repository's checks

Before every push to this repository, run these from `examples/snippetshelf`,
with the Node that `.node-version` names and the pnpm that `packageManager`
names:

```bash
pipx run zizmor==1.31.1 ../..
../../bin/drift
pnpm install --frozen-lockfile
pnpm run lint && pnpm run typecheck && pnpm run knip
pnpm run test && pnpm run build && pnpm run bundle && pnpm run size
pnpm exec playwright install --with-deps chromium
pnpm run acceptance
sh ../../tests/pins.sh
sh ../../tests/compliance-results.sh
```

Then run the steps of CI's `python` job from the repository's root, with
[uv](https://docs.astral.sh/uv/):

```bash
uv lock --check
uv run --frozen ruff check && uv run --frozen ruff format --check
uv run --frozen mypy && uv run --frozen pytest
```

CI also runs crumbkit/standards' `bin/rule-groups` on the repository from
the commit its `groups` job pins, which a local checkout does not hold.

On every run on main that is not a pull request, the daily schedule
included, CI's `results` job turns the results of `lane`, `groups`, `pins`
and `python` into the suite `gates` with `scripts/compliance-results.sh`,
and its `compliance` job uploads trew's report of `standards.toml` for the
compliance page.
