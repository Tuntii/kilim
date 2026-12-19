# Installation

kilim needs iyi and, on Linux, four development packages. Windows and macOS
need nothing else: kilim uses only libraries the system already has.

## iyi 0.22.0

kilim is pinned to iyi **0.22.0**. The official installers pin the version
with the `IYI_VERSION` environment variable (without it they install the
latest release). Fetch the installer from the same tag:

```powershell
# Windows (needs the Visual C++ build tools: "Desktop development with C++")
$env:IYI_VERSION = '0.22.0'
irm https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.ps1 | iex
```

```sh
# Linux / macOS (needs cc)
curl -fsSL https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.sh | IYI_VERSION=0.22.0 sh
```

## Adding kilim to a project

Add it to your `iyi.mod` with `iyi get github.com/tuntii/kilim@<version>`, or
write the `require` line by hand. The [quick start](quick-start.md) always
shows the latest release.

The module path is lower-case because iyi does not allow upper-case paths. To
work against a local clone, add `replace github.com/tuntii/kilim => ../kilim`
to your project's `iyi.mod`.

## Linux: X11, Cairo, FreeType and HarfBuzz

On Linux the default build is a native X11 backend (Xlib + Cairo + FreeType +
HarfBuzz). It needs the development packages, for example on Debian and
Ubuntu:

```sh
sudo apt-get install libx11-dev libcairo2-dev libfreetype-dev libharfbuzz-dev
```

Wayland desktops run kilim through XWayland.

## Linux arm64 and Intel Macs

iyi 0.22.0 ships compilers for Windows x86-64, Linux x86-64 and macOS arm64
only. For Linux arm64 and Intel Macs (x86-64), build on one of those:

```sh
iyi build --cross-compile --target aarch64-linux-gnu main.iyi   # or x86_64-apple-darwin
```

It writes `main.o` and prints the `cc` line that links it, which you run on the
target. kilim's CI builds and runs this way on both (`scripts/cross-build.sh`).
On Intel Macs iyi 0.22.0 has no `group` or `spawn`, so an app there cannot send
to an inbox from another thread.

## SDL3 and SDL3_ttf (optional)

SDL is only needed for the SDL backend, which a program selects with `-Dsdl`
(`iyi run -Dsdl main.iyi`) on any platform. The versions are pinned in
`scripts/sdl-versions.txt` in the kilim repository.

| Platform | Setup |
|---|---|
| Windows | `. .\scripts\fetch-sdl.ps1` (the leading dot matters). It downloads the VC development packages into `vendor/windows/`, checks their SHA256, and sets `IYI_LIBRARY_PATH` and `PATH` for the current session. Ship `SDL3.dll` and `SDL3_ttf.dll` next to your exe. |
| Linux | `bash scripts/build-sdl-linux.sh` builds from source and installs to `/usr/local` (needs cmake, ninja and the X11 development packages). |
| macOS | `brew install sdl3 sdl3_ttf` and `export IYI_LIBRARY_PATH=$(brew --prefix)/lib`. |

iyi looks for `SDL3.lib` (`libSDL3` on Unix) in the directories listed in
`IYI_LIBRARY_PATH`. On Windows the DLLs must also be on `PATH` at run time.

## Windows: software rendering

On Windows kilim draws through a Direct3D 11 device on the GPU, and uses WARP,
the software rasterizer, only when no GPU is usable. Build with `-Dkilim_warp`
to try WARP first. A GPU device loads the graphics driver into the process,
which for a small window costs more memory than everything else: a window with
one label holds about 19 MB of private memory on the GPU and about 3 MB with
WARP. WARP draws on the CPU, so keep the default for large windows that redraw
often.
