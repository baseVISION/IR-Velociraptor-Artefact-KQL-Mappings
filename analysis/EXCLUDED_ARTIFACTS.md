# Artifacts Excluded from the Supertimelines

`WindowsSupertimeline()` and `LinuxSupertimeline()` only contain rows at the time an event happened
(execution, logon, file write, install, ...). Tables whose rows only carry the collection time are left out,
except detections without an event time: those stay on the timeline at collection time, marked with
`(at collection)` in `Description` and `Details.TimeSource = "collection"`.

Table names are the current mapping tables (`mappings/*.kql`). Persistence state without an event time is in
`WindowsPersistenceOverview()` / `LinuxPersistenceOverview()` instead.

---

## Windows: snapshot artifacts (point-in-time system state)

| Table | Source File | What it captures |
|---|---|---|
| WindowsNetworkArpCache | Windows.Network.ArpCache.kql | ARP table: IP-to-MAC mappings |
| GenericNetworkInterfaceAddresses | Generic.Network.InterfaceAddresses.kql | Network interface IPs and aliases |
| WindowsNetworkListeningPorts | Windows.Network.ListeningPorts.kql | Processes bound to network ports |
| WindowsNetworkNetstat | Windows.Network.Netstat.kql | Active TCP/UDP connections (no socket time) |
| WindowsSysFirewallRules | Windows.Sys.FirewallRules.kql | Firewall rules and policy |
| WindowsSysInterfaces | Windows.Sys.Interfaces.kql | Network adapter properties |
| WindowsSystemLocalAdmins | Windows.System.LocalAdmins.kql | Local administrator group members (in WindowsPersistenceOverview) |
| WindowsSystemShares | Windows.System.Shares.kql | SMB network shares |
| WindowsSystemWMIProviders | Windows.System.WMIProviders.kql | Installed WMI providers (in WindowsPersistenceOverview) |
| WindowsPersistencePermanentWMIEvents | Windows.Persistence.PermanentWMIEvents.kql | WMI subscriptions, also from Windows.Packs.Persistence/WMI Event Filters (in WindowsPersistenceOverview; creation is in the Evtx leg via Sysmon 19-21 / WMI-Activity 5861) |
| WindowsSysinternalsAutoruns / WindowsSysinternalsAutorunsFiltered | Windows.Sysinternals.Autoruns.kql, Windows.Sysinternals.Autoruns.Filtered.kql | Autoruns entries: Timestamp is the collection time and EntryTime mostly the PE link time, not a persistence event (in WindowsPersistenceOverview) |
| WindowsDetectionLOLBins / WindowsDetectionImpersonation | Windows.Detection.LOLBins.kql, Windows.Detection.Impersonation.kql | Running-process snapshots without an event time |
| WindowsDetectionBinaryHunter | Windows.Detection.BinaryHunter.kql | Suspicious/unsigned binaries scan |
| WindowsDetectionMutantsHandles | Windows.Detection.Mutants.kql | Kernel mutex handles |
| WindowsDetectionMutantsObjectTree | Windows.Detection.Mutants.kql | Kernel object tree enumeration |
| WindowsForensicsPartitionTable | Windows.Forensics.PartitionTable.kql | Disk partition layout |
| WindowsForensicsUEFI | Windows.Forensics.UEFI.kql | UEFI firmware file inventory |

## Windows: collection / operational artifacts

| Table | Source File | What it captures |
|---|---|---|
| GenericCollectorsFileAllMatchesMetadata | Generic.Collectors.File.kql | File collection search glob matches |
| GenericCollectorsFileUploads | Generic.Collectors.File.kql | Uploaded file tracking metadata |
| WindowsEventLogsHayabusaUpload | Windows.EventLogs.Hayabusa.kql | Hayabusa rule archive upload |
| WindowsForensicsFilenameSearch | Windows.Forensics.FilenameSearch.kql | Filename keyword search results |
| WindowsTriageTargetsSearchGlobs | Windows.Triage.Targets.kql | Triage collection glob patterns |
| WindowsTriageTargetsUploads | Windows.Triage.Targets.kql | Triage uploaded files metadata |
| WindowsTriageTargetsAllMatchesMetadata | Windows.Triage.Targets.kql | Triage file match results |
| WindowsTriageTargetsPrefetchBinariesExecutables | Windows.Triage.Targets.kql | Triage prefetch binary analysis |

## Windows: excluded for timestamp reasons or redundancy

