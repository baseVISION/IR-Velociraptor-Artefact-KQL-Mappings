<#
Seed harmless traces for the Velociraptor artifact tests on Windows (marker: vrtest).

ONLY for throw-away machines (GitHub Windows runner, disposable VM). It creates a local
admin user, enables RDP, disables Defender real-time protection, registers services,
a (never started) kernel driver service, WMI subscriptions, deletes shadow copies, ...
Nothing here is malware: EICAR is the AV industry test string, the "injection" is a
suspended thread in the script's own RWX memory, the driver is a dummy file.

Usage (elevated):  $env:VRTEST_THROWAWAY = "1"; .\seed_windows.ps1 [-Velociraptor C:\path\velociraptor.exe]
Writes C:\vrtest\seed_manifest.json: {"values": {...}, "steps": [...]} for artifact_test.py --seed-manifest
#>
param([string]$Velociraptor = "")
$ErrorActionPreference = "Continue"
if ($env:VRTEST_THROWAWAY -ne "1" -or -not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Error "refusing: run elevated with VRTEST_THROWAWAY=1 on a throw-away machine only"; exit 1
}
$Root = "C:\vrtest"
New-Item -ItemType Directory -Force -Path $Root, "$Root\app" | Out-Null
$Manifest = @{ values = @{}; steps = @() }
# must not contain the user name (Windows complexity rule)
$Password = "Qx7!" + [guid]::NewGuid().ToString("N").Substring(0, 12) + "aZ9"
function Step([string]$Name, [scriptblock]$Block) {
    Write-Host "== $Name"
    $ok = $true; $before = $Error.Count; $msg = ""
    try { & $Block } catch { $ok = $false; $msg = $_.Exception.Message }
    if ($Error.Count -gt $before) { $ok = $false; if (-not $msg) { $msg = "$($Error[0])" } }
    if (-not $ok) { Write-Host "   (failed: $msg)" }
    $script:Manifest.steps += @{ name = $Name; ok = $ok; error = $msg }
}
# Velociraptor reads NTUSER.DAT / SOFTWARE / SYSTEM raw from disk: write pending registry changes into the hive files
Add-Type -Namespace VrTest -Name Reg -MemberDefinition '[DllImport("advapi32.dll")] public static extern int RegFlushKey(IntPtr hKey);'
function Flush-Registry {
    # predefined HKEYs are sign-extended 32-bit values (HKCU = (HKEY)(LONG)0x80000001)
    foreach ($h in [int]-2147483647, [int]-2147483646, [int]-2147483645) { [void][VrTest.Reg]::RegFlushKey([IntPtr]$h) }
}
function Save-Manifest { $Manifest | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 "$Root\seed_manifest.json" }
# Long-running marker processes are created by WMI (Win32_Process.Create), not as children of this script:
# processes started inside a CI step did not survive until the collection (all process-based checks failed).
function Start-Detached([string]$CommandLine) {
    $si = ([wmiclass]"Win32_ProcessStartup").CreateInstance()
    $si.ShowWindow = 0
    $r = ([wmiclass]"Win32_Process").Create($CommandLine, $null, $si)
    if ($r.ReturnValue -ne 0) { throw "Win32_Process.Create failed ($($r.ReturnValue)): $CommandLine" }
    return [int]$r.ProcessId
}

Step "auditing, command line + script block logging, prefetch on server" {
    foreach ($sub in "Logon", "Logoff", "Special Logon", "User Account Management", "Security Group Management",
                     "Process Creation", "Other Object Access Events", "Security System Extension",
                     "Audit Policy Change", "Credential Validation") {
        auditpol /set /subcategory:"$sub" /success:enable /failure:enable | Out-Null
    }
    $k = "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit"
    New-Item -Force $k | Out-Null; Set-ItemProperty $k ProcessCreationIncludeCmdLine_Enabled 1 -Type DWord
    $k = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging"
    New-Item -Force $k | Out-Null; Set-ItemProperty $k EnableScriptBlockLogging 1 -Type DWord
    Set-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management\PrefetchParameters" EnablePrefetcher 3 -Type DWord
    Set-Service SysMain -StartupType Automatic; Start-Service SysMain
}

