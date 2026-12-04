# How a rule is written

This document describes the parts of a rule that every profile shares: its
check tier, its concern group, where it applies, and how versions treat
rules.

## Check tiers

Every rule names its check. The tiers run from cheapest to most expensive.

| Tier | Where it runs | Cost |
| --- | --- | --- |
| `lint` | `tsc` or Biome, in the `typecheck` and `lint` steps | seconds |
| `tool` | one other command in the pull-request lane | seconds |
| `drift` | a comparison of the project's files with the baseline | seconds |
| `test` | a test that the project writes | the test's runtime |
| `release` | the release lane | minutes |
| `review` | a reviewer reading the change | the reviewer's time |

- A rule uses the cheapest tier that can check it.
- A `review` rule moves to a cheaper tier as soon as a tool can check it.
- [bin/drift](../bin/drift) checks this repository's example against the
  baseline. No drift check for adopting projects ships yet. Until one does,
  a reviewer checks each `drift` rule against the project's files. The rules
  are written so that a script can check them.

## Concern groups

Each profile table with an ID column has a "Group" column after the ID. It
names the rule's concern group, such as `language-version` or `testing`,
from the list in [crumbkit/standards](https://github.com/crumbkit/standards)'
`groups.toml`, which rust-standards and swift-standards share. This repository's CI runs
that repository's `bin/rule-groups .` at a pinned commit, and fails when a
rule table has no Group column, a rule's cell is empty, or a cell names a
group the list lacks. A rule that needs a new group waits until the group is
added there and the pin in
[.github/workflows/ci.yml](../.github/workflows/ci.yml) moves.

## Version pins

[profiles/pins.toml](../profiles/pins.toml) says where a project pins its
language version, as BASE-35 states it: the file, the place in the file and
the release's shape. trew copies it into each index and judges each pin
against the project's files. `bin/pins` describes the keys, and the `pins`
job in ci.yml runs its tests.

## Where a rule applies

Every rule table ends with a "Where it applies" column. It lists glob
patterns, each in inline code, for the files whose changes the rule
concerns. Every tier carries the column, because an audit against these
standards reads every rule, and an audit tool reads a rule only from a table
that has the column.

A pattern is relative to the project's root. `**` alone matches every file.
`**/` matches any number of directories, including none. A trailing `/**`,
as in `.github/workflows/**`, matches every file under that directory at any
depth. `*` matches any characters within one path segment. A set such as
`[Jj]` matches one of the characters it lists, and a set may hold a range
such as `[a-z]`. A set is never negated, with `[!...]` or `[^...]`, because
tools disagree on which form negates: SQLite's `GLOB` reads `[^...]` as a
negation and `[!...]` as a literal set, while shells and gitignore negate
with `[!...]`. The column uses only `*`, `**`, sets and literal characters;
`?` and `{...}` do not appear in it, so each extension gets its own pattern.

- A tool may read a pattern more widely, and never more narrowly.
- A pattern may cover more files than the rule concerns, and never fewer. A
  rule whose reach is unclear applies to `**`.
- A rule that JavaScript code can break lists the JavaScript extensions
  too, so a JavaScript file in a project is held to the same rule. A rule
  about the project's setup names `**/package.json`, so a project without
  the file that the rule requires fails the rule instead of passing it.

## Versions

- A rule ID never changes meaning. A withdrawn rule keeps its ID and is
  marked withdrawn.
- A project names the version it follows in `typescript-standards.toml`
  ([adoption.md](../adoption.md)). Nothing upgrades a project automatically.
- Each version will be a tag `v<version>` on main once the first version is
  released.
