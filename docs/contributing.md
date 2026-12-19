# Contributing

kilim lives at [github.com/Tuntii/kilim](https://github.com/Tuntii/kilim).
Issues and pull requests are welcome; issues labelled
[good first issue](https://github.com/Tuntii/kilim/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
are a good place to start.

## Working on kilim

```sh
iyi test                                            # core tests, no SDL or X11 needed
iyi run examples/todo.iyi                           # the to-do example
KILIM_SELFTEST=todo.bmp iyi run examples/todo.iyi   # hands-off acceptance test, writes todo.bmp
iyi run examples/smoke_win32.iyi                    # Windows: native backend end to end
iyi run examples/smoke_macos.iyi                    # macOS: native backend end to end
xvfb-run -a iyi run examples/smoke_x11.iyi          # Linux: native X11 backend end to end
iyi run -Dsdl examples/smoke.iyi                    # SDL backend end to end
```

Benchmarks print Markdown tables (median and 95th percentile per case, for
100, 1,000 and 10,000 list rows); CI shows them in the job summary:

```sh
iyi run bench/core.iyi     # layout, draw traversal, hit-testing, typing; no SDL
iyi run bench/render.iyi   # one full frame in a real window, text included
```

Tests under `test/` must not import the `kilim` facade: it pulls in the
platform backend, which the test runner on Linux cannot link before the X11
packages are installed.

## Commits and releases

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/)
(`feat:`, `fix:`, `perf:`, `docs:`, `ci:`, `bench:` and so on), because releases
are cut from them. After every merge to `master` whose CI passes,
[semantic-release](https://github.com/semantic-release/semantic-release) tags
the next version, publishes the release notes, adds them to the
[changelog](../CHANGELOG.md) and bumps the version the
[quick start](quick-start.md) pins.

Before 1.0, `feat` and breaking changes (`feat!:` or a `BREAKING CHANGE:`
footer) make a minor release and `fix` and `perf` a patch. Other types
(`docs`, `ci`, `test`, `chore`, `refactor`, `bench`) release nothing. Pull
requests are merged with a merge commit rather than squashed, so each commit
keeps its message.

## This documentation

These pages are the Markdown files in `docs/`, built by
`scripts/build-docs.py` into a static site; the [API reference](api/index.html)
comes from the doc comments in the source, through `iyi doc --json`. A doc
comment is the `#` comment right above a `pub` definition.
