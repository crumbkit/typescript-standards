# Toolchain

This document holds the toolchain facts that rules cite, and the versions
that the baseline pins.

## Toolchain facts

These facts were checked against the npm registry and primary sources on
2026-11-01. A rule that depends on one cites it.

- Node 26.13.0 is the current LTS release (nodejs.org, 28 October 2026).
- Dependabot does not read `.node-version`. No ecosystem it supports
  updates the Node release that the file names, so a person raises it
  (GitHub Docs, "Supported ecosystems and repositories", checked
  2026-12-04). BASE-35 depends on this fact.
- TypeScript 7.1.2 is the current release (npm registry, checked
  2026-12-31). TypeScript 7 is the compiler
  rewritten in Go. Its package exports only an unstable API, and
  typescript-eslint 8.72.1 declares support for TypeScript below 6.1, so
  ESLint's type-checked rules cannot run against TypeScript 7.
- Biome 2.6 lints and formats TypeScript, JSX, CSS and JSON. Its `types`
  domain infers types without the TypeScript compiler, which the promise and
  `switch` rules need, and its `tailwind` domain checks Tailwind 4 classes.
  These rules are in Biome's nursery group, so their behaviour can change
  in a minor release.
- pnpm 12 writes `pnpm-lock.yaml` as two YAML documents when the project
  pins its pnpm version. GitHub's dependency graph does not read that form
  yet, so Dependabot opens version updates but no security alerts for those
  dependencies (GitHub changelog, "Dependabot now supports npm 12, pnpm 11
  and 12, and Bun 1.4").
- pnpm's `minimumReleaseAge` setting, in minutes, refuses to resolve a
  version younger than that age, and `allowBuilds` lists the packages that
  may run install scripts.
- The shadcn CLI 4.22 writes components that import `cn` from the `cn`
  package, which replaces `clsx` and `tailwind-merge`.
- Vite 8 bundles with Rolldown, configured through `build.rolldownOptions`,
  and resolves tsconfig `paths` itself when `resolve.tsconfigPaths` is set.
- Tailwind CSS 4 detects source files automatically unless the import names
  them with `source(...)`.

The baseline pins these versions, and the example app shows that they work
together.

| Package | Version | Package | Version |
| --- | --- | --- | --- |
| node | 26.13.0 | pnpm | 12.15.0 |
| typescript | 7.1.2 | @biomejs/biome | 2.6.12 |
| react, react-dom | 19.3.1 | @types/react | 19.3.4 |
| @types/react-dom | 19.3.0 | | |
| vite | 8.4.6 | @vitejs/plugin-react | 6.4.0 |
| tailwindcss, @tailwindcss/vite | 4.3.5 | tw-animate-css | 1.5.0 |
| @tanstack/react-query | 5.108.9 | @tanstack/react-router | 1.172.1 |
| zod | 4.6.7 | radix-ui | 1.9.1 |
| cn | 0.5.2 | class-variance-authority | 0.7.1 |
| lucide-react | 1.96.0 | shadcn (CLI) | 4.22.1 |
| shiki | 4.8.2 | hast-util-to-jsx-runtime | 2.3.7 |
| @observablehq/plot | 0.6.17 | | |
| vitest | 5.1.2 | jsdom | 31.3.0 |
| @testing-library/react | 16.3.3 | @testing-library/dom | 10.4.2 |
| @testing-library/user-event | 14.6.15 | @testing-library/jest-dom | 8.0.0 |
| @playwright/test | 1.66.1 | @axe-core/playwright | 4.14.1 |
| knip | 6.58.0 | size-limit, @size-limit/file | 14.3.0 |
| @types/node | 26.6.12 | zizmor | 1.31.1 |

Each version was the newest release at least 7 days old on the date it was
checked, so that pnpm's release-age setting (BASE-14) installs it. The
versions were checked on 2026-11-01, and the ones the December update moved
were checked again on 2026-12-31. Shiki, hast-util-to-jsx-runtime and
Observable Plot are not in the baseline's `package.json`, and a project adds
the ones it uses at the versions above.
