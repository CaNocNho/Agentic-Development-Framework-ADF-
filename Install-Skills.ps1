[CmdletBinding(SupportsShouldProcess=$true)]
param(
 [Parameter(Mandatory=$true)][string]$TargetRepo,
 [ValidateSet("claude","codex","both")][string]$Agent="both"
)
$ErrorActionPreference="Stop"
$root=(Resolve-Path -LiteralPath $TargetRepo).Path
$locations=@()
if($Agent -in @("claude","both")) { $locations+= ".claude/skills" }
if($Agent -in @("codex","both")) { $locations+= ".agents/skills" }
foreach($loc in $locations){
  $dest=Join-Path $root $loc
  foreach($skill in Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot "skills") -Directory){
    $target=Join-Path $dest $skill.Name
    if(Test-Path -LiteralPath $target){ Write-Warning "Existing skill preserved: $target"; continue }
    if($PSCmdlet.ShouldProcess($target,"Copy ADF skill")){
      New-Item -ItemType Directory -Path $dest -Force | Out-Null
      Copy-Item -LiteralPath $skill.FullName -Destination $target -Recurse
    }
  }
}
