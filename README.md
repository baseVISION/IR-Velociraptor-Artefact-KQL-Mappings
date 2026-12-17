# Velociraptor Artefact KQL Mappings

KQL mappings for parsing Velociraptor forensic artifacts into Azure Data Explorer tables. Automatically routes per artifacts from raw ingestion to structured tables.

> **Disclaimer:** This project is a work in progress and covers a subset of available Velociraptor artifacts. Mappings are provided as-is and may contain errors. Always validate against your data before production use.


## Structure

- **`Ingress_Setup_RawVelociraptorEvents.kql`** - Creates the raw ingestion table (one-time setup)
- **`all_mappings.kql`** - All mappings and analysis functions in one file: attached to every [release](../../releases); build it locally with `helper_scripts/combine_mappings.sh` (not committed)
- **`mappings/`** - Individual KQL files per artifact (table + routing function + update policy)
- **`helper_scripts/combine_mappings.sh`** - Merges all mappings into deployment file
- **`.github/.copilot-instructions.md`** - Development guidelines for creating new mappings

## Current Parsed Artifacts

Coverage of all built-in, Artifact Exchange, DetectRaptor, SQLiteHunter and Sigma artifacts: [`coverage/artifact_inventory.tsv`](coverage/artifact_inventory.tsv); artifacts that are not mapped and why: [`coverage/deferred_mappings.md`](coverage/deferred_mappings.md); rules for new mappings: [`coverage/mapping_conventions.md`](coverage/mapping_conventions.md).

<!-- artifact-status:begin -->
976 mapped artifacts. Status per artifact: [`coverage/ARTIFACTS.md`](coverage/ARTIFACTS.md).

| Status | Artifacts |
|---|---|
| ✅ checked against a real collection (CI run or lab) | 212 |
| 🧪 synthetic fixture in the upstream output format only | 755 |
| ⚠️ not tested | 9 |
<!-- artifact-status:end -->

## Quick Start

1. **One-time setup:** Execute `Ingress_Setup_RawVelociraptorEvents.kql` against your Azure Data Explorer cluster
2. **Deploy mappings:** Execute `all_mappings.kql` of the latest [release](../../releases) against your cluster
3. **Ingest data:** Send Velociraptor output to `RawVelociraptorEvents` table
4. **Query:** Data automatically routes to artifact-specific tables (e.g., `WindowsForensicsPrefetch`, `LinuxSysPslist`)

> **Releases and upgrades:** the mappings are meant to be deployed into a fresh database (we use one database per case).
> Migration of an existing database between releases is **not officially supported**: table names, column names,
> column types and column order may change from one release to the next. `helper_scripts/make_adx_update.py` is a
> best-effort helper for additive changes only; for anything else deploy the new release into a new database and
> re-ingest (or re-route the data from `RawVelociraptorEvents`).

## Performance Tuning

### Ingestion Latency

See [`ADX_Ingestion_Performance.md`](ADX_Ingestion_Performance.md) for streaming ingestion and batching policy commands.

### Query Result Limits

ADX default limits (500k rows / 64 MB) will truncate large supertimeline queries. Apply once per cluster:

```kql
.alter-merge workload_group default '{"RequestLimitsPolicy":{"MaxResultBytes":{"IsRelaxable":true,"Value":2073741824},"MaxResultRecords":{"IsRelaxable":true,"Value":2000000}}}'
```

This sets a 2 million row cap and a 2 GB byte cap. `IsRelaxable: true` means individual queries can still override downward.

## Development Workflow

**Creating/updating mappings:**

1. Generate sample data: Run `helper_scripts/generate_sample_data.kql` in ADX, save output as `samples.txt`
2. Create mapping in `mappings/` directory (see `.github/.copilot-instructions.md` for patterns)
3. Validate: `python3 helper_scripts/check_missing_fields.py`
4. Build: `./helper_scripts/combine_mappings.sh` (writes `all_mappings.kql` locally; it is not committed, the release workflow builds the published one)
5. Deploy: Execute the built `all_mappings.kql` against a lab cluster

## Helper Scripts

