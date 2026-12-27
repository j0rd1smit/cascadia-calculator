# Code style

The developer's preferences. Python first, the same spirit in TypeScript.

- Code is a liability: optimise for deletion. Do not build for a future that is not planned in `design/`.
- Functions by default, small, one level of abstraction. A class only for shared state, a lifecycle or a classic pattern.
- Split freely inside a file, expose little across files. Duplicate before sharing, share only a stable shape.
- Pure logic in the middle, I/O at the edges. Dependencies point one way.
- Annotate everything, strict type checks. No `Any`, casts or ignores without a stated reason.
- Fail fast with custom exceptions, catch only at the outer boundary. Assert cheap assumptions.
- Docstrings on what other files import, none on private helpers.

Tests:
- Failing test first. Test behaviour through the public API, never private helpers.
- Mark sections `# arrange`, `# act`, `# assert`. One behaviour per test, one call in act.
- Same logic with other data: parametrize with readable ids.
- Names: `test_<what>_<condition>`. Builders `make_*`, assertions `assert_*`.
- Python tests mirror the source folders. Mock only at I/O boundaries.

Writing (docs, commits, PRs):
- Short, easy to skim, one sentence per line, no em-dashes.
