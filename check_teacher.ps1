param([Parameter(Mandatory=$true)][string]$TeacherScript)
# This helper calls the teacher's original script. It does not replace it.
$ErrorActionPreference = 'Stop'
$scriptFile = (Resolve-Path -LiteralPath $TeacherScript).Path
$cases = @(
    @{ Name='01_variant4'; Proc='A:4:0,B:6:1,C:2:2,D:7:4'; Q=2 },
    @{ Name='02_simultaneous'; Proc='A:3:0,B:2:0,C:1:0'; Q=1 },
    @{ Name='03_idle'; Proc='A:2:2,B:1:6'; Q=2 }
)
$dest = Join-Path $PSScriptRoot 'teacher_outputs'
New-Item -ItemType Directory -Path $dest -Force | Out-Null
foreach ($case in $cases) {
    $proc = $case.Proc
    $q = $case.Q
    Write-Host ("=== " + $case.Name + " ===")
    & $scriptFile -Algo All -Q $q -Proc $proc | Tee-Object -FilePath (Join-Path $dest ($case.Name + '.txt'))
}
Write-Host 'Compare teacher_outputs with logs and complete README.md. Actual matches must be checked.'
