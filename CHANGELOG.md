# Changelog

## [0.8.1](https://github.com/Tuntii/kilim/compare/v0.8.0...v0.8.1) (2026-12-19)

### Bug Fixes

* **x11:** keep the canvas's font in step with Cairo's after pop_clip ([30dc0fe](https://github.com/Tuntii/kilim/commit/30dc0fea738e212d8895f6c702e3d71f19dd076d))

## [0.8.0](https://github.com/Tuntii/kilim/compare/v0.7.0...v0.8.0) (2026-12-19)

### Features

* font sizes and weights in Canvas on every backend ([151e09a](https://github.com/Tuntii/kilim/commit/151e09a0988e2261a7a3457b2ad2982cc1f08331))
* Image.from_jpeg, a baseline JPEG decoder in iyi ([c3612bc](https://github.com/Tuntii/kilim/commit/c3612bcd1268ba77f8d860eae818e23a19938896))
* mark the list row under the pointer ([54be248](https://github.com/Tuntii/kilim/commit/54be248d5e2da4eecd590c3e4e7abe95bf17e13f))

### Bug Fixes

* JPEG reading never panics on a cut or damaged file ([b488ca9](https://github.com/Tuntii/kilim/commit/b488ca9f4bcad507c1caf9143b469d003c7e2d06))
* **jpeg:** refuse a DC prediction past 11 bits, clamp IDCT sums as floats ([80dda79](https://github.com/Tuntii/kilim/commit/80dda79ee62734481f8a6fcc3b582aa2f8d96023))

## [0.7.0](https://github.com/Tuntii/kilim/compare/v0.6.1...v0.7.0) (2026-12-18)

### Features

* images: `Canvas#draw_image` on every backend and an ImageView ([74284b6](https://github.com/Tuntii/kilim/commit/74284b6fb4b76a6b1b5a10c4881b6c61651716cd))
* light and dark palettes, and the system's dark mode setting ([30c2d12](https://github.com/Tuntii/kilim/commit/30c2d129508e6e1f9cd3959b533d688a59b27115))

### Bug Fixes

* keep the registry binding out of win32.iyi ([efacdd7](https://github.com/Tuntii/kilim/commit/efacdd72a014f538eaf2c9abc7c8503e997507b6))

## [0.6.1](https://github.com/Tuntii/kilim/compare/v0.6.0...v0.6.1) (2026-12-18)

### Bug Fixes

* **macos:** pass and return CGRect the x86-64 way ([6552004](https://github.com/Tuntii/kilim/commit/655200457ebeecd2a6a73e8b4a3ab8bfba62dfdb))
