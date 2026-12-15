# Static checks of seed_windows.ps1 against Windows PowerShell 5.1 (what the seed runs in).
# Used by the lint job of .github/workflows/artifact-tests.yml; needs pwsh + PSScriptAnalyzer.
$ErrorActionPreference = "Stop"
$profile51 = "win-8_x64_10.0.17763.0_5.1.17763.316_x64_4.0.30319.42000_framework"
$settings = @{
    IncludeDefaultRules = $true
    Rules = @{
        PSUseCompatibleCommands = @{ Enable = $true; TargetProfiles = @($profile51) }
        PSUseCompatibleSyntax   = @{ Enable = $true; TargetVersions = @("5.1") }
        PSUseCompatibleTypes    = @{ Enable = $true; TargetProfiles = @($profile51) }
    }
}
# Rules that do not fit a throw-away seed script
$ignoreRules = "PSAvoidUsingWriteHost", "PSAvoidUsingPlainTextForPassword", "PSAvoidUsingConvertToSecureStringWithPlainText",
    "PSUseShouldProcessForStateChangingFunctions", "PSUseApprovedVerbs", "PSAvoidUsingWMICmdlet", "PSUseSingularNouns",
    "PSAvoidUsingPositionalParameters", "PSUseDeclaredVarsMoreThanAssignments", "PSAvoidUsingCmdletAliases",
    "PSAvoidUsingBrokenHashAlgorithms",   # SHA1 on purpose: the LolDrivers IOC list uses SHA1
    "PSReviewUnusedParameter"             # -Velociraptor is used inside a Step scriptblock
# Known false positives: dynamic parameters / types loaded at runtime
$ignoreMessages = "parameter 'Type' is not available for command 'Set-ItemProperty'",
    "type 'Microsoft.VisualBasic.FileIO.FileSystem'"
$found = Invoke-ScriptAnalyzer -Path "$PSScriptRoot/seed_windows.ps1" -Settings $settings |
    Where-Object { $_.RuleName -notin $ignoreRules } |
    Where-Object { $m = $_.Message; -not ($ignoreMessages | Where-Object { $m -like "*$_*" }) }
$found | ForEach-Object { "{0,4} {1} {2}: {3}" -f $_.Line, $_.Severity, $_.RuleName, $_.Message }
if ($found) { exit 1 } else { "seed_windows.ps1: no findings" }