**`check_missing_fields.py`** - Tries to validates field completeness by comparing sample data against KQL mappings using heuristics. 

```bash
python3 helper_scripts/check_missing_fields.py
# Custom paths: python3 helper_scripts/check_missing_fields.py --samples data/samples.txt --mappings custom_mappings/
```

Reports missing/obsolete fields. Expected optional fields (auto-ignored): `timestamp`, `Upload.*`, dynamic parent fields (`EventData.*`, `System.*`)

**`generate_sample_data.kql`** - ADX query to extract sample Velociraptor events for validation

Run in Azure Data Explorer, adjust time filter (default: `ago(1h)`), save output as `samples.txt`

**`combine_mappings.sh`** - Merges all `mappings/*.kql` and `analysis/**/*.kql` files into `all_mappings.kql` for deployment

```bash
# Default: includes all mappings + all analysis files (including analysis/generated/)
./helper_scripts/combine_mappings.sh

# Exclude a subdirectory (repeatable)
./helper_scripts/combine_mappings.sh --exclude-dir analysis/generated

# Custom mappings directory
./helper_scripts/combine_mappings.sh --dir custom_mappings/

# List all artifact names found in mappings/ (requires //ARTIFACT: header in each file)
./helper_scripts/combine_mappings.sh --list-artifacts
```

**Flags:**

| Flag | Argument | Description |
|---|---|---|
| `-d`, `--dir` | `DIR` | Source directory for artifact mappings (default: `mappings/`) |
| `--exclude-dir` | `DIR` | Exclude a directory from processing; repeatable. Path relative to repo root (e.g. `analysis/generated`) |
| `--list-artifacts` | — | Print `//ARTIFACT:` names from `mappings/` and exit. Does not scan `analysis/`. |
| `-h`, `--help` | — | Print usage and exit |

**Notes:**
- `analysis/` is scanned **recursively** (includes subdirectories such as `analysis/generated/`). Use `--exclude-dir analysis/generated` to omit generated files.
- `mappings/` is scanned **non-recursively** (flat directory only).
- The output `all_mappings.kql` is always overwritten on each run.
- `--list-artifacts` does not apply `--exclude-dir` filtering (safe: `mappings/` has no subdirectories).

**`tools/kql_check`** - Offline check of every committed `.kql` file with Microsoft's KQL parser (`Microsoft.Azure.Kusto.Language`, .NET 11), in the order the engagement deploy runs them (ingress table, `mappings/`, `analysis/`, one file at a time). Reports syntax errors, unknown commands, functions, tables and columns, functions that use something created only later, and update policies whose query does not return the target table's columns. Runs on every push and pull request (workflow `kql-check`) and before every release.

```bash
dotnet run --project tools/kql_check -c Release -- .
dotnet run --project tools/kql_check -c Release -- tools/kql_check/selftest --selftest   # known errors must be found
```

**`engagement_deploy_check.py`** - Replays the engagement deploy against a lab database: the committed files of a git ref, in the same order and form as the case setup script (one `.execute database script with (continueOnErrors=true)` per file, "already exists" counts as success), on an empty database and then a second time as a redeploy. Run it before every release.

```bash
python3 helper_scripts/engagement_deploy_check.py --database <lab db> --reset --yes --ref main
```

**`ci_validate.py`** - Checks the real output of an `artifact-tests` workflow run against the mappings: a source is validated when the run collected rows for it and every key a mapping reads exists in the real output. Results go to `coverage/validated_ci.json`; mapped keys missing from the real output are reported as drift and remove an earlier validation. Keys that upstream emits only with some parameters are listed in `coverage/optional_fields.tsv`. The workflow runs it after every test run and opens a pull request with the new status; to run it locally on a downloaded run:

```bash
gh run download <run id> -D ci_run
python3 helper_scripts/ci_validate.py --run <run id> --velociraptor v0.77.4 \
  --report-dir ci_run/artifact-test-linux --os linux --report-dir ci_run/artifact-test-windows --os windows
python3 helper_scripts/readme_artifacts.py --write
```