Step "sysmon (Sysinternals, default config) for richer event logs" {
    Invoke-WebRequest -UseBasicParsing https://download.sysinternals.com/files/Sysmon.zip -OutFile "$env:TEMP\Sysmon.zip"
    Expand-Archive -Force "$env:TEMP\Sysmon.zip" "$env:TEMP\Sysmon"
    & "$env:TEMP\Sysmon\Sysmon64.exe" -accepteula -i | Out-Null
}

Step "users: vrtest (local admin, RDP)" {
    # New-LocalUser instead of "net user": net user asks Y/N for passwords > 14 chars and would hang
    New-LocalUser -Name vrtest -Password (ConvertTo-SecureString $Password -AsPlainText -Force) -Description "vrtest seed user" -PasswordNeverExpires | Out-Null
    Add-LocalGroupMember -Group Administrators -Member vrtest
    Add-LocalGroupMember -Group "Remote Desktop Users" -Member vrtest
}

Step "user profile: scheduled task as vrtest (ProfileList entry, NTUSER.DAT, 4624 type 4)" {
    schtasks /create /tn VRTestUserLogon /tr "cmd.exe /c echo vrtest" /sc once /st 23:59 /ru vrtest /rp $Password /f | Out-Null
    schtasks /run /tn VRTestUserLogon | Out-Null
    $deadline = (Get-Date).AddSeconds(90)
    do { Start-Sleep 3
         $prof = Get-ChildItem "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList" |
                 Where-Object { (Get-ItemProperty $_.PSPath).ProfileImagePath -like "*\vrtest*" }
    } until ($prof -or (Get-Date) -gt $deadline)
    if (-not $prof) { throw "no profile for vrtest after the scheduled task" }
}

Step "network logons: failed then successful (4625/4624 type 3)" {
    # through cmd: native stderr of the expected failures would otherwise count as a PowerShell error
    1..3 | ForEach-Object { cmd /c "net use \\127.0.0.1\C$ /user:vrtest wrong-password >nul 2>&1" }
    cmd /c "net use \\127.0.0.1\C$ /user:vrtest $Password >nul 2>&1"
    if ($LASTEXITCODE -ne 0) { throw "net use with the vrtest password failed (exit $LASTEXITCODE)" }
    cmd /c "net use \\127.0.0.1\C$ /delete /y >nul 2>&1"
}

Step "powershell: script block with suspicious text, encoded command, PSReadline history" {
    # Add-Type is on PowerShell's suspicious keyword list -> 4104 with level Warning (default filter of the artifact)
    powershell -NoProfile -Command "Add-Type -TypeDefinition 'public class VrTestScriptBlock { }'; Write-Output 'vrtest-scriptblock'" | Out-Null
    $enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("Write-Output 'vrtest-encoded-command'"))
    powershell -NoProfile -EncodedCommand $enc | Out-Null
    $h = "$env:APPDATA\Microsoft\Windows\PowerShell\PSReadLine"
    New-Item -ItemType Directory -Force $h | Out-Null
    Add-Content "$h\ConsoleHost_history.txt" "iwr http://example.org/vrtest.ps1 -OutFile vrtest.ps1 # vrtest-history"
    Add-Content "$h\ConsoleHost_history.txt" "Get-ChildItem C:\vrtest # vrtest-history"
}

Step "executables: renamed certutil (svchost.exe), marker exe, hijack dll, run them" {
    Copy-Item C:\Windows\System32\certutil.exe "$Root\svchost.exe"
    Copy-Item C:\Windows\System32\whoami.exe "$Root\vrtest.exe"
    Copy-Item C:\Windows\System32\version.dll "$Root\app\version.dll"
    Copy-Item C:\Windows\System32\whoami.exe "$Root\app\vrtest_app.exe"
    & "$Root\svchost.exe" -? 2>&1 | Out-Null
    & "$Root\vrtest.exe" | Out-Null
    & "$Root\app\vrtest_app.exe" | Out-Null
}

