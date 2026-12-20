# Styling with stylesheets

A **stylesheet** restyles kilim's widgets the way CSS restyles a web page: you
write rules in your code, give them to the window, and every widget they match
draws in the new look. Nothing is loaded from disk and there is no web view:
the sheet is parsed once into plain values, and each widget's style is worked
out only when something it depends on changes.

<!-- shot: styled | A small form restyled with a stylesheet: a bold title, a pill-shaped indigo button, an indigo focus ring and a tinted card -->

```crystal
import github.com/tuntii/kilim
import github.com/tuntii/kilim/kilim/widget::{Widget}

APP_CSS = <<-CSS
  :root { --brand: #4f46e5; --on-brand: white; --brand-soft: #eef2ff; --radius: 10; }
  @dark { :root { --brand: #a5b4fc; --on-brand: #1e1b4b; --brand-soft: #1e1b4b; } }

  column#page { padding: 24; gap: 14; }
  label.title { font-size: 22; font-weight: bold; }
  panel.card { padding: 18; gap: 10; radius: 14; background: var(--brand-soft); border-color: transparent; }
  button { radius: 999; padding: 0 18; height: 34; }
  button.primary { background: var(--brand); color: var(--on-brand); border-color: var(--brand); }
  button.primary:hover { background: mix(var(--brand), black, 0.15); }
  textbox { radius: 8; height: 34; }
  textbox:focus { border-color: var(--brand); }
  toggle { accent-color: var(--brand); }
  CSS

def main : Int32
  card = Kilim.panel([
    Kilim.label("Shared notes", bold: true),
    Kilim.toggle("Let members edit", checked: true),
    Kilim.toggle("Email me a weekly summary"),
    Kilim.label("3 of 10 seats used", style: "color: var(--brand)"),
  ] of Widget, classes: "card", sizing: Kilim.fill)
  page = Kilim.column([
    Kilim.label("Workspace", classes: "title"),
    Kilim.label("Invite people and choose how they work together.", muted: true),
    Kilim.row([Kilim.textbox("name@example.com"), Kilim.button("Invite", primary: true)] of Widget, spacing: 8),
    card,
  ] of Widget, id: "page")
  win = Kilim.window("Workspace", 440, 340, page)
  win.stylesheet = Kilim.css(APP_CSS)
  win.run
  0
end

exit main
```

Your sheet goes over kilim's own default one: a rule of yours beats a default
rule of the same weight, and everything you leave out keeps the default look.
`win.stylesheet = nil` goes back to the default alone.

## Rules

A rule is a selector and declarations, as in CSS:

```css
button.primary:hover { background: var(--accent-hover); color: white; }
```

Comments are `/* ... */`. Several selectors can share the declarations:
`button, dropdown { radius: 4; }`.

### Selectors

| Selector | Matches |
|---|---|
| `button` | a widget of that type (see the table below) |
| `.primary` | a widget with that class |
| `#sidebar` | the widget with that id |
| `*` | every widget |
| `:hover`, `:active`, `:focus`, `:checked` | a widget under the pointer, pressed, focused, or a checked checkbox or toggle |
| `column#sidebar button` | a button anywhere inside `#sidebar` |
| `row > button` | a button that is a direct child of a row |

Parts combine: `button.primary#save:hover:focus`. A dropdown's open list is
inside the dropdown for selectors, so `#toolbar dropdown-option` reaches its
rows.

### Which rule wins

The rule with more ids wins, then the one with more classes and states, then
the one with more types; on a tie your sheet beats the default one, and a
later rule beats an earlier one. A widget's own `style:` beats every rule.
There is no `!important`.

The default sheet styles states with their own rules (`button:hover`,
`button:active`, ...). A rule like `button { background: ... }` in your sheet
changes the resting colour but not those: restyle `:hover` and `:active` too
if you change a button's background.

## Ids, classes and inline styles

Every builder takes `id:`, `classes:` (separated by spaces) and `style:`:

```crystal
save = Kilim.button("Save", primary: true, id: "save", classes: "wide")
note = Kilim.label("Saved", style: "color: #16a34a; font-weight: bold")
```

On any widget, `w.id = "name"`, `w.add_class("x")`, `w.remove_class("x")`,
`w.toggle_class("x")` and `w.style = "..."` change them later, and the widget
restyles on the next frame. `Kilim.button(primary: true)` is the class
`primary`; `Kilim.label(muted: true)` is the class `muted`.

A colour, font, padding or spacing given to a builder directly
(`label(color:)`, `label(size:, bold:)`, `column(padding:, spacing:)`,
`panel(background:, border:, radius:)`) beats the stylesheet for that widget.

## Properties