**`readme_artifacts.py`** - Writes the status of every mapped artifact to `coverage/ARTIFACTS.md` (✅ real collection, 🧪 synthetic fixture only, ⚠️ not tested) and the summary table of this README.

```bash
python3 helper_scripts/readme_artifacts.py --write
```

**`coverage_check.py`** - Checks `coverage/artifact_inventory.tsv` against `mappings/`: every artifact mapped, deferred or out of scope, and every source of a mapped multi-source artifact routed (or listed in the `unrouted_sources` column with a reason).

## Analysis Functions

Pre-built KQL functions for cross-artifact analysis. Located in `analysis/`. Deployed as part of `all_mappings.kql`.

### `WindowsSupertimeline` — `analysis/Windows.Supertimeline.Timeline.kql`

Unions the event-timed Windows tables (83 legs: execution, logons, event logs, file system, persistence changes, user activity, devices, browser, detections) into one chronological timeline. Every leg uses the time the event happened; detections without an event time are marked `(at collection)`. Prefetch gives one row per run time, LNK files a created and a modified row, Timestomp hits sit at the `$FN` time. Registry Hunter rows come from its typed tables (execution, persistence, user activity, devices); MRU lists contribute only the entry whose time is known. `Hash` is `ALGO:lowerhex`.

```kusto
WindowsSupertimeline(ago(7d), now())
WindowsSupertimeline(ago(7d), now(), targetHostname="DESKTOP-ABC")
WindowsSupertimeline(ago(7d), now(), filterEventCategory="Execution,Persistence")
WindowsSupertimeline(ago(7d), now(), filterUser="admin", filterDescription="mimikatz")
WindowsSupertimeline(ago(7d), now(), targetHostname="DESKTOP-ABC", includeNoise=true)
```

Parameters: `startTime`, `endTime`, `targetHostname` (exact host name), `targetOrg`, `filterEventCategory`, `filterEventType`, `filterPath`, `filterUser`, `filterDescription`, `filterHash`, `includeNoise` (default `false`), `deduplicate` (default `true`)

Built to be skimmed: columns read left to right (`EventTime`, `Hostname`, `EventCategory`, `EventType`, `User`, `Description`, `Path`, `Hash`, `SourceArtifact`, `AlsoSeenIn`, `IsNoise`, `Details`, ...), one-line descriptions of at most 300 characters, and the full parsed values in `Details`.

- **Noise:** high-volume events with little IR value are hidden by default. Examples: Sysmon process end and signed image loads, privilege use by Windows binaries, Credential Manager reads, service logons, Defender signature updates, System and Application providers outside an allowlist (SCM, EventLog, Winlogon, Kernel-Power 41, app crashes, MSI installs, SQL logons, RMM tools, ...), and channels such as Store or AppReadiness. The list is in the function header. Security-relevant variants stay: lsass access, autostart registry writes, DCSync/LAPS directory access, Defender exclusions, firewall disabled, USB storage. `includeNoise=true` shows everything, and `IsNoise` marks the rows that would be hidden. The full event stays in `WindowsEventLogsEvtx`; pivot on `Details.RecordID` and `Details.EvtxFile`.
- **Descriptions:** one line in the form `[Source] Action | Target | Key detail`. The common forensic event IDs have their own description: logons with decoded logon type and NTSTATUS (`0xc000006a (wrong password)`), Kerberos/NTLM, account and group changes, scheduled tasks and services, log clearing, time changes, AD/ADCS changes, PowerShell 400/800/4103/4104, Defender detections and config changes, RDP/WinRM/OpenSSH, BITS, firewall rules, USB storage, Run key execution, Sysmon. The function header lists all of them. Other events show the channel, provider, event ID and the first line of the message.
- **Deduplication:** an event reported more than once appears as one row. This covers repeated collections and overlapping artifacts such as Prefetch / Timeline.Prefetch / Prefetch.Improved, Amcache variants, SAM and AllUsers account times, SSH log plus carved SSH log, and the dedicated registry artifacts (UserAssist, BAM, AppCompatCache, services, scheduled tasks, RecentDocs) plus the Registry Hunter. `AlsoSeenIn` lists the other artifacts. `SupertimelineDedup` is in `analysis/Supertimeline.Common.kql`.
- **Size:** on a lab host with a full event log collection, the default view has 110k rows instead of 773k, and 197 MB instead of 1.25 GB. This keeps `stored_query_result` per host practical.

