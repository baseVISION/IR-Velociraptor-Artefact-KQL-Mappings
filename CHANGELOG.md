# Changelog

Release notes per version. The release workflow publishes the section of the pushed tag as the GitHub release text
and attaches `Ingress_Setup_RawVelociraptorEvents.kql` and `all_mappings.kql`, so add a section
`## [vX.Y.Z] - YYYY-MM-DD` before tagging.

Each case gets a new ADX database: run `Ingress_Setup_RawVelociraptorEvents.kql` (raw table) and then
`all_mappings.kql` of the release in it. Breaking changes matter only for saved queries, workbooks and baseline rules
that use old table or column names.

Before tagging: the `kql-check` workflow is green on the commit, and
`helper_scripts/engagement_deploy_check.py --reset --yes --ref <commit>` passes against a lab database.

## [v1.2.0] - 2026-12-17

### Added
- **`Windows.Registry.Hunter` is mapped** (Results source). The ~700 rules of the artifact land in five tables:
  - `WindowsRegistryHunterResults`: every registry hit. `Rule` (rule name) and `Category` select a rule
    (`where Rule == "UserAssist"`); `User` / `UserSID` / `Hive`, `KeyPath`, the value as `Value`, and for rules that
    resolve a file `CommandLine`, `Exe`, `SHA256`, `MD5`, `Size`, `Signer` (certificate CN) and `Trusted`. The
    rule-specific data stays in `Details`.
  - `WindowsRegistryHunterExecution`: one row per program from UserAssist, BAM/DAM, RADAR, JumplistData,
    AppCompatCache, AppCompatFlags, MuiCache, RunMRU and CIDSizeMRU, with `ExecutionTime`, `NumberOfExecutions`
    and the MRU `Position`.
  - `WindowsRegistryHunterPersistence`: one row per autostart entry (ASEP, COM classes, Autoruns, Persistence and
    Services rules, one row per TaskCache action) with `EntryName`, `CommandLine`, `Exe`, hashes, signer,
    `ServiceName`, `StartMode`, `TaskName` and `CLSID`.
  - `WindowsRegistryHunterUserActivity`: one row per item a user searched, opened, typed or connected to
    (`Activity` = Search, OpenSaveDialog, RecentDocs, RecentFile, RDPConnection, TypedPath, TypedURL, OfficeFile, ...),
    with the exact open time of Office MRU entries and the username hint of RDP servers.
  - `WindowsRegistryHunterDevices`: USB and USB storage devices (one row per serial, with first install, last
    connected and last removed time), mounted devices and portable devices (drive letter, volume GUID, serial parsed
    from the device id, so the sources join on `Serial`) and webcam / microphone use per app.
- **`WindowsSupertimeline`:** the event-timed rows of the four typed Registry Hunter tables, and a new category
  `Device` (device first installed, connected, removed; webcam / microphone use). Autostart entries with a trusted
  signature and COM classes under the Windows directory are noise (`includeNoise=true` shows them).
- **`WindowsPersistenceOverview`:** Registry Hunter autostart entries (`RegistryAutostart`), services and TaskCache
  entries, with the existing suspicion flags.

### Changed
- Supertimeline deduplication: the same UserAssist, BAM, DAM or AppCompatCache entry (executable name in the same
  second), service, scheduled task or RecentDocs item reported by a dedicated artifact and by the Registry Hunter is
  one row; `AlsoSeenIn` names the other source.

## [v1.1.0] - 2026-12-16

No table or column changes: the `all_mappings.kql` of v1.0.0 and v1.1.0 create the same schema.

### Added
- **License:** MIT (`LICENSE`).
- **Test status per artifact** in `coverage/ARTIFACTS.md`: ✅ checked against a real collection, 🧪 synthetic
  fixture in the upstream output format only, ⚠️ not tested. The README shows a summary instead of the 975-line
  list. The status is updated automatically: after every `artifact-tests` run the real output of the Linux and Windows
  runners is checked against the mappings (`helper_scripts/ci_validate.py`); runs on `main` open a pull request that
  updates the status. A mapped field that the real output no longer has is reported as drift.

- **KQL check on every push and pull request** (workflow `kql-check`, also run before a release): all mapping and
  analysis files are checked offline with Microsoft's KQL parser in the order the case setup deploys them, so a syntax
  error, an unknown column or function, or an update policy whose query does not match its table fails the check
  before it reaches a case database.