Step "persistence: run keys, scheduled task, service, kernel driver service (never started), startup lnk" {
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" VRTest "$Root\vrtest.exe"
    Set-ItemProperty "HKLM:\Software\Microsoft\Windows\CurrentVersion\Run" VRTestMachine "$Root\vrtest.exe /vrtest"
    $enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("Write-Output vrtest-task"))
    schtasks /create /tn "VRTestTask" /tr "powershell.exe -NoProfile -EncodedCommand $enc" /sc daily /st 03:17 /ru SYSTEM /f | Out-Null
    schtasks /run /tn "VRTestTask" | Out-Null
    sc.exe create VRTestSvc binPath= "C:\Windows\System32\cmd.exe /c echo vrtest" start= demand DisplayName= "vrtest seed service" | Out-Null
    [IO.File]::WriteAllBytes("$Root\vrtest.sys", [byte[]](0x4D, 0x5A) + (New-Object byte[] 1022))
    sc.exe create VRTestDrv type= kernel start= demand binPath= "$Root\vrtest.sys" DisplayName= "vrtest dummy driver" | Out-Null
    $s = (New-Object -ComObject WScript.Shell).CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\vrtest.lnk")
    $s.TargetPath = "$Root\vrtest.exe"; $s.Arguments = "/vrtest-startup"; $s.Save()
}

Step "WMI permanent event subscription (consumer runs cmd /c echo vrtest)" {
    $filter = Set-WmiInstance -Namespace root\subscription -Class __EventFilter -Arguments @{
        Name = "VRTestFilter"; EventNamespace = "root\cimv2"; QueryLanguage = "WQL"
        Query = "SELECT * FROM __InstanceModificationEvent WITHIN 3600 WHERE TargetInstance ISA 'Win32_LocalTime' AND TargetInstance.Hour = 3" }
    $consumer = Set-WmiInstance -Namespace root\subscription -Class CommandLineEventConsumer -Arguments @{
        Name = "VRTestConsumer"; CommandLineTemplate = "cmd.exe /c echo vrtest" }
    Set-WmiInstance -Namespace root\subscription -Class __FilterToConsumerBinding -Arguments @{ Filter = $filter; Consumer = $consumer } | Out-Null
}

Step "lateral movement patterns against localhost (service, WMI process, remote task)" {
    sc.exe \\localhost create VRTestRemoteSvc binPath= "C:\Windows\System32\cmd.exe /c echo vrtest-remote" | Out-Null
    Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "cmd.exe /c echo vrtest-wmi" } | Out-Null
    schtasks /create /s localhost /tn "VRTestRemoteTask" /tr "cmd.exe /c echo vrtest" /sc once /st 23:59 /f | Out-Null
}

