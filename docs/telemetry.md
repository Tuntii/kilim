# Error reports while you develop

While you build an app with kilim, kilim sends an anonymous note to its authors when
something goes wrong *inside kilim*: a mistake in a stylesheet, a failure of the OS or
a graphics driver, or a use of kilim's API it does not accept. The notes show which
errors people meet most, so kilim's API, its stylesheet language and its messages can
be made easier where they hurt.

It never runs in an app you ship: a build with `--release` contains none of it.

## What is sent

One line per error, after your window closes, to
`https://bug.kilim.rustapi.cloud`:

| Field | Example |
|---|---|
| kind | `style_error`, `platform` or `misuse` |
| code | `css.unknown_variable`, `d2d.id2d1factory1_createdevice` |
| message | `line N, col N: unknown variable '…'` |
| count | how many times it happened since the last report went out |
| kilim, os, arch, backend | `0.9.0`, `windows`, `x86_64`, `win32` |
| install | a random id made on your machine the first time |

Your own words are taken out of messages before they are kept on your machine:
quoted names become `'…'`, numbers `N`, file paths and URLs `<path>`, addresses
with `@` `<id>`. Text the OS or a library wrote (SDL's errors, for example) is
printed for you and never sent; only a hex error code is.

The random id counts the same developer once. It is tied to nothing; delete it
with the folder below.

## What is never sent

Your code, your stylesheets, file names or paths, screenshots, your name, user name
or machine name. The server sees your IP address to limit how often it accepts
reports and does not store it. Reports are kept 90 days.
[bug.kilim.rustapi.cloud/privacy](https://bug.kilim.rustapi.cloud/privacy) says the
same.

## Turning it off

Any one of these:

- `KILIM_TELEMETRY=0` in your environment;
- `DO_NOT_TRACK=1` in your environment;
- `Kilim.telemetry = false` at the start of your program, before any other kilim
  call (a stylesheet error is noted the moment `Kilim.css` meets it).

It is also off when the `CI` variable is set (a CI job is not a developer), and on
Intel Macs, where iyi 0.22 cannot build it yet.

The first time it runs on a machine, kilim prints one line saying so.

## Where it keeps things

Until they are sent, notes wait in `reports.jsonl` in kilim's cache folder:
`%LOCALAPPDATA%\kilim` on Windows, `~/Library/Caches/kilim` on macOS,
`$XDG_CACHE_HOME/kilim` or `~/.cache/kilim` on Linux. At most 200 notes and 64 KB;
if sending fails, kilim tries again an hour later.