Companion: `WindowsSupertimelineSchema()` — lists all EventCategory/EventType/SourceTable combinations.

### `WindowsPersistenceOverview` — `analysis/Windows.Persistence.Overview.kql`

Unions all persistence snapshot tables into a normalized view with automated suspicion flagging.

Sources (`PersistenceType`): Autoruns categories, ScheduledTask (task XML and TaskCache), Service, StartupItem, WMISubscription, WMIProvider, IFEODebugger, AppCompatShim, BITSJob, NetshHelper, RegistryAutostart (Registry Hunter; its services and TaskCache rows are Service / ScheduledTask), COMAutoApproval, NetworkProvider, BrowserExtension, PowerShellProfile, VSCodeTask, Wow64Cpu, SSHAuthorizedKey, Driver, Bootloader, LocalAccount, UserProfile, HiddenUser, PrivilegedADUser, LocalAdmin

`latestCollectionOnly` (default `true`): only the latest collection per host and source; `FirstSeen` = first ingestion of the same entry.

```kusto
WindowsPersistenceOverview("DESKTOP-ABC")
WindowsPersistenceOverview("DESKTOP-ABC", filterType="ScheduledTask")
WindowsPersistenceOverview("DESKTOP-ABC", filterType="LocalAccount,LocalAdmin")
WindowsPersistenceOverview("DESKTOP-ABC", latestCollectionOnly=false)
```

Suspicion flags (in the `Suspicious` column): `Unsigned`, `UntrustedBinary`, `NoMetadata`, `SuspiciousPath`, `EncodedCommand`, `LOLBin`, `WMISubscription`, `NonStandardTask`, `HiddenTask`, `ServiceFailureCommand`, `ElevatedUserPath`, `NeverLoggedIn`, `HiddenAccount`, `DisabledWithHash`, `DetectRaptorHit`

Companion: `WindowsPersistenceOverviewSchema()` — lists all PersistenceType values and their source tables.

### `LinuxSupertimeline` — `analysis/Linux.Supertimeline.Timeline.kql`

Same output schema and parameters as `WindowsSupertimeline`, so both can be unioned for mixed environments. 26 legs: process executions, logins (wtmp, SSH, carved SSH logs), journal, shell history, persistence file changes (cron, systemd timers, PAM, ld.so.preload, .bash_logout), SUID/immutable files, package installs, recently used files, detections.

```kusto
LinuxSupertimeline(ago(7d), now(), targetHostname="linuxtest01")
union WindowsSupertimeline(ago(1d), now()), LinuxSupertimeline(ago(1d), now()) | order by EventTime asc
```

Built like the Windows timeline:

- **Noise:** hidden by default (`includeNoise=true` shows it, `IsNoise` marks it): PAM session open/close and SSH disconnects in the journal, distro cron jobs and stock systemd units (matched by their full name, so a planted `systemd-<something>.service` stays visible), kernel threads, process exit rows, bulk package runs without a requesting user (50 or more distinct packages of one host within 10 minutes, e.g. the OS install or unattended upgrades; repeated collections of a host count once), and the distribution's own SUID binaries (passwd, su, sudo, mount, ...) under `/usr/` that are older than the host's first package transaction. SSH logins, sudo/su commands, account changes, USB devices, apt runs requested by a user, other SUID binaries and unknown journal identifiers are never noise.
- **Descriptions:** `[Source] Action | Target | Key detail`. The journal gets typed descriptions for OpenSSH (`sshd`, and `sshd-session` / `sshd-auth` of OpenSSH 9.8+), sudo, su, pkexec, PAM, account and group changes, logind sessions, systemd units, kernel (USB, unsigned modules, segfaults, firewall), cron, packages, containerd and audit; other lines show the identifier and the first message line.
- **Deduplication:** the same SSH login from auth.log, carved SSH logs and the journal is one row (`AlsoSeenIn`), matched on user, source IP, result and second.
- **Size:** on the Ubuntu 24.04 lab container (three collections) the default view has 123 of 439 rows.
- **Not on the timeline** (no event time in the collected data): authorized/private SSH keys and anomalous files (the upstream artifacts drop the file times), users, groups, services, Docker info. `LinuxPersistenceOverview` shows them.