Step "files: zone identifier (7-zip.org download), ADS, timestomp, recent lnk, recycle bin" {
    $dl = "$env:USERPROFILE\Downloads"; New-Item -ItemType Directory -Force $dl | Out-Null
    Copy-Item C:\Windows\System32\whoami.exe "$Root\vrtest_download.exe"
    Copy-Item C:\Windows\System32\whoami.exe "$dl\vrtest_download.exe"
    Set-Content "$dl\vrtest_download.exe" -Stream Zone.Identifier -Value "[ZoneTransfer]`r`nZoneId=3`r`nReferrerUrl=https://7-zip.org/`r`nHostUrl=https://7-zip.org/a/vrtest_download.exe"
    Set-Content "$Root\vrtest_download.exe" -Stream Zone.Identifier -Value "[ZoneTransfer]`r`nZoneId=3`r`nReferrerUrl=https://7-zip.org/`r`nHostUrl=https://7-zip.org/a/vrtest_download.exe"
    Set-Content "$Root\vrtest_ads.txt" "vrtest visible content"
    Set-Content "$Root\vrtest_ads.txt" -Stream "vrtest_hidden.exe" -Value ("MZ vrtest hidden stream " * 20)
    Copy-Item C:\Windows\System32\whoami.exe "$Root\vrtest_stomped.exe"
    $f = Get-Item "$Root\vrtest_stomped.exe"; $f.CreationTime = "2015-01-01 10:00"; $f.LastWriteTime = "2015-01-01 10:00"
    Set-Content "$Root\vrtest_doc.txt" "vrtest document"
    $s = (New-Object -ComObject WScript.Shell).CreateShortcut("$env:APPDATA\Microsoft\Windows\Recent\vrtest_doc.lnk")
    $s.TargetPath = "$Root\vrtest_doc.txt"; $s.Save()
    Set-Content "$Root\vrtest_deleted.txt" "vrtest deleted file"
    Add-Type -AssemblyName Microsoft.VisualBasic
    [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile("$Root\vrtest_deleted.txt", "OnlyErrorDialogs", "SendToRecycleBin")
}

Step "downloads: BITS job, certutil url cache, browser history (Edge/Chrome headless)" {
    bitsadmin /transfer vrtestjob /download /priority normal "https://example.org/?vrtest-bits" "$Root\vrtest_bits.html" | Out-Null
    certutil -urlcache -split -f "https://example.org/?vrtest-certutil" "$Root\vrtest_certutil.html" | Out-Null
    foreach ($b in @(
        @{ exe = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"; data = "$env:LOCALAPPDATA\Microsoft\Edge\User Data" },
        @{ exe = "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"; data = "$env:LOCALAPPDATA\Google\Chrome\User Data" })) {
        if (Test-Path $b.exe) {
            $p = Start-Process -PassThru $b.exe -ArgumentList "--headless=new", "--no-first-run", "--user-data-dir=`"$($b.data)`"", "--profile-directory=Default", "https://example.org/?vrtest-browser"
            Start-Sleep 20; Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
            Get-Process | Where-Object { $_.Path -eq $b.exe } | Stop-Process -Force -ErrorAction SilentlyContinue
        }
    }
}

Step "defender: EICAR detection (1116), exclusion (5007), then real-time off and EICAR kept for scans" {
    $eicar = 'X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*'
    Set-Content "$Root\eicar_detected.com" $eicar -NoNewline -ErrorAction SilentlyContinue
    Start-Sleep 10
    Add-MpPreference -ExclusionPath "$Root\excluded_vrtest" -ErrorAction SilentlyContinue
    Set-MpPreference -DisableRealtimeMonitoring $true -ErrorAction SilentlyContinue
    Set-Content "$Root\eicar.com" $eicar -NoNewline
}

Step "event log clearing (own log -> 104), shadow copy create + delete" {
    New-EventLog -LogName VRTestLog -Source vrtest -ErrorAction SilentlyContinue
    Write-EventLog -LogName VRTestLog -Source vrtest -EventId 1 -Message "vrtest event"
    Clear-EventLog -LogName VRTestLog
    Invoke-CimMethod -ClassName Win32_ShadowCopy -MethodName Create -Arguments @{ Volume = "C:\"; Context = "ClientAccessible" } | Out-Null
    vssadmin delete shadows /for=C: /quiet | Out-Null
}

Step "clipboard, synthetic UserAssist entry, explorer opens a document (jump list / recent docs)" {
    Set-Clipboard -Value "vrtest clipboard marker"
    # UserAssist value name is ROT13 of the path; data: count at offset 4, FILETIME at offset 60
    $rot = -join ("$Root\vrtest.exe".ToCharArray() | ForEach-Object {
        $c = [int]$_
        if ($c -ge 65 -and $c -le 90) { [char](65 + ($c - 65 + 13) % 26) } elseif ($c -ge 97 -and $c -le 122) { [char](97 + ($c - 97 + 13) % 26) } else { $_ } })
    $data = New-Object byte[] 72
    [BitConverter]::GetBytes([uint32]3).CopyTo($data, 4)
    [BitConverter]::GetBytes((Get-Date).ToFileTimeUtc()).CopyTo($data, 60)
    $k = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}\Count"
    New-Item -Force $k -ErrorAction SilentlyContinue | Out-Null
    New-ItemProperty -Force $k -Name $rot -PropertyType Binary -Value $data | Out-Null
    Start-Process explorer.exe "$Root\vrtest_doc.txt"; Start-Sleep 5
    Get-Process notepad -ErrorAction SilentlyContinue | Stop-Process -Force
}

Step "RDP to itself (127.0.0.2, user vrtest) - best effort, needs the runner desktop session" {
    Set-ItemProperty "HKLM:\System\CurrentControlSet\Control\Terminal Server" fDenyTSConnections 0
    Set-ItemProperty "HKLM:\System\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp" UserAuthentication 0
    Enable-NetFirewallRule -DisplayGroup "Remote Desktop" -ErrorAction SilentlyContinue
    cmdkey /generic:TERMSRV/127.0.0.2 /user:vrtest /pass:$Password | Out-Null
    $p = Start-Process -PassThru mstsc.exe "/v:127.0.0.2 /w:800 /h:600"
    Start-Sleep 60
    Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
    (quser 2>$null) -match "vrtest" | ForEach-Object { if ($_ -match "\s(\d+)\s") { logoff $Matches[1] } }
}

Step "marker process: YARA marker in memory, RWX region with suspended thread, mutex, named pipes" {
    $code = @'
using System; using System.Runtime.InteropServices; using System.Threading; using System.IO.Pipes;
public static class VrTest {
    [DllImport("kernel32")] static extern IntPtr VirtualAlloc(IntPtr a, UIntPtr s, uint t, uint p);
    [DllImport("kernel32")] static extern IntPtr CreateThread(IntPtr a, UIntPtr s, IntPtr start, IntPtr p, uint f, out uint id);
    public static string Marker;
    public static void Run() {
        Marker = string.Concat(System.Linq.Enumerable.Repeat("VRTEST_YARA_MARKER_7f3a", 8));
        IntPtr mem = VirtualAlloc(IntPtr.Zero, (UIntPtr)4096, 0x3000, 0x40);      // MEM_COMMIT|RESERVE, PAGE_EXECUTE_READWRITE
        byte[] code = new byte[] { 0x56, 0x52, 0x54, 0x45, 0x53, 0x54, 0xC3 };    // "VRTEST" + ret, never executed
        Marshal.Copy(code, 0, mem, code.Length);
        uint id; CreateThread(IntPtr.Zero, UIntPtr.Zero, mem, IntPtr.Zero, 0x4, out id); // CREATE_SUSPENDED
        Mutex m = new Mutex(false, "Global\\vrtest_mutex");
        foreach (string name in new[] { "csexecsvc_vrtest", "msagent_vrtest" }) {
            string n = name;
            new Thread(() => { while (true) { using (var s = new NamedPipeServerStream(n, PipeDirection.InOut, 1, PipeTransmissionMode.Byte, PipeOptions.Asynchronous)) { s.WaitForConnectionAsync().Wait(); } } }) { IsBackground = true }.Start();
        }
        Thread.Sleep(Timeout.Infinite);
    }
}
'@
    Set-Content "$Root\vrtest-proc.cs.txt" $code
    $ps = "try { Add-Type -TypeDefinition (Get-Content -Raw '$Root\vrtest-proc.cs.txt') -ReferencedAssemblies System.Core; [VrTest]::Run() } catch { `$_ | Out-File '$Root\vrtest-proc.err' } # vrtest-proc"
    $Manifest.values.marker_pid = Start-Detached "powershell.exe -NoProfile -WindowStyle Hidden -Command `"$ps`""
    Start-Sleep 10
}

Step "detection artifacts: LOLBin process, HTTP.sys listener, hijack env, ISE autosave, network provider, shim, cert, git config" {
    # LOLBins: long running powershell with -ExecutionPolicy Bypass (only sleeps)
    $Manifest.values.lolbin_pid = Start-Detached "powershell.exe -NoProfile -ExecutionPolicy Bypass -Command `"Start-Sleep 14400 # vrtestlolbin`""
    # HTTP.sys URL reservation by a PowerShell process (HttpSysListeners)
    $Manifest.values.httpsys_pid = Start-Detached "powershell.exe -NoProfile -Command `"`$l = [Net.HttpListener]::new(); `$l.Prefixes.Add('http://+:8089/vrtest/'); `$l.Start(); Start-Sleep 14400`""
    # HijackLibsEnv: process whose windir points somewhere else (process only sleeps). A launcher started by
    # WMI (outside the step) starts it with the changed environment: Win32_ProcessStartup.EnvironmentVariables
    # did not reach the process (CI run 49807590556).
    Set-Content "$Root\hijackenv.ps1" @'
# cmd.exe: runs with a minimal environment (PowerShell did not write the file without APPDATA etc.);
# it records the windir it sees and stays alive while ping runs (4 h, longer than the job timeout)
$psi = New-Object Diagnostics.ProcessStartInfo "cmd.exe", "/c echo %windir%>C:\vrtest\hijackenv.windir& ping -n 14400 127.0.0.1 >nul"
$psi.UseShellExecute = $false
$psi.CreateNoWindow = $true
# small environment: Velociraptor reads only ~10 KB of a process environment (Windows.Memory.ProcessInfo);
# with the runner's full environment windir would lie beyond that and never be seen
$psi.EnvironmentVariables.Clear()
foreach ($v in "SystemRoot", "ComSpec", "PATH", "TEMP", "TMP") {
    $psi.EnvironmentVariables[$v] = [Environment]::GetEnvironmentVariable($v)
}
$psi.EnvironmentVariables["windir"] = "C:\ProgramData\vrtest\Windows"
[Diagnostics.Process]::Start($psi).Id | Set-Content C:\vrtest\hijackenv.pid
'@
    Remove-Item "$Root\hijackenv.pid", "$Root\hijackenv.windir" -ErrorAction Ignore
    [void](Start-Detached "powershell.exe -NoProfile -ExecutionPolicy Bypass -File $Root\hijackenv.ps1")
    $deadline = (Get-Date).AddSeconds(30)
    while (-not (Test-Path "$Root\hijackenv.windir") -and (Get-Date) -lt $deadline) { Start-Sleep 1 }
    if (-not (Test-Path "$Root\hijackenv.pid")) { throw "hijack env launcher wrote no pid" }
    # the child reports the windir it sees: proves the changed environment reached the process
    $seen = if (Test-Path "$Root\hijackenv.windir") { (Get-Content "$Root\hijackenv.windir" | Select-Object -First 1) } else { "<none>" }
    if ($seen -ne "C:\ProgramData\vrtest\Windows") { throw "hijack env process sees windir=$seen" }
    $Manifest.values.hijackenv_pid = [int](Get-Content "$Root\hijackenv.pid" | Select-Object -First 1)
    # ISE autosave file containing a web request (DetectRaptor ISEAutoSave)
    $ise = "$env:LOCALAPPDATA\Microsoft_Corporation\Powershell_ISE.exe_StrongName_vrtest\3.0.0.0\AutoSaveFiles"
    New-Item -ItemType Directory -Force $ise | Out-Null
    Set-Content "$ise\1#Untitled1.ps1" "Invoke-WebRequest -Uri https://example.org/vrtest-ise -UseBasicParsing"
    # Network provider registered but NOT in ProviderOrder -> never loaded; dummy unsigned file
    New-Item -ItemType Directory -Force C:\ProgramData\vrtest | Out-Null
    [IO.File]::WriteAllBytes("C:\ProgramData\vrtest\vrtestnp.dll", [byte[]](0x4D, 0x5A) + (New-Object byte[] 510))
    $np = "HKLM:\SYSTEM\CurrentControlSet\Services\VRTestNP\NetworkProvider"
    New-Item -Force $np | Out-Null
    Set-ItemProperty $np ProviderPath "C:\ProgramData\vrtest\vrtestnp.dll"
    Set-ItemProperty $np Name "vrtest network provider"
    # Installed shim database entry without a real .sdb (AppcompatShims)
    $guid = "{0a1b2c3d-1111-2222-3333-444455556666}"
    $sdb = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\InstalledSDB\$guid"
    New-Item -Force $sdb | Out-Null
    Set-ItemProperty $sdb DatabasePath "C:\ProgramData\vrtest\vrtest.sdb"
    Set-ItemProperty $sdb DatabaseType 65536 -Type DWord
    Set-ItemProperty $sdb DatabaseDescription "vrtest shim"
    Set-ItemProperty $sdb DatabaseInstallTimeStamp ((Get-Date).ToFileTimeUtc()) -Type QWord
    $custom = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Custom\vrtest_shim.exe"
    New-Item -Force $custom | Out-Null
    New-ItemProperty -Force $custom -Name "$guid.sdb" -PropertyType QWord -Value 0 | Out-Null
    # Self-signed certificate in the machine Root store (CertificateAuthorities)
    $cert = New-SelfSignedCertificate -Subject "CN=vrtest Root CA" -CertStoreLocation Cert:\LocalMachine\My -KeyUsage CertSign -NotAfter (Get-Date).AddDays(30)
    $root = New-Object Security.Cryptography.X509Certificates.X509Store "Root", "LocalMachine"
    $root.Open("ReadWrite"); $root.Add($cert); $root.Close()
    # Git repository whose config runs a program from inside the repository (GitConfigExecution)
    $repo = "$env:USERPROFILE\vrtest-repo\.git"
    New-Item -ItemType Directory -Force "$repo\info" | Out-Null
    # LF like git itself writes it (Generic.Detection.GitConfigExecution does not parse CRLF config lines)
    [IO.File]::WriteAllText("$repo\config", "[core]`n`trepositoryformatversion = 0`n[filter `"vrtestltr`"]`n`tclean = .git/ltr`n")
    Set-Content "$repo\info\attributes" "* filter=vrtestltr"
    Set-Content "$repo\ltr" "echo vrtest"
}

Step "amcache / PCA refresh (compatibility appraiser), SRUM flush (restart DPS)" {
    schtasks /run /tn "\Microsoft\Windows\Application Experience\Microsoft Compatibility Appraiser" | Out-Null
    Start-Sleep 90
    Stop-Service DPS -Force -ErrorAction SilentlyContinue; Start-Service DPS -ErrorAction SilentlyContinue
}

Step "manifest values for the collection (driver SHA1 from Amcache for the LolDrivers IOC test)" {
    $Manifest.values.vrtest_exe_sha1 = (Get-FileHash -Algorithm SHA1 "$Root\vrtest.exe").Hash.ToLower()
    if ($Velociraptor -and (Test-Path $Velociraptor)) {
        $q = "SELECT * FROM Artifact.Windows.Forensics.Amcache(InventoryDriverBinary='Y', source='InventoryDriverBinary') WHERE SHA1 AND DriverName LIMIT 1"
        $row = & $Velociraptor query --format jsonl $q 2>$null | Select-Object -First 1 | ConvertFrom-Json
        if ($row) { $Manifest.values.driver_sha1 = "$($row.SHA1)".ToLower(); $Manifest.values.driver_name = Split-Path -Leaf "$($row.DriverName)" }
    }
}

Step "marker processes still running (vrtest-proc, LOLBin, HTTP.sys listener, hijack env)" {
    foreach ($k in "marker_pid", "lolbin_pid", "httpsys_pid", "hijackenv_pid") {
        $id = $Manifest.values[$k]
        if (-not $id -or -not (Get-Process -Id $id -ErrorAction SilentlyContinue)) {
            $err = if (Test-Path "$Root\vrtest-proc.err") { " / " + (Get-Content -Raw "$Root\vrtest-proc.err") } else { "" }
            throw "$k ($id) is not running$err"
        }
    }
}

Flush-Registry
Save-Manifest
Write-Host "seed done: $((@($Manifest.steps | Where-Object { $_.ok })).Count)/$($Manifest.steps.Count) steps ok, manifest $Root\seed_manifest.json"
# Failed steps are in the manifest and reported by the collect step. Without this the step would end with the
# exit code of the last native command (a best-effort schtasks /run returns 1 when the task is already running).
exit 0
