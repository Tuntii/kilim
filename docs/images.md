# Images

```iyi
img = Kilim::Image::Image.from_png(File.read("logo.png"))
view = Kilim.image(img, size: Kilim::Geom::Size.new(64_f32, 64_f32))
view.image = other   # nil shows nothing
```

`Kilim.image(img, size:)` shows an image scaled to fit, with its aspect ratio
kept and centred. It asks for `size` if given, else for the image's own size.

## Making an image

| Call | Reads |
|---|---|
| `Image.from_png(bytes)` | A PNG file's bytes, through iyi's `std/png`. |
| `Image.from_jpeg(bytes)` | A JPEG file's bytes, through kilim's own decoder. |
| `Image.from_rgba(width, height, bytes)` | Straight (not premultiplied) RGBA pixels, as most decoders answer them. |

All three answer `nil` for data they cannot use. The JPEG decoder reads
baseline and extended sequential files (8-bit, one to four components, any
sampling, restart markers); progressive, lossless and arithmetic-coded files
answer `nil`. A damaged or cut file answers `nil` or a picture, never a crash.

## Images and threads

An image never changes once made, so one made on another thread can be sent
to the UI through an [inbox](windows.md#background-work-the-inbox).
`from_jpeg` and `from_rgba` run on any thread. `from_png` has to run on the UI
thread for now: iyi 0.22's `std/png` cannot be reached from a parallel task.

## Drawing images yourself

Any widget can draw one: `c.draw_image(img, rect)` scales the whole image to
fill `rect` (smoothly; keep the aspect ratio yourself, for example with
`ImageView.fit(img, bounds)`). Each backend turns an image into a native one
(a texture, bitmap or surface) the first time it is drawn and keeps it, so
drawing the same `Image` again is cheap; make an image once and keep it, rather
than decoding it again for every frame.