- `helper_scripts/engagement_deploy_check.py` replays the case setup deploy against a lab database (fresh and redeploy).

### Changed
- **`all_mappings.kql` is no longer committed.** Take it from the release (attached to every release, as before), or
  build it locally with `helper_scripts/combine_mappings.sh`.
- `combine_mappings.sh` sorts mapping files in byte order (`LC_ALL=C`), so a local build of `all_mappings.kql` is
  identical to the release asset.
- `Windows.Registry.Hunter` is listed as deferred in `coverage/deferred_mappings.md` (output layout not stable yet).

## [v1.0.0] - 2026-12-16

First tagged release. Compared with the last published state of `main` (commit e3d2f13).

### Added
- **Coverage of almost every artifact the hunts and the Velociraptor 0.77.4 release can produce.**
  `coverage/artifact_inventory.tsv` lists 836 known artifacts: 618 mapped, 200 out of scope (server administration,
  artifacts without analysable rows) and 18 deferred, each with a reason. Coverage is checked per artifact source,
  so a source that no table receives is reported. New mappings cover the Velociraptor built-in client and event
  artifacts (Windows, Linux, macOS), the Artifact Exchange artifacts used by the hunts and others with analysable
  rows, DetectRaptor, SQLiteHunter, Sigma, collector, remediation, malware config carving and memory detection
  artifacts: 853 tables in 610 mapping files.
- **Client event (monitoring) tables**, e.g. `Windows.Detection.PsexecService`, `Windows.Events.ServiceCreation`,
  `Linux.Events.*`, ETW and Sigma event artifacts. They receive data from `BaseVISION.ADX.Flows.Upload` v1.12.0
  (IR-Velociraptor-Artefacts), which now uploads monitoring rows as they arrive.
- **Deletion audit trail:** `Server.Utils.DeleteFlow`, `Server.Utils.DeleteClient` and `Admin.Client.Uninstall`.
- **`LinuxSupertimeline`** with the same output schema and parameters as `WindowsSupertimeline`, so both can be
  unioned: processes, logins (wtmp, SSH, carved SSH logs), systemd journal, shell history, persistence file changes
  (cron, systemd timers, PAM, ld.so.preload, .bash_logout), SUID/immutable files, package installs, recently used
  files and detections. The journal gets typed one-line descriptions (OpenSSH, sudo, su, pkexec, PAM, account and
  group changes, sessions, systemd units, kernel USB/modules/segfaults/firewall, cron, packages, audit). Noise such
  as PAM session bookkeeping, stock systemd units (by full name), kernel threads, process exits, bulk package runs
  without a requesting user (OS install, unattended upgrades) and the distribution's own SUID binaries is hidden unless
  `includeNoise=true`. Unknown journal identifiers, apt runs requested by a user and other SUID binaries are never
  noise. OpenSSH 9.8+ journal lines (`sshd-session`) are typed like `sshd`. On the Ubuntu lab container (three
  collections) the default view has 123 of 439 rows.
- **`LinuxPersistenceOverview`**: Linux persistence snapshot (cron, systemd services and timers, PAM, SSH
  authorized keys, .bash_logout, ld.so.preload, kernel modules, SUID/immutable files, users and privileged groups) in one view.
- **`WindowsSupertimeline` rework** (79 legs): every leg uses the time the event happened; typed one-line
  descriptions `[Source] Action | Target | Key detail` for the forensic event IDs (logons with decoded logon type and
  NTSTATUS, Kerberos/NTLM, account and group changes, services and tasks, log clearing, PowerShell, Defender incl.
  Controlled Folder Access / Network Protection, RDP/WinRM/OpenSSH, BITS, firewall, USB); `IsNoise` with
  `includeNoise`; `Hash` as `ALGO:lowerhex`. On a lab host with a full event log collection the default view has
  110k rows instead of 773k (197 MB instead of 1.25 GB).
- **Deduplication** (`SupertimelineDedup`, `analysis/Supertimeline.Common.kql`, `deduplicate=true`): an event
  reported more than once is one row and `AlsoSeenIn` lists the other artifacts: repeated collections, Prefetch
  variants, Amcache variants, SAM and AllUsers account times, and the same SSH login from auth.log, carved logs
  and the journal.
