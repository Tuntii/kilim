# Reads examples/smoke_access from another process, through Windows' own UI Automation
# client, and does what a screen reader does for its user. Usage: access_client.ps1 PROGRAM
param([string]$program)
$ErrorActionPreference = 'Stop'
$libs = 'UIAutomationClient', 'UIAutomationTypes', 'WindowsBase'
Add-Type -AssemblyName $libs
Add-Type -ReferencedAssemblies $libs -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Windows.Automation;
public static class Heard {
  static List<string> all = new List<string>();
  static void Add(string s) { lock (all) all.Add(s); }
  public static string Take() { lock (all) { string s = string.Join("; ", all); all.Clear(); return s; } }
  public static void Start(AutomationElement window) {
    Automation.AddAutomationFocusChangedEventHandler((s, e) => { try { Add("focus " + ((AutomationElement)s).Current.Name); } catch (ElementNotAvailableException) { } });
    Automation.AddAutomationPropertyChangedEventHandler(window, TreeScope.Subtree, (s, e) => Add(e.Property.ProgrammaticName + " " + e.NewValue),
      TogglePattern.ToggleStateProperty, ExpandCollapsePattern.ExpandCollapseStateProperty, ValuePattern.ValueProperty, RangeValuePattern.ValueProperty);
    Automation.AddAutomationEventHandler(TextPattern.TextChangedEvent, window, TreeScope.Subtree, (s, e) => Add("text"));
    Automation.AddAutomationEventHandler(TextPattern.TextSelectionChangedEvent, window, TreeScope.Subtree, (s, e) => Add("caret"));
  }
}

