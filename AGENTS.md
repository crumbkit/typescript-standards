# Working on typescript-standards

[README.md](README.md) indexes the repository.

- A rule is one table row: its ID, its concern group, its statement, its
  check and where it applies ([docs/rules.md](docs/rules.md)).
- A rule names the cheapest check tier that can enforce it.
- A rule gives a reason only when not obvious. Long reasons go in the
  profile's Reasons section.
- A rule has one home. Other files cite its ID.
- A new rule's pull request names the failure it prevents in an adopting
  project.
- Rule IDs are never renumbered. A withdrawn rule stays in its table, marked
  withdrawn.
- A rule resting on a toolchain fact cites it in
  [docs/toolchain.md](docs/toolchain.md).
- A baseline version is exact: the newest release at least 7 days old when
  checked (`npm view <package> time`).
- A baseline change makes the same change to the example app, which passes
  [this repository's checks](docs/lanes.md#this-repositorys-checks) before
  every push.
- Rules describe general patterns, never an adopting project's internals.
- Write plain declarative sentences with a named subject. A limit says what
  it counts and what happens when it is reached.
- Commit messages and pull request bodies describe changed rules and carry
  no attribution lines.