| Property | Takes | Inherited |
|---|---|---|
| `background` (`background-color`) | a colour | no |
| `color` | a colour | yes |
| `border-color` | a colour | no |
| `accent-color` | a colour | yes |
| `muted-color` | a colour | yes |
| `radius` (`border-radius`) | a number | no |
| `padding` | 1, 2 or 4 numbers, as in CSS | no |
| `gap` | a number | no |
| `font-size` | a number | yes |
| `font-weight` | `normal`, `bold` or a number (600 and up is bold) | yes |
| `height` | a number | no |
| `min-width` | a number | no |

Numbers are logical units (`12` and `12px` are the same). An inherited property
set on a container reaches every widget inside it that does not set its own:
`#sidebar { color: #334155; }` recolours all the text in the sidebar.

### What each widget reads

| Type | Reads |
|---|---|
| `button` | background, color, border-color, radius, padding (left and right), height, font |
| `checkbox` | box: background, border-color, radius; check mark: accent-color; text: color, font; height |
| `toggle` | track off: background; track on: accent-color; radius (up to a pill); focus ring: border-color; text: color, font; height |
| `radio-group` | circle: background, border-color; dot: accent-color; text: color, font; row height |
| `slider` | track: background; filled part: accent-color; thumb: border-color, radius; height |
| `progress-bar` | background, accent-color (the filled part), border-color, radius |
| `dropdown` | as a button; its open list `dropdown-list`: background, border-color, radius; each row `dropdown-option`: background (under the pointer or the keys), color, accent-color (the chosen one), radius, padding, height |
| `label` | color, font |
| `textbox`, `text-area` | background, color, border-color, radius, padding, muted-color (the placeholder), min-width, height |
| `list-view` | color, muted-color (headers and details), accent-color (the drop line), padding (inside each row) |
| `tabs` | color (the chosen title), muted-color (the others), accent-color (the underline) |
| `row`, `column` | padding, gap, and background, border-color, radius if you give them a colour |
| `panel` | padding, gap, background, border-color, radius |
| `dialog` | padding, gap, background, border-color, radius |
| `scroll`, `image` | nothing yet: they can be matched (`scroll label { ... }`) |

A widget of your own has the type its `style_type` returns (`""` by default:
only `*`, classes and ids reach it) and reads its resolved values from
`style` (`style.background`, `style.padding.l`, `style.font`, ...). Name your
types when you parse the sheet: `Kilim.css(text, ["meter"])`; an unknown type
is an error otherwise, so a typo does not go unnoticed.

## Colours and values

Colours are `#rgb`, `#rgba`, `#rrggbb`, `#rrggbbaa`, `rgb(r, g, b)`,
`rgba(r, g, b, a)` (a from 0 to 1), `white`, `black` and `transparent`.

- `var(--name)` and `var(--name, fallback)` read a variable.
- `mix(a, b, t)` is the colour `t` of the way from `a` to `b`:
  `mix(var(--accent), black, 0.12)` is the accent a little darker.
- `calc()` does `+ - * /` and brackets; `min()` and `max()` take any number
  of values: `radius: calc(var(--radius) * 2)`.

A variable that neither the palette, the default sheet nor your sheet defines
is an error when the sheet is parsed (`var(--acent)` is caught), unless
`var()` gives a fallback. A value that cannot be worked out when it is applied
(a colour variable where a number belongs, a division by zero) leaves the
property as it was. Numbers are clamped to ±100 000, and one value chains at
most 1000 terms.

## Variables and the palette

Variables are set in `:root`:

```css
:root { --brand: #0f766e; --gap: 10; }
column { gap: var(--gap); }
```

The window's palette is there as variables too, and follows a palette change:
`--bg`, `--fg`, `--muted`, `--border`, `--accent`, `--on-accent`,
`--button-bg`, `--button-hover`, `--button-pressed`, `--focus-ring`,
`--scrollbar`, `--popup-bg`, `--row-selected`, `--row-hover`, `--selection`,
`--scrim` and `--radius`. The default sheet adds `--pill`, `--half-radius`,
`--accent-hover` and `--accent-pressed`. Setting `--radius` in your `:root`
rounds every widget that uses it.

### Light and dark

Rules and variables inside `@light { ... }` or `@dark { ... }` apply only in
that palette, so one sheet covers both:

```css
@dark {
  :root { --brand: #2dd4bf; }
  label.hint { color: #94a3b8; }
}
```

## Mistakes

`Kilim.css` and `w.style =` treat a mistake in a sheet as a mistake in the
program: they print where it is and exit.

```
kilim: stylesheet line 3, col 12: unknown property 'colour'
```

To check a sheet that comes from elsewhere (a user's theme), parse it
yourself: `Kilim::Css::Stylesheet.parse(text)` returns the sheet or a
`StyleError` with `line`, `col` and `message`, and never stops the program.

## Not yet

Stylesheets set colours, corners, spacing, sizes and fonts. Border widths,
shadows, transitions and layout (positions, flex) are not in them yet. A
slider's thumb, a toggle's knob, a radio row under the pointer and the
scrollbars follow the palette (`--button-*`, `--on-accent`, `--scrollbar`).
