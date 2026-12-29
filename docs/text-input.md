# Text input

How to build a form out of kilim's text widgets: which one to take, how to read it, how to
tell the user what is wrong, and how to test it all without a window. The keys, fonts and
input methods are in [Text and fonts](text.md), every option of each widget in
[Widgets](widgets.md#textbox-and-text-area).

The code comes from [`examples/server_app.iyi`](../examples/server_app.iyi), the form of a
program that creates servers. `iyi run examples/server.iyi` opens it:

<!-- shot: server | The form for a new server: the address is marked red, and the text beside the button says that it needs a dot -->

## Which widget

| For | Take |
|---|---|
| a line of any text | `Kilim.textbox` |
| a text of several lines, notes or code | `Kilim.text_area` |
| a number | [`Kilim.number`](widgets.md#number-field): it reads and checks the number for you |
| a text with a fixed shape (a phone number, a licence key), or an amount of money | [`Kilim.masked`](widgets.md#masked-field) |
| one of many known texts, or one that is not among them | [`Kilim.autocomplete`](widgets.md#autocomplete) |
| one of a few | a [dropdown](widgets.md#dropdown): nothing to type |
| a password | [`Kilim.password`](widgets.md#password-field) |
| a colour | [`Kilim.color`](widgets.md#colour-field) |

```iyi
    @port = Kilim.number(22, min: 1, max: 65535)
    @region = Kilim.autocomplete(REGIONS, "Region", on_change: ->(_s : String) { check })
    @licence = Kilim.masked("aaaa-9999", on_change: ->(_s : String) { check })
    @secret = Kilim.password("At least 8 characters", on_change: ->(_s : String) { check })
```

A [form](layout.md#forms) puts a label before each of them:

```iyi
    fields = Kilim.form(["Name", "Address", "Port", "Region", "Licence key", "Password", "Public key"],
      [@name, @address, @port, @region, @licence, @secret, @key] of Widget)
```

## Reading and setting the text

`text` is what the field holds, at any time. A number field has `value` and an amount of
money `amount` besides, so you never read a number out of a text yourself.

`on_change` gets the whole text at each edit of the user's; a number field calls it with the
new value once the user is done. `on_submit` runs on Enter, in the fields of one line:

```iyi
    @name = Kilim.textbox("web-1", max_length: 40, on_change: ->(_s : String) { check },
      on_submit: ->(_s : String) { create })
```

`text =` sets the text and calls neither, so an `on_change` can set another field without
going round in circles. It also empties the undo history: the user cannot undo into a text
that belonged to something else.

## Saying what is wrong

A user who has typed two letters of an address has not made a mistake yet. So the form says
nothing until Create is pressed for the first time, and from then on checks at each edit, so
that the mark goes away the moment the text is right.

One method knows the rules. It gives the first field that is not right and the words for it:

```iyi
  def wrong : {Textbox, String}?
    return {@name, "Give the server a name."} if @name.text.strip.empty?
    return {@address, "An address has a dot and no spaces."} if @address.text.includes?(" ") || !@address.text.includes?(".")
    return {@region, "Pick one of the regions."} unless REGIONS.includes?(@region.text)
    return {@licence, "The licence key is not complete."} unless @licence.complete?
    return {@secret, "The password needs 8 characters."} if @secret.text.size < 8
    nil
  end
```

The port is not in it: a number field takes nothing outside its `min` and `max`, and tells
the user itself. The region is, as an autocomplete leaves the user free to type anything.

Another method shows the answer, with a class on the field and a label:

```iyi
  def check : Nil
    return unless @tried
    bad = wrong
    [@name, @address, @region, @licence, @secret].each { |f| f.remove_class("wrong") }
    bad[0].add_class("wrong") if bad
    @problem.text = bad ? bad[1] : ""
  end
```

The class is the app's own; its [stylesheet](styling.md) gives it kilim's red, which fits the
light and the dark palette:

```css
textbox.wrong { border-color: var(--invalid) }
```

Say it in words, too, and near the button: a red outline alone is lost on somebody who does
not see red. Create puts the focus into the field, ready to be put right:

```iyi
  def create : Nil
    @tried = true
    check
    if bad = wrong
      if w = @window
        w.ui.focus(bad[0])
      end
      return
    end
    @on_done.call("#{@name.text.strip} at #{@address.text}:#{@port.value.to_i}")
  end
```

Do not take letters out of a text in `on_change`. The caret jumps, a paste loses parts
nobody told the user of, and an [input method](#input-methods) is disturbed. A mask is made
for a fixed shape; for everything else, let the user type and say what is wrong.

## A longest length, and text to copy

`max_length` stops the user at so many characters, as for the name above. An emoji is never
cut in two.

What the user may copy but not change is `read_only`. It looks like any other text, where a
disabled field is grey and cannot be selected:

```iyi
    @key = Kilim.textbox(read_only: true)
    @key.text = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAA"
```

Neither holds your own code back: `text =` sets any text.

## Several lines, and code

A text area wraps, scrolls and takes Enter as a new line. With `indent`, Tab types that
text and moves the selected lines, as an editor for code does, and Ctrl+Tab leaves the
field. [Kilim Mono](text.md#kilim-mono) makes all characters as wide:

```iyi
    @script = Kilim.text_area("Runs when the server starts", indent: "  ", face: KILIM_MONO)
```

Finding is a text field next to it: `find` while the user types, `find_next` on Enter. The
text area selects what it finds and scrolls to it:

```iyi
    @find = Kilim.textbox("Find in the script", sizing: Kilim.fit,
      on_change: ->(s : String) { @script.find(s); nil },
      on_submit: ->(s : String) { @script.find_next(s); nil })
```

It has `sizing: Kilim.fit` because it stands in a column, where a text field's usual `fill`
would make it higher, not wider.

Undo and redo are there in every field without any code, a word at a time.

## Input methods

Chinese, Japanese and Korean, and accents typed with a dead key on some systems, are
composed: the user types several keys, sees a text that is not final, underlined at the
caret, and then accepts it. Windows, macOS and Linux all show it in the field
([what Linux needs for that](text.md#input-methods-ime)).

Until it is accepted this text is not in `text`, and `on_change` has not run. For an app that
means:

- Work with `on_change` and `text`, not with keys. The Enter that accepts a composed text
  is the input method's; whether `on_submit` hears of it too is up to that.
- Do not ask for a text by its number of letters where one letter can be a whole name: 李
  is one.
- A search while typing finds nothing new while the user composes. That is right: the text
  is not there yet.

## Testing without a window

A `Ui` with the canvas and the clipboard from `kilim/testing` is a window nobody sees. Give
it the root, and send it what a user would type:

```iyi
def type(ui : Ui, w : Widget, s : String) : Nil
  ui.focus(w)
  s.each_char { |ch| ui.dispatch TextInput.new(ch.to_s) }
end
```

```iyi
  done = [] of String
  form = ServerForm.new(->(what : String) { done << what; nil })
  ui = Ui.new(form.root, RecordCanvas.new, MemoryClipboard.new)
  ui.resize(520_f32, 560_f32)

  type(ui, form.name, "web-1")
  type(ui, form.address, "localhost")
  expect_eq form.problem.text, "", "nothing is marked while the user is still typing"
  ui.dispatch KeyDown.new(Key::Enter, Mods.new)
  expect_eq form.problem.text, "An address has a dot and no spaces.", "Enter checks"
```

The whole test is [`examples/server_check.iyi`](../examples/server_check.iyi).