Companion: `LinuxSupertimelineSchema()`.

### `LinuxPersistenceOverview` — `analysis/Linux.Persistence.Overview.kql`

Same output schema and parameters as `WindowsPersistenceOverview`. Sources: Autoruns for Linux, CronTab/CronScript, Service, SystemdTimer, PAM, LdPreload, SSHAuthorizedKey, BashLogout, LocalAccount, PrivilegedGroup (root, sudo, wheel, adm, docker, lxd, disk, shadow), KernelModule, SUIDFile, ImmutableFile.

Suspicion flags: `SuspiciousPath`, `DownloadCradle`, `LdPreload`, `PAMBackdoor`, `PrivilegedGroupMember`, `SSHForcedCommand`, `UnusualSUID`, `BashLogout`

```kusto
LinuxPersistenceOverview("linuxtest01")
LinuxPersistenceOverview("linuxtest01", filterType="CronTab,Service,SystemdTimer")
```

Companion: `LinuxPersistenceOverviewSchema()`.

### `ApplyTimelineBaseline` / `ApplyPersistenceBaseline` — generated by `cmd/baseline-gen`

Suppress known-good events (environment baselines) in `WindowsSupertimeline` and `WindowsPersistenceOverview` results. `cmd/baseline-gen` reads a rule CSV and generates a KQL function that compiles every rule inline and adds an `IsBaseline` column. The rule sets themselves are environment-specific and not part of this repo; `cmd/baseline-gen/examples/` has example CSVs and `cmd/baseline-gen/README.md` the CSV schema.

```sh
cd cmd/baseline-gen
go build -trimpath -o baseline-gen .
./baseline-gen -in rules_supertimeline.csv -out Windows.Supertimeline.Baseline.kql
./baseline-gen -in rules_persistence.csv -scope PersistenceOverview -fn ApplyPersistenceBaseline -out Windows.Persistence.Baseline.kql
```

```kusto
// Materialise once, then apply the baseline cheaply on the cached result
.set stored_query_result Timeline_Host1 with (expiresAfter=7d) <|
    WindowsSupertimeline(ago(7d), now(), targetHostname="HOST1")

stored_query_result("Timeline_Host1") | invoke ApplyTimelineBaseline() | where not(IsBaseline)
```

Writing rules: `TestBaselineRule()` in `analysis/Windows.Supertimeline.RuleHelpers.kql` previews which rows of a stored result one condition would hide; the file header describes the workflow.

### Materialising a session result (`stored_query_result`)

Run the expensive union once and query the cached result cheaply. Default expiry is 24h; use `expiresAfter` to extend up to 7 days.

```kusto
// Materialise — run once at start of investigation session (expires after 7 days)
.set stored_query_result Timeline_ComputerXY <|
    WindowsSupertimeline(datetime(2026-03-20), datetime(2026-03-26), targetHostname="ComputerXY")

// Query the cache (no table scans)
stored_query_result("Timeline_ComputerXY")
| where EventCategory == "Execution"
| order by EventTime asc

// List all stored results in the database
.show stored_query_results

// Drop when done
.drop stored_query_result Timeline_ComputerXY
```

Optional — add `distributed=true` for large results:
```kusto
.set stored_query_result Timeline_ComputerXY with (expiresAfter=7d, distributed=true) <|
    WindowsSupertimeline(...)
```

## License

MIT, see [`LICENSE`](LICENSE). The mappings are KQL queries over the output of Velociraptor artifacts; Velociraptor
itself and the artifact definitions keep their own licenses (Velociraptor: AGPL-3.0).