// The newer client, which NVDA uses too: unlike .NET's it lets go of every element at once.
[ComImport, Guid("30cbe57d-d9d0-452a-ab13-7ac5ac4825ee"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IClient {
  void CompareElements(); void CompareRuntimeIds(); void GetRootElement();
  IElement ElementFromHandle(IntPtr window);
  void ElementFromPoint(); void GetFocusedElement(); void GetRootElementBuildCache(); void ElementFromHandleBuildCache();
  void ElementFromPointBuildCache(); void GetFocusedElementBuildCache(); void CreateTreeWalker();
  IWalker ControlViewWalker();
}
[ComImport, Guid("d22108aa-8ac5-49a5-837b-37bbb3d7591e"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IElement {
  void SetFocus(); void GetRuntimeId(); void FindFirst(); void FindAll(); void FindFirstBuildCache(); void FindAllBuildCache(); void BuildUpdatedCache();
  object GetCurrentPropertyValue(int id);
}
[ComImport, Guid("4042c624-389c-4afc-a630-9df854a541fc"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IWalker {
  void GetParentElement(); IElement GetFirstChildElement(IElement e); void GetLastChildElement(); IElement GetNextSiblingElement(IElement e);
}
public static class Reader {
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr window, uint message, IntPtr a, IntPtr b);
  // Is there a dialog in the window? .NET's client does not know that property.
  public static bool Dialog(IntPtr window) {
    IClient c = (IClient)Activator.CreateInstance(Type.GetTypeFromCLSID(new Guid("ff48dba4-60ef-4201-aa87-54103eef594e")));
    walk = c.ControlViewWalker();
    for (IElement k = walk.GetFirstChildElement(c.ElementFromHandle(window)); k != null; k = walk.GetNextSiblingElement(k))
      if (true.Equals(k.GetCurrentPropertyValue(30174))) return true;
    return false;
  }
  static IWalker walk; static int seen;
  static void Read(IElement e) {
    if ((string)e.GetCurrentPropertyValue(30005) != null) seen++;
    for (IElement k = walk.GetFirstChildElement(e); k != null; ) { Read(k); IElement n = walk.GetNextSiblingElement(k); Marshal.ReleaseComObject(k); k = n; }
  }
  public static int Times(IntPtr window, int n) {
    IClient c = (IClient)Activator.CreateInstance(Type.GetTypeFromCLSID(new Guid("ff48dba4-60ef-4201-aa87-54103eef594e")));
    walk = c.ControlViewWalker();
    IElement w = c.ElementFromHandle(window);
    while (n-- > 0) Read(w);
    Marshal.ReleaseComObject(w);
    return seen;
  }
}
'@
$script:bad = 0
function Check($got, $want, $what) {
  if ($got -ceq $want) { "ok: $what" } else { $script:bad++; "FAIL: $what`n  got:  $got`n  want: $want" }
}
function Pattern($e, $type) {
  $p = $null
  if ($e.TryGetCurrentPattern($type::Pattern, [ref]$p)) { $p }
}
$toggle = [Windows.Automation.TogglePattern]; $value = [Windows.Automation.ValuePattern]; $item = [Windows.Automation.SelectionItemPattern]
$range = [Windows.Automation.RangeValuePattern]; $opens = [Windows.Automation.ExpandCollapsePattern]; $text = [Windows.Automation.TextPattern]
$invoke = [Windows.Automation.InvokePattern]
$unit = [Windows.Automation.Text.TextUnit]; $end = [Windows.Automation.Text.TextPatternRangeEndpoint]
$walk = [Windows.Automation.TreeWalker]::ControlViewWalker
function Say($e) {
  $c = $e.Current
  $s = $c.ControlType.ProgrammaticName.Substring(12) + ' ' + $c.Name
  if ($p = Pattern $e $toggle) { $s += ' ' + $p.Current.ToggleState }
  if ($p = Pattern $e $value) { $s += ' =' + ($p.Current.Value -replace "`n", '|') }
  if ($p = Pattern $e $range) { $s += " ($($p.Current.Minimum) to $($p.Current.Maximum))" }
  if ($p = Pattern $e $opens) { $s += ' ' + $p.Current.ExpandCollapseState }
  if ($c.AcceleratorKey) { $s += ' ' + $c.AcceleratorKey }
  if (-not $c.IsEnabled) { $s += ' off' }
  if (($p = Pattern $e $item) -and $p.Current.IsSelected) { $s += ' selected' }
  $s
}
function Say-All($e) { (@(Inside $e) | ForEach-Object { Say $_ }) -join '; ' }
function Inside($e) {
  $k = $walk.GetFirstChild($e)
  while ($k) { if ($k.Current.ControlType.ProgrammaticName -ne 'ControlType.TitleBar') { $k }; $k = $walk.GetNextSibling($k) }
}
function Until($what, $test) {
  foreach ($i in 1..50) { if (& $test) { return }; Start-Sleep -Milliseconds 100 }
  $script:bad++; "FAIL: $what did not happen in 5 s"
}

$p = Start-Process $program -PassThru -NoNewWindow -RedirectStandardOutput access.txt
# Kept, or its exit code is not.
$null = $p.Handle
Until 'the window' { $p.Refresh(); $p.MainWindowHandle -ne 0 }
$w = [Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
Check $w.Current.Name 'Access' 'the title'
$all = @(Inside $w)
Check (Say-All $w) 'Tab Pages; Button Save; Button Undo off; CheckBox Start with Windows Off; Text Name; Edit Name =loser; Text Font size; Spinner Font size =12; List Tasks' 'names, roles and states'
$pages, $save, $undo, $start, $null, $name, $null, $size, $tasks = $all
Check (Say-All $pages) 'TabItem Tasks selected; TabItem More' 'the tabs'
$rows = @(Inside $tasks)
Check (($rows | ForEach-Object { Say $_ }) -join '; ') 'Text Today; ListItem Write the docs, kilim; ListItem Ship it; ListItem Rest' 'the rows'
Check $walk.GetParent($rows[1]).Current.Name 'Tasks' 'a row is in its list'
Check $walk.GetPreviousSibling($rows[2]).Current.Name 'Write the docs, kilim' 'back from a row'
Check $walk.GetLastChild($tasks).Current.Name 'Rest' 'the last row'
Check $walk.GetPreviousSibling($start).Current.Name 'Undo' 'back from a widget'

$r = $start.Current.BoundingRectangle
$in = $w.Current.BoundingRectangle
Check ($in.Contains($r) -and $r.Width -gt 50 -and $r.Height -gt 10) $true "a place in the window: $r in $in"
$at = New-Object Windows.Point ($r.X + 5), ($r.Y + 5)
Check ([Windows.Automation.AutomationElement]::FromPoint($at).Current.Name) 'Start with Windows' 'what is under a point'

[Heard]::Start($w)
$name.SetFocus()
Until 'the focus' { $name.Current.HasKeyboardFocus }
Start-Sleep -Milliseconds 300
Check ([Heard]::Take()) 'focus Name' 'the focus is told'
Check $save.Current.HasKeyboardFocus $false 'and only one has it'
Check ([Windows.Automation.AutomationElement]::FocusedElement.Current.Name) 'Name' 'the focused element'

(Pattern $save ([Windows.Automation.InvokePattern])).Invoke()
Until 'the click' { (Get-Content access.txt) -contains 'saved' }
(Pattern $start $toggle).Toggle()
Check (Say $start) 'CheckBox Start with Windows On' 'turned over'
(Pattern $name $value).SetValue('kilim')
Check (Say $name) 'Edit Name =kilim' 'a text put in'
(Pattern $name $value).SetValue('kilim app')
Check (Say $name) 'Edit Name =kilim app' 'a longer one'
(Pattern $size $value).SetValue('8')
(Pattern $size $value).SetValue('20')
Check (Say $size) 'Spinner Font size =20' 'a number put in'
(Pattern $rows[2] $item).Select()
Check (Say $rows[2]) 'ListItem Ship it selected' 'a row chosen'
$chosen = (Pattern $tasks ([Windows.Automation.SelectionPattern])).Current.GetSelection()
Check ($chosen | ForEach-Object { $_.Current.Name }) 'Ship it' 'the list says which'
Check (Pattern $rows[2] $item).Current.SelectionContainer.Current.Name 'Tasks' 'and the row in which list'
try { (Pattern $undo ([Windows.Automation.InvokePattern])).Invoke(); Check 'clicked' 'refused' 'a button that is off' } catch { "ok: a button that is off: $($_.Exception.InnerException.GetType().Name)" }
Start-Sleep -Milliseconds 300
function Told { ([Heard]::Take() -replace '\b(Value|Toggle|ExpandCollapse)PatternIdentifiers\.') -replace 'RangeValuePatternIdentifiers\.ValueProperty', 'Number' }
Check (Told) 'focus Save; focus Start with Windows; ToggleStateProperty 1; focus Name; ValueProperty kilim; text; caret; ValueProperty kilim app; text; caret; focus Font size; ValueProperty 8; text; caret; ValueProperty 20; text; caret; focus Tasks; focus Ship it' 'what the reader heard of'
Check ((Get-Content access.txt) -join '; ') 'saved; start true; name ; name kilim; name ; name kilim app; size 8.0; size 20.0; row 2' 'what the app heard of'

# A text, by its letters and words.
function Around($r, $u) { $r = $r.Clone(); $r.ExpandToEnclosingUnit($u); $r.GetText(-1) }
$name.SetFocus()
Until 'the focus' { $name.Current.HasKeyboardFocus }
$t = Pattern $name $text
$caret = @($t.GetSelection())
Check "$($caret.Count) [$($caret[0].GetText(-1))]" '1 []' 'a caret is an empty selection'
Check ($t.DocumentRange.GetText(-1)) 'kilim app' 'the whole text'
Check ($caret[0].CompareEndpoints($end::Start, $t.DocumentRange, $end::End)) '0' 'the caret is at its end'
$back = $caret[0].Clone()
Check "$($back.Move($unit::Character, -1)) $(Around $back $unit::Character) $(Around $back $unit::Word)" '-1 p app' 'what stands before it'
Check $caret[0].Compare($back) $false 'another place'
Check $caret[0].Compare(@($t.GetSelection())[0]) $true 'the same place, asked again'
$back.ExpandToEnclosingUnit($unit::Word)
$back.Select()
Check (@($t.GetSelection())[0].GetText(-1)) 'app' 'a word chosen'
$box = $back.GetBoundingRectangles()[0]
Check ($name.Current.BoundingRectangle.Contains($box) -and $box.Width -gt 10) $true "where it is: $box"
$under = $t.RangeFromPoint((New-Object Windows.Point ($box.X + 1), ($box.Y + 5)))
Check "$($under.CompareEndpoints($end::Start, $back, $end::Start)) $($back.GetEnclosingElement().Current.Name)" '0 Name' 'and what is there'
Start-Sleep -Milliseconds 300
Check (Told) 'focus Name; caret' 'the reader hears of the selection'

# The other page.
(Pattern (@(Inside $pages)[1]) $item).Select()
Check (Say-All $w) 'Tab Pages; ComboBox Theme =Dark Collapsed; Edit Ink =#e5484d Collapsed; Button Delete; Edit Notes =one two|three; Separator Panes =200 (80 to 307); Group Rows; Slider Zoom =40 (0 to 100)' 'the second page'
$pages, $theme, $ink, $delete, $notes, $panes, $sizes, $zoom = @(Inside $w)
Check (Say-All $sizes) 'RadioButton Small selected; RadioButton Large' 'radio buttons'
(Pattern (@(Inside $sizes)[1]) $item).Select()
(Pattern $zoom $range).SetValue(70)
(Pattern $panes $range).SetValue(150)
$t = Pattern $notes $text
$at = $t.DocumentRange.Clone()
$at.MoveEndpointByRange($end::End, $at, $end::Start)
Check "$($at.Move($unit::Line, 1)) $(Around $at $unit::Line)" '1 three' 'a text of two lines'
(Pattern $theme $opens).Expand()
Until 'the list' { @(Inside $w).Count -eq 9 }
Check (Say-All (@(Inside $w)[8])) 'ListItem Light; ListItem Dark selected; ListItem System' 'the open list'
(Pattern (@(Inside (@(Inside $w)[8]))[2]) $item).Select()
Check (Say $theme) 'ComboBox Theme =System Collapsed' 'chosen from it'
(Pattern $ink $opens).Expand()
Until 'the picker' { @(Inside $w).Count -eq 9 }
$parts = @(Inside (@(Inside $w)[8]))
Check (($parts | ForEach-Object { Say $_ }) -join '; ') ('Slider Saturation =69 % (0 to 100); Slider Brightness =90 % (0 to 100); Slider Hue =358{0} (0 to 360)' -f [char]0xB0) 'the parts of the picker'
Check "$((Pattern $ink $opens).Current.ExpandCollapseState) $((Pattern $ink $value).Current.IsReadOnly) $((Pattern $parts[0] $value).Current.IsReadOnly)" 'Expanded False True' 'open, and a text can be put in the field only'
(Pattern $parts[2] $range).SetValue(120)
(Pattern $ink $opens).Collapse()
Check (Say $ink) 'Edit Ink =#48e548 Collapsed' 'another hue'
Start-Sleep -Milliseconds 300
Check (Told) 'focus Tasks; focus More; focus Small; focus Large; focus Zoom; Number 70; focus Panes; Number 150; focus Theme; focus Dark; focus Theme; focus Ink; focus Saturation; focus Hue; focus Ink' 'what the reader heard of'
# A text goes to the field while the picker is open, which then closes under it.
(Pattern $ink $opens).Expand()
Until 'the picker' { @(Inside $w).Count -eq 9 }
Start-Sleep -Milliseconds 300
(Pattern $ink $value).SetValue('#123456')
Start-Sleep -Milliseconds 300
$null = Told
(Pattern $ink $opens).Collapse()
Start-Sleep -Milliseconds 300
Check (Told) 'ExpandCollapseStateProperty 0' 'that it closed'
$delete.SetFocus()
Until 'the focus' { $delete.Current.HasKeyboardFocus }
# The menu key goes down.
[Reader]::PostMessage($p.MainWindowHandle, 0x100, [IntPtr]0x5D, [IntPtr]0) | Out-Null
Until 'the menu' { @(Inside $w).Count -eq 9 }
$menu = @(Inside $w)[8]
Check $menu.Current.ControlType.ProgrammaticName 'ControlType.Menu' 'a menu'
$lines = @(Inside $menu)
Check (Say-All $menu) 'MenuItem Copy Ctrl+C; MenuItem Wrap On; Separator ; MenuItem Paste off' 'its rows'
(Pattern $lines[0] $invoke).Invoke()
Until 'the copy' { (Get-Content access.txt) -contains 'copied' }
Start-Sleep -Milliseconds 300
Check (Told) 'focus Delete; focus Copy; focus Delete' 'to the menu and back'
(Pattern $delete $invoke).Invoke()
Until 'the dialog' { [Reader]::Dialog($p.MainWindowHandle) }
$asks = @(Inside $w)[0]
Check (Say-All $w) 'Pane Delete it?' 'a dialog is all there is'
Check (Say-All $asks) 'Text It is gone for good.; Button Cancel; Button Delete' 'what it says and offers'
(Pattern (@(Inside $asks)[2]) $invoke).Invoke()
Until 'the answer' { (Get-Content access.txt) -contains 'deleted' }
Start-Sleep -Milliseconds 300
Check (Told) 'focus Delete; focus Delete' 'to the dialog and back'
$tells = @(Inside $w)[-3..-1]
Check (($tells | ForEach-Object { Say $_ }) -join '; ') 'Text Deleted; Button Undo; Button Close' 'a message, after the rest'
(Pattern $tells[1] $invoke).Invoke()
Until 'the undo' { (Get-Content access.txt) -contains 'undone' }
Start-Sleep -Milliseconds 300
# The message is gone as soon as Undo is pressed, mostly before its name can be asked for.
Check ((Told) -replace '^focus Undo; ') 'focus Delete' 'to the message and back'
Check ((Get-Content access.txt | Select-Object -Skip 9) -join '; ') 'page 1; rows 1; zoom 70; split 150; theme 2; copied; deleted; undone' 'what the app heard of'

[Windows.Automation.Automation]::RemoveAllEventHandlers()
# A reader asks all day long: what it let go of must not stay.
"$([Reader]::Times($p.MainWindowHandle, 60)) read"
$t = Pattern $notes $text
foreach ($i in 1..400) { $null = @($t.GetSelection())[0].Clone() }
Remove-Variable all, rows, save, undo, start, name, size, tasks, chosen, pages, theme, ink, delete, notes, panes, sizes, zoom, t, at, caret, back, under, parts, asks, menu, lines, tells
[GC]::Collect(); [GC]::WaitForPendingFinalizers()
Start-Sleep -Milliseconds 300
$p.CloseMainWindow() | Out-Null
if (-not $p.WaitForExit(5000)) { $script:bad++; 'FAIL: it did not close'; $p.Kill() }
$last = Get-Content access.txt | Select-Object -Last 1
$last
# .NET's client keeps a few for each of its walks.
Check ([int]($last -replace '\D') -lt 300) $true 'elements and texts are let go of'
"exit code $($p.ExitCode)"
if ($script:bad) { exit 1 }
