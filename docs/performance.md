# Fast apps

kilim draws only what changed and sleeps the rest of the time, so most apps have
nothing to do for speed. This page is for the ones with long lists, long texts or work
that takes a while. How kilim itself works is under
[What kilim does to stay fast](platforms.md#what-kilim-does-to-stay-fast).

## The short version

- Show many rows in one [`ListView`](widgets.md#list-view) or [table](widgets.md#table), not in a widget each.
- Send slow work to another thread and its result through an [inbox](windows.md#background-work-the-inbox).
- Set a long text once, not at every keystroke.
- Make an image, a path or a typeface once and keep it.
- Ship with `--release`: kilim's own work runs three to five times faster.

## Many rows

A row made of widgets is measured, styled and laid out, seen or not. A `ListView` is one
widget: it draws the rows in view and nothing else. With 10,000 rows, in milliseconds:

| | A row, a checkbox and a button each | `ListView` |
|---|---:|---:|
| All styles found, as the window opens or gets a new stylesheet | 73 | not per row |
| A frame after a resize | 5.4 | 0.02 |
| A frame after one row changed | 1.0 | 0.4, with all rows set again |

A few hundred rows of widgets are fine. Past a thousand use a `ListView`, or show a part and
a button for more.

`list.rows = rows` takes the whole list each time. Give the rows a `key` and the selection
stays where it was.

## Slow work

Everything in a window runs on one thread: while a handler reads a big file, nothing is
drawn and no key is answered. A frame at 60 Hz is 16 ms; what takes longer belongs in a task
of its own, which [sends](windows.md#background-work-the-inbox) what it found:

```iyi
found = win.inbox(String) { |text| preview.text = text; nil }
group do |g|
  g.spawn(unit: :new) { found.send(read_report) }
  win.run
end
```

Send one big result rather than thousands of small ones: each is a call on the UI thread.

Change as much as you like in one handler. The frame comes after it, once, whether it set
one label or a hundred.

## Long texts

| 10,000 lines | ms |
|---|---:|
| A keystroke in a text area, with its frame | 0.8 |
| A text area's lines wrapped anew, after a resize | 50 |
| A Markdown view's `text =`, with its frame | 190 |

So typing in a long text is fine, and setting one at each keystroke is not. For a preview
beside an editor, wait until the user pauses:

```iyi
class Notes
  getter editor : TextArea = TextArea.new("Notes")
  getter preview : MarkdownView = MarkdownView.new
  property timer : Int32? = nil
end

notes = Notes.new
notes.editor.on_change = ->(text : String) do
  if id = notes.timer
    win.cancel_timer(id)
  end
  notes.timer = win.after(200) { notes.preview.text = notes.editor.text }
  nil
end
```

A log that grows for ever gets slower with every line. Keep the last few thousand, or
show it in a `ListView`.

## Images, paths and typefaces

The first time an [image](images.md) is drawn it goes to the graphics card, and stays there
as long as it is the same `Image`. Decoding the file again makes another one. The same goes
for a [path](custom-widgets.md#vector-paths) and a [typeface](text.md#typefaces): make each
once.

Show a photo at the size it has on screen: `img.scaled(200, 150)`, made once, takes a
hundredth of the memory of a 2000 x 1500 one.

## Timers and transitions

`win.every(16)` wakes the app sixty times a second, for good, and a laptop's battery pays
for it. Use a timer only for what has to be looked at again, as seldom as will do, and
cancel it when it is done. What another thread finds out needs none: an inbox wakes the
window by itself.

A [transition](styling.md#borders-shadows-and-transitions) draws frames only while it runs.
On a button that costs nothing worth counting; when 10,000 widgets start one at once, that
frame takes 90 ms.

## Widgets of your own

- `draw` runs in every frame in which anything in the window changed, not only your widget.
  Work things out when they change, and only draw there.
- Call `invalidate` when something did change, and not from `draw` or `layout`.
- Return `true` from `pointer_move` only when what you mark has changed. The pointer moves a
  hundred times a second.
- For a large drawing ask `c.visible?(r)` before each part. In a [scroll](layout.md#scrolling)
  most of it is out of view.

## Measuring

Measure a release build. On Windows the window keeps count of its frames:

```iyi
win.every(1000) do
  frames, average, longest = win.ui.take_frame_stats   # since the last call, in ms
  puts "#{frames} frames, #{average.round(2)} ms, longest #{longest.round(2)} ms" if frames > 0
end
```

An app that rests shows none. If yours never does, look for a timer.

The numbers on this page are medians of [`bench/core.iyi`](../bench/core.iyi) on a Windows
desktop, from 24 December 2026: a debug build, without the drawing itself. Yours will
differ; what is slow next to what will hardly.