- **Tests:** `helper_scripts/test_mappings.py` checks every mapping against anonymised fixture rows in a lab
  database (routed, no unexpectedly empty column, event time parsed); `check_fixtures.py` and `coverage_check.py`
  run offline; the manual `artifact-tests` workflow seeds harmless traces on a throw-away Linux or Windows runner,
  collects with the latest Velociraptor release and compares the output schema. Artifacts checked against a real
  collection are listed in `coverage/validated_artifacts.txt`; the README marks the others.

### Changed
- **Update policies are non-transactional** in every mapping. Before, one failing routing function rejected the
  whole ingestion batch of `RawVelociraptorEvents`, so rows of other artifacts were lost.
- **Secret values are mapped into typed columns** (e.g. BitLocker recovery passwords, WinSCP/MobaXterm/ScreenConnect
  credentials, browser cookies, SAM hashes) instead of staying in `RawData` only. Treat case databases accordingly.
- **Event times:** epoch numbers, WMI/CIM dates, syslog dates without year and zeroed FILETIMEs (1601/0001) are
  parsed or treated as missing instead of producing wrong or empty times.
- README: the artifact list is generated from the mappings (`helper_scripts/readme_artifacts.py --write`);
  `ApplyTimelineBaseline` documentation matches `cmd/baseline-gen` (rules compiled into the function).
- `cmd/baseline-gen`: Go 1.27.5; build it from source (`go build -trimpath -o baseline-gen .`).

### Breaking
- **Column names are harmonised** across tables: `User` (was `Username`/`UserName`/`Name`), `OSPath` (was
  `FullPath`/`Path`), `Size` (was `FileSize`), `ProcessName`/`FileName` (was `Name`), `LocalAddress`/`LocalPort`/
  `RemoteAddress`/`RemotePort` (was `Laddr`/`Raddr`), `SHA256`/`SHA1`/`MD5` (was `Sha256`/`Md5`/`Hash*`), `Upload`
  (dynamic, was separate `Upload*` columns), and upper-case acronyms (`UserSID`, `URL`, `ID`). Some columns changed
  type (`Pid`/`Ppid` → long, flags → bool, dates → datetime). 161 of the 199 previously published tables are
  affected; `coverage/schema_changes_v1.0.0.md` lists every table with old and new columns.
- **`Timestamp` is the event time** in more tables, e.g. logon sessions (session start), services (created), shares
  and LolRMM (install date), Pslist (process start), netstat (socket creation), startup items, binary hunter/rename
  (file birth time), clipboard and SRUM. Autoruns rows now carry the collection time (the per-entry `Time` field was
  not an event time). Queries that filter these tables on `Timestamp` return different rows; the full list
  (115 tables, old and new expression) is in `coverage/schema_changes_v1.0.0.md`.
- **Merged tables:** `WindowsPacksLateralMovementAlternateLogon` → `WindowsEventLogsAlternateLogon`,
  `WindowsPacksPersistenceStartupItems` → `WindowsSysStartupItems`, `WindowsPacksPersistenceWMIEventFilters` →
  `WindowsPersistencePermanentWMIEvents`, `WindowsCollectorsFile*` → `GenericCollectorsFile*`,
  `WindowsNetworkInterfaceAddresses` → `GenericNetworkInterfaceAddresses`, `ServerImportArtifactExchange` →
  `ServerImportArtifactBundle`, `WindowsRegistrySysinternalsEulacheckRegistryAPI` →
  `WindowsRegistrySysinternalsEulacheck`.
- Baseline rules (`ApplyTimelineBaseline`) that match on `Description` text, old EventTypes or old column names must
  be checked against the new output.

## Before v1.0.0

Development history before the first tagged release, summarised by milestone.

- **January 2026: ingestion model.** One raw table `RawVelociraptorEvents` receives all uploaded
  Velociraptor rows (artifact name, client, flow, org, hostname, timestamp, full row as `RawData`).
  For each artifact source a typed table, a routing function and an update policy copy the rows into
  that table as they arrive, plus a backfill command for data that was ingested before. Mappings
  moved to one file per artifact under `mappings/`; a script combines them into `all_mappings.kql`,
  which is run once against a case database. By the end of January about 110 artifact files were
  mapped, with a helper that compares mapped columns against sample data.
