# Installation

kilim needs iyi and, on Linux, four development packages. Windows and macOS
need nothing else: kilim uses only libraries the system already has. The same
holds for the program you give to others: the compiler's runtime, which Windows does
not have (`vcruntime140.dll`), is linked in.

## iyi 0.23.0-rc1

This is the beta of kilim, for iyi **0.23.0-rc1**, a release candidate. The released kilim is
for iyi 0.22.0.

The official installers pin the version with the `IYI_VERSION` environment variable (without
it they install the latest full release). Fetch the installer from the same tag:

```powershell
# Windows (needs the Visual C++ build tools: "Desktop development with C++")
$env:IYI_VERSION = '0.23.0-rc1'
irm https://raw.githubusercontent.com/iyilang/iyi/v0.23.0-rc1/install.ps1 | iex
```

```sh
# Linux / macOS (needs cc)
curl -fsSL https://raw.githubusercontent.com/iyilang/iyi/v0.23.0-rc1/install.sh | IYI_VERSION=0.23.0-rc1 sh
```

The beta compiles with iyi 0.22.0 too, the last release that builds for Intel Macs.

Two things in your own code make a program much bigger with 0.23.0-rc1 than with 0.22.0:

- `x.as(T)` that can fail, even one, adds the names of all types (about 350 KB). `if x.is_a?(T)`
  does not.
- `import std/unicode` adds all of its tables, used or not (about 260 KB).

## Adding kilim to a project

Add the beta to your `iyi.mod` with `iyi get github.com/tuntii/kilim@beta`. Run it again
for a newer one. `iyi get github.com/tuntii/kilim` goes back to the latest release.

The module path is lower-case because iyi does not allow upper-case paths. To
work against a local clone, add `replace github.com/tuntii/kilim => ../kilim`
to your project's `iyi.mod`.

## Linux: X11, Cairo, FreeType and HarfBuzz

On Linux kilim draws through X11 (Xlib + Cairo + FreeType + HarfBuzz). It needs the development packages, for example on Debian and
Ubuntu:

```sh
sudo apt-get install libx11-dev libcairo2-dev libfreetype-dev libharfbuzz-dev
```

Wayland desktops run kilim through XWayland, which nearly all of them ship and start by
themselves. Without it, or on a machine with no screen, a program needs an X server
such as `xvfb-run`.

## Linux arm64 and Intel Macs

iyi 0.23.0-rc1 has a compiler for Linux arm64, so you can build there. You can also build
for it on another system. For Intel Macs (x86-64) that is the only way, and it takes
iyi 0.22.0:

```sh
iyi build --cross-compile --target aarch64-linux-gnu main.iyi     # Linux arm64
iyi build --cross-compile --target x86_64-apple-darwin main.iyi   # Intel Macs, iyi 0.22.0
```

It writes `main.o` and prints the `cc` line that links it, which you run on the
target. kilim's CI builds and runs this way on both (`scripts/cross-build.sh`).
On Intel Macs iyi 0.22.0 has no `group` or `spawn`, so an app there cannot send
to an inbox from another thread.

## Windows: software rendering

On Windows kilim draws through a Direct3D 11 device on the GPU, and uses WARP,
the software rasterizer, only when no GPU is usable. Build with `-Dkilim_warp`
to try WARP first. A GPU device loads the graphics driver into the process,
which for a small window costs more memory than everything else: a window with
one label holds about 19 MB of private memory on the GPU and about 3 MB with
WARP. WARP draws on the CPU, so keep the default for large windows that redraw
often.
