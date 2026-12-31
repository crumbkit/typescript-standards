# typescript-standards

These are the rules that Luke Randall's TypeScript and React projects follow.
They cover React apps built with Vite, Tailwind CSS, shadcn/ui and TanStack,
including apps whose built bundle a Rust program embeds and serves. They are
opinionated on purpose. Each rule says what to do, gives a reason when the
reason is not obvious, and names the cheapest check that enforces it.

The rules are a draft. Nothing here is versioned or tagged yet.

[rust-standards](https://github.com/crumbkit/rust-standards) and
[swift-standards](https://github.com/crumbkit/swift-standards) are the
companion sets for Rust and Swift. The rules that apply to any language, such
as test-first, the simplest design that works and a module diagram in every
plan, say the same thing in all three.

## Index

```text
README.md                      what the standards are, this index and the profiles
DOCS.md                        the index of the docs, which AGENTS.md links
AGENTS.md                      rules for editing this repository
adoption.md                    the typescript-standards.toml format
profiles/
├── base.md                    BASE-*  every project
├── app.md                     APP-*   React apps that run in a browser
├── embedded.md                EMB-*   apps whose bundle a program embeds
└── pins.toml                  where a project pins its language version (BASE-35), which trew reads
baseline/                      files a project copies unchanged
├── .node-version              the exact Node release (BASE-35)
├── package.json               the scripts, the pins and the size budgets
├── pnpm-workspace.yaml        pnpm's install settings (BASE-13, BASE-14)
├── tsconfig.json              the compiler settings (BASE-1)
├── biome.jsonc                the lint and format settings (BASE-2, BASE-10)
├── knip.json                  the unused-code check (BASE-11)
├── vite.config.ts             the build (EMB-2)
├── vitest.config.ts           unit and component tests (APP-6)
├── vitest.setup.ts            the component-test setup (APP-6)
├── playwright.config.ts       acceptance tests in light and dark (APP-7)
├── components.json            the shadcn/ui settings (APP-5)
└── .gitignore                 ignores that keep the committed bundle (EMB-3)
templates/                     files a project copies and edits
├── ci.yml                     a GitHub Actions workflow that runs the lanes in docs/lanes.md
└── dependabot.yml             weekly and security updates of every pin Dependabot can move (BASE-13, REPO-2 to REPO-4)
examples/
└── snippetshelf/              a small app that adopts every profile and passes every check
docs/
├── lanes.md                   the pull-request lane, the scheduled checks, this repository's checks
├── rules.md                   check tiers, concern groups, version pins, where a rule applies, versions
├── toolchain.md               toolchain facts and the versions the baseline pins
└── decisions/                 the choices behind the rules, and review findings not taken
.github/workflows/ci.yml       this repository's CI: the lane on the example, drift, rule groups, pins, the Python checks, the docs tree
.github/dependabot.yml         the weekly pull requests that move this repository's pins, the baseline's included
bin/drift                      checks that the example uses the baseline unchanged
bin/pins                       checks profiles/pins.toml, and judges its pins against a project with --project
pyproject.toml                 the Python checks of bin/pins, which follow crumbkit/python-standards (python-standards.toml)
tests/
├── own-pins/                  projects that this repository's pins are judged against
├── pins/                      pins.toml fixtures for tests/pins.sh
├── pins.sh                    tests bin/pins and checks profiles/pins.toml
├── test_python_files.py       checks that pyproject.toml names every Python script
├── test_compliance_jobs.py    checks the [[job]] entries of standards.toml and the compliance job that passes their results to trew
├── test_ci_python.py          checks that each CI job that runs Python installs the release .python-version names
└── pins.expected              the pins this repository's pins.toml names
```

## Profiles

- A project adopts `base` and every other profile that describes it.
- A project ignores the rules of a profile it does not adopt.
- A project may use a baseline file or setting from a profile it does not
  adopt. Using the file adopts none of that profile's rules.
- A project that does not adopt `embedded` makes four changes to the
  baseline. It deletes the `rolldownOptions` block from `vite.config.ts`, so
  Vite puts a content hash in each file name. It changes the first-load
  paths in the `size-limit` field to `dist/assets/index-*.js` and
  `dist/assets/index-*.css`, which match the hashed names. It replaces
  `!dist/` with `dist/` in `.gitignore`, and deletes the `bundle` script.

## Licence

These standards are available under either the [MIT licence](LICENSE-MIT)
or the [Apache License, Version 2.0](LICENSE-APACHE), at your option.
