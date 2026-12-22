# Layout

A kilim window holds one root widget. Containers hold other widgets, so the
window is a tree: you build it once and then change it in place.

## Rows and columns

`Kilim.column` lays its children out top to bottom and `Kilim.row` left to
right. Both take `padding` (around the children) and `spacing` (between them),
in logical pixels:

```iyi
form = Kilim.column([
  Kilim.label("Name"),
  Kilim.row([Kilim.textbox("First"), Kilim.textbox("Last")] of Widget, spacing: 8),
  Kilim.button("Save", -> { save; nil }),
] of Widget, padding: 12, spacing: 8)
```

Children can change after the window is up: a `Box` (what `row` and `column`
return) has `add`, `insert(i, w)`, `remove`, `clear` and `children`. A widget
can be in one box at a time; adding it to another moves it.

## Sizing

Each child of a row or column sizes itself **along that box's direction**:

| Sizing | Takes |
|---|---|
| `Kilim.fit` | the size of its content |
| `Kilim.fixed(v)` | `v` logical pixels |
| `Kilim.fill(weight)` | a share of the space that is left, in proportion to its weight |

Across the other direction, children stretch. Builders take a `sizing:`
argument, and every widget has `sizing =`. Most widgets default to `fit`;
`textbox`, `text_area`, `list_view` and `scroll` default to `fill`.

<!-- shot: layout | Four buttons in a row: fit, fixed(120), fill(1) and fill(2) -->

A `textbox` with `fill` belongs inside a `row`; inside a `column` it would grow
vertically. A label that should wrap needs its width given: put it in a column,
or give it `fill` in a row.

## Scrolling

`Kilim.scroll(child)` is a vertically scrolling viewport with a scrollbar. The
wheel scrolls it, and when it reaches its end the wheel goes on to the parent.
The scrollbar drags too, without taking the focus from what you are typing in.
Tab moves focus into view, and so does a list's keyboard selection.

```iyi
items = Kilim.column(spacing: 4)
list = Kilim.scroll(items)
root = Kilim.column([header, list] of Widget, padding: 12, spacing: 8)
```

A `list_view` belongs inside a `scroll`: on its own it neither scrolls nor
keeps its selection in view.

## Logical pixels

Every size and position is in logical pixels. On a 150 % or Retina display the
backends scale them to physical pixels, and text and images stay sharp.

## Types and imports

`import github.com/tuntii/kilim` gives you the builders under `Kilim`. The
widget types live in submodules (`kilim/label`, `kilim/button`, `kilim/box`,
...). With only the package import, write them with their qualified names
(`Kilim::Widget::Widget`, `Kilim::Label::Label`). For short names, import the
submodule too:

```iyi
import github.com/tuntii/kilim
import github.com/tuntii/kilim/kilim/widget::{Widget}
import github.com/tuntii/kilim/kilim/label::{Label}
```

An array literal of mixed widgets needs its type, as in `[a, b] of Widget`.

## Focus

Tab and Shift+Tab move focus between the widgets that take it (buttons,
checkboxes, text fields, lists, dropdowns), in tree order, and wrap at the
ends. A focused widget draws a focus ring.
