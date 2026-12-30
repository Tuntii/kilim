# Security policy

## Supported versions

kilim is before 1.0 and changes; only the newest release gets fixes.

| Version | Supported |
| ------- | --------- |
| 0.34.x (latest release) | :white_check_mark: |
| older 0.x | :x: |

`master` is what a fix lands on, and a fix goes out in the next release; there are no
backports to earlier tags.

## Reporting a vulnerability

Use **Report a vulnerability** on this repository's
[Security tab](https://github.com/Tuntii/kilim/security) — a private
advisory only you and the maintainer can see. GitHub private reporting is the only
channel; there is no security e-mail address.

> If the Security tab has no **Report a vulnerability** button yet, private reporting has
> not been switched on for this repository. Open an issue titled `security: <what breaks>`
> instead and it will be answered the same way.

Please include:

- kilim version and the platform (Windows, macOS or Linux, plus the backend),
- what the attacker controls: a file the app opens, the clipboard, the X11 server, a
  D-Bus peer, a font, a stylesheet, or only kilim's own API arguments,
- the smallest program that shows it, and what happened (panic, wrong pixels, write past
  a buffer, command run),
- the build: `--release` or a development build (see the note on telemetry below).

You can expect:

- an acknowledgement within three working days,
- an assessment (accepted, or why not) within ten working days,
- a credit line in the advisory and the CHANGELOG unless you ask to stay unnamed.

## What is in scope

kilim runs inside the app's process, next to the user's data, and parses bytes it did not
write. In scope:

- the decoders (`kilim/jpeg`, `kilim/bmp`, `Image.from_png`), the markdown reader and the
  stylesheet reader — a crash, a read past a buffer, or a size that costs unbounded memory,
- the platform glue: Xlib, XInput, fontconfig/FreeType, Cairo, Win32/Direct2D/DirectWrite,
  AppKit/CoreGraphics/CoreText bindings, and the D-Bus portals kilim speaks to,
- anything that turns data into a command line (`xdg-open`, `zenity`, `kdialog`,
  `ShellExecuteW`) or a file path,
- the telemetry queue in a development build (see below).

Out of scope, as design:

- a malicious font, image or stylesheet is expected to be handled only as far as the
  underlying library handles it — FreeType, DirectWrite and CoreText parse the typeface,
  and the docs say to load only typefaces you trust,
- X11 without a compositor is not a security boundary: another client of the same user can
  read the window's pixels,
- a program that passes its own bad arguments to kilim (a widget index out of range).

## Telemetry in development builds

A development build sends anonymous error reports; `--release` builds contain none. What
is sent, and the three ways to turn it off, are in
[docs/telemetry.md](https://kilim.tuntii.com/telemetry.html). A report that carries more
than that page says is a finding.