| Table | Reason | Notes |
|---|---|---|
| WindowsSystemPowershellPSReadline | File-level Mtime | All commands share one timestamp (history file Mtime). Suspicious lines are on the timeline via DetectRaptorWindowsDetectionPowershellPSReadline, labelled "history file mtime" |
| WindowsEventLogsRDPAuth | Redundant | Derived from the same EVTX records (4624/4625/4778/4779, TerminalServices 21-25) that the Evtx leg decodes |
| WindowsEventLogsScheduledTasks | Redundant | Derived from TaskScheduler/Security EVTX records already decoded in the Evtx leg (106/140/141/4698/4702) |
| WindowsCarvingUSN | Redundant | Carved USN records duplicate WindowsForensicsUsn; not collected by any hunt |
| WindowsSystemWMIQuery | Redundant | Win32_Process CreationDate duplicates WindowsSystemPslist CreateTime |
| WindowsSystemPowershellModuleAnalysisCache | File metadata | Module cache time, low value |
| WindowsAttackPrefetch | Redundant | Prefetch file Mtime; covered by the Prefetch legs |
| WindowsDetectionBinaryRename | Redundant | Renamed-binary file Mtime; DetectRaptorWindowsDetectionBinaryRename is on the timeline |
| WindowsNTFSADSHunter | File metadata | ADS host file times; Zone.Identifier downloads come via WindowsAnalysisEvidenceOfDownload / DetectRaptorWindowsDetectionZoneIdentifier |
| WindowsNTFSMFT | Redundant | Raw MFT; covered by WindowsTimelineMFT |
| WindowsRegistryHunterResults | Redundant | All ~700 Registry Hunter rules (key LastWrite); the event-timed rules are on the timeline via WindowsRegistryHunterExecution / Persistence / UserActivity / Devices |

## Windows: on the timeline with caveats

| Table | Caveat |
|---|---|
| WindowsRegistryAppCompatCache | Row time is the binary's LastModified time (not the execution time); EventType AppCompatCache |
| WindowsDetectionMalfind | Row time is the process start (lower bound of the injection time) |
| DetectRaptorWindowsDetectionYaraProcessWin | Process start time from WindowsSystemPslist (same host + PID) if collected, else collection time |
| DetectRaptorWindowsDetectionLolRMM (live), DetectRaptorWindowsDetectionHijackLibsMFT | Collection time (no event time in the output); marked "(at collection)" |
| WindowsForensicsJumpLists | Target file write time from the embedded LNK; the DestList access time is not in the upstream output |
| WindowsRegistryNTUser | High volume (every key write); filter with `filterEventType` |
| WindowsRegistryHunterExecution | Only rows with a time; AppCompatCache rows at the binary's LastModified; MuiCache / AppCompatFlags (no time) only in the table |
| WindowsRegistryHunterPersistence | Key LastWrite (registration or last change); RegistryAutostart entries with a trusted signature or COM classes under the Windows directory are noise |
| WindowsRegistryHunterUserActivity | MRU lists: only the newest entry has a time (key LastWrite); Office MRU rows have the exact open time |
| WindowsRegistryHunterDevices | One row per device time (first install, last connected, last removed, webcam/microphone use) in EventCategory Device |

---

## Linux: not on LinuxSupertimeline (collection-time state)

| Table | Reason |
|---|---|
| LinuxSysUsers, LinuxUsersRootUsers, LinuxSysGroups | Account snapshots (in LinuxPersistenceOverview) |
| LinuxSysServices, LinuxSysCrontabCronTabs, LinuxSshAuthorizedKeys, LinuxSysinternalsAutoruns | Persistence state without event time (in LinuxPersistenceOverview); cron scripts, timers, PAM, ld.so.preload and .bash_logout are on the timeline with their file Mtime |
| LinuxProcModules, LinuxMounts, LinuxProcArp, LinuxSshKnownHosts, LinuxSshPrivateKeys | Snapshots |
| LinuxDebianPackagesDebPackages, LinuxRHELPackages, LinuxSuSEPackages, LinuxDebianAptSources | No install time in the output (RPM install times come from BaseVISIONLinuxSysRpmPackages, snaps from LinuxDebianPackagesSnaps, apt transactions from LinuxSysAPTHistory) |
| LinuxApplicationsDockerInfo | Daemon state snapshot |
| LinuxDetectionAnomalousFiles | File list without file times |
| LinuxSysBashHistory lines without HISTTIMEFORMAT time | No per-line time (only lines with a `#<epoch>` time are on the timeline) |

## macOS

No macOS timeline or persistence overview: no hunt collects macOS artifacts.