- **March 2026: event time in `Timestamp`.** In about 35 mappings `Timestamp` held the ingestion
  time; it now holds the forensic event time of the row (e.g. `TimeCreated` for event logs, file
  modification, login or download times). Time filters on `Timestamp` therefore return the events
  of that period, not the upload time. Columns of `Windows.Timeline.MFT` and `Windows.EventLogs.Evtx` were
  reordered with the triage-relevant fields first. New mappings for Hayabusa rules, filename search,
  file collectors, partition table, UEFI, `Generic.Client.VQL` and Prefetch.
- **March 2026: DetectRaptor.** First mappings for the DetectRaptor Windows detection artifacts.
- **March 2026: analysis functions.** `WindowsSupertimeline(startTime, endTime, ...)` unions the
  Windows artifact tables into one timeline schema with `EventCategory` / `EventType` (execution,
  file system, event logs, detections, persistence, authentication, network, user activity) and can
  filter by host, org, category, type, user and description. `WindowsPersistenceOverview` combines
  Autoruns, scheduled tasks, startup items, WMI subscriptions and providers, local accounts and local
  administrators of a host in one view.
- **March to April 2026: baseline suppression.** `cmd/baseline-gen` (Go) turns a CSV of rules into a
  KQL function (`ApplyTimelineBaseline`, or `ApplyPersistenceBaseline` with `-scope` / `-fn`) that
  adds an `IsBaseline` column, so known-good noise can be hidden with
  `| invoke ApplyTimelineBaseline() | where not(IsBaseline)` without deleting rows. Each rule has up
  to three conditions (column, operator, value). A deploy script resets and redeploys all mappings in
  a development database. `ADX_Ingestion_Performance.md` documents streaming ingestion, a shorter
  batching window and higher query result limits for large supertimelines.
- **July 2026: corrections and more supertimeline sources.** `Windows.System.Amcache` mappings were
  replaced by `Windows.Forensics.Amcache` (the actual upstream artifact name; the old tables stayed
  empty), with new `InventoryDriverBinary` and `InventoryDevicePnp` tables. The base table of
  `Windows.Network.NetstatEnriched` was removed because the artifact only emits the `/Netstat`
  source. New mappings for local users, services, logon sessions, Sysinternals EULA check, scheduled
  task analysis and permanent WMI events. The supertimeline gained BAM, timestomp detection, logon
  sessions, JumpLists, NTUser and LolDrivers sources, and its hostname and description filters were
  fixed. `baseline-gen` no longer trims whitespace in rule values.
- **December 2026: Linux.** Mappings for the artifacts of the Linux hunts (RPM and Debian packages,
  apt sources, SSH authorized keys and known hosts, SSH logins with the missing year added to
  classic syslog times, DetectRaptor process and webshell YARA scans). Fixed empty `Timestamp` in
  `Linux.Sys.Pslist` (field renamed in Velociraptor 0.77) and `Linux.Forensics.Journal`.
- **December 2026: tests.** `helper_scripts/test_mappings.py` deploys mappings to an ADX database,
  backfills them and checks them against anonymised fixture rows; a fixture whose mapped `Timestamp`
  equals the collection time fails unless it is marked as having no event time. Artifact tests seed
  harmless traces on a throw-away Linux or Windows machine, collect the artifacts offline with
  Velociraptor and compare the output schema with a baseline (manual GitHub workflow with a lint
  step). `check_fixtures.py` checks mappings and fixtures offline without ADX.
- **December 2026: broad coverage.** Mappings for the remaining Velociraptor 0.77.4 built-in client
  and event artifacts (Windows, Linux, macOS), the Artifact Exchange artifacts that emit analysable
  rows, DetectRaptor, SQLiteHunter and Sigma artifacts, and collector, remediation, malware config
  carving and memory detection artifacts (about 610 mapping files in total). `Timestamp` is the event
  time wherever the artifact has one. New update policies are non-transactional, so a failing
  mapping no longer rolls back the ingestion into `RawVelociraptorEvents`. `coverage/` lists every
  known artifact as mapped, deferred or out of scope. `make_adx_update.py` builds KQL update scripts
  for existing databases, `lab_deploy.py` deploys single mapping files to a lab database.
