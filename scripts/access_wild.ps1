# Reads and uses examples/smoke_access_wild through Windows' UI Automation client while the
# window changes at random. What it asks about may be gone, which is an answer like any
# other; the program must neither end nor hang. Usage: access_wild.ps1 PROGRAM
param([string]$program)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, WindowsBase
$any = [Windows.Automation.Condition]::TrueCondition
$units = [Enum]::GetValues([Windows.Automation.Text.TextUnit])
$dice = New-Object Random 1
$p = Start-Process $program -PassThru -RedirectStandardOutput wild.txt -RedirectStandardError wild_err.txt
# Or its exit code is not kept.
$null = $p.Handle
while (-not $p.MainWindowHandle -and -not $p.HasExited) { Start-Sleep -Milliseconds 50; $p.Refresh() }
$end = (Get-Date).AddSeconds(90)
$read = 0; $done = 0; $gone = 0; $texts = 0
while (-not $p.HasExited -and (Get-Date) -lt $end) {
  try { $all = @([Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle).FindAll('Descendants', $any)) } catch { $gone++; continue }
  foreach ($e in $all) {
    try {
      $null = $e.Current.Name, $e.Current.ControlType, $e.Current.BoundingRectangle, $e.Current.IsEnabled, $e.Current.HasKeyboardFocus
      $read++
      foreach ($id in $e.GetSupportedPatterns()) {
        # Not the window's own: that one closes it.
        if ($id.ProgrammaticName -match '^(Window|Transform)') { continue }
        $k = $e.GetCurrentPattern($id)
        if ($id.ProgrammaticName -match '^Text') {
          $t = $k.DocumentRange
          $null = $t.GetText(50), $t.GetBoundingRectangles(), $k.GetSelection()
          $u = $units[$dice.Next($units.Length)]
          $t.ExpandToEnclosingUnit($u)
          $null = $t.Move($u, $dice.Next(-3, 4)), $t.MoveEndpointByUnit('End', $u, $dice.Next(-3, 4)), $t.GetText(-1)
          $t.Select()
          $texts++
        }
        if ($dice.Next(4)) { continue }
        switch -Regex ($id.ProgrammaticName) {
          '^Invoke' { $k.Invoke() }
          '^Toggle' { $k.Toggle() }
          '^SelectionItem' { $k.Select() }
          '^ExpandCollapse' { if ($dice.Next(2)) { $k.Expand() } else { $k.Collapse() } }
          '^RangeValue' { $k.SetValue($dice.Next(-50, 200)) }
          '^Value' { $k.SetValue('12,5 x') }
        }
        $done++
      }
    } catch { $gone++ }
  }
}
"$read read, $done done, $texts texts walked, $gone answers that it is gone or cannot be done"
Get-Content wild.txt, wild_err.txt
if (-not $p.HasExited) { $p.Kill(); 'FAIL: it hangs'; exit 1 }
$p.WaitForExit()
if ($p.ExitCode -ne 0) { "FAIL: exit code $($p.ExitCode)"; exit 1 }
if ($read -lt 200 -or $done -lt 20 -or $texts -lt 5) { 'FAIL: hardly anything was read'; exit 1 }
