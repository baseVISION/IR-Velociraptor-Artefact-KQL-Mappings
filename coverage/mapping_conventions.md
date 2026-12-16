# Mapping conventions

Rules for every file in `mappings/` and `tests/fixtures/` (used by people and by agents writing mappings).

Every Velociraptor result row lands in ADX table `RawVelociraptorEvents`
(IngestionTime, Artifact, ClientId, FlowId, Organization, Hostname, Timestamp, RawData:dynamic).
`Artifact` is "Name" or "Name/SourceName" (source names sanitized: chars outside [a-zA-Z0-9_.] -> "_"
for SQLiteHunter; most other artifacts keep spaces). A mapping file creates a typed table, a
routing function and an update policy so rows are copied into the table on ingestion.

Releases are deployed into a fresh database (one per case). There is no migration path between
releases, so table/column names, types and column order may be changed whenever that makes the data better.

Raw `Timestamp`: the uploader stores the artifact's own `Timestamp` column if the row has one, otherwise
the collection time. Some plugins emit a zero time there (`netstat()` on Linux: 0001-01-01), so never
trust the raw Timestamp blindly when the artifact has a `Timestamp` field.

## What to write (per artifact)
1. `mappings/<ArtifactName>.kql` - follow the existing files exactly. Good examples:
   mappings/Windows.Forensics.Prefetch.kql, mappings/DetectRaptor.Windows.Detection.LolDrivers.kql,
   mappings/Linux.Debian.AptSources.kql (several sources), mappings/Generic.Forensic.SQLiteHunter.kql
   (many sources, naming of tables). Structure per source:
   - `//ARTIFACT: <exact Artifact value(s)>` first line (comma separated if one file has several)
   - `.create table <Table> (Timestamp: datetime, Hostname: string, <fields...>, Artifact: string, Organization: string, ClientId: string, FlowId: string, IngestionTime: datetime)`
   - `.create-or-alter function Route<Table>() { RawVelociraptorEvents | where Artifact == "<...>" | extend ... | project ... }`
   - `.alter table <Table> policy update @'[{"IsEnabled": true, "Source": "RawVelociraptorEvents", "Query": "Route<Table>()", "IsTransactional": false, "PropagateIngestionProperties": false}]'`
   - Table name = artifact name without dots/underscores/spaces (+ source name), e.g.
     Windows.Registry.AppCompatCache -> WindowsRegistryAppCompatCache.
2. `tests/fixtures/<ArtifactName>.jsonl` - one line per source:
   `{"_artifact": "<Artifact value>", "_source": "synthetic from artifact definition <date>", "_allow_empty": [...], "row": {...}}`
   The row = one result row exactly as the artifact's final SELECT would emit it (same field names,
   nesting and value FORMAT: if the artifact emits epoch numbers, WMI/CIM strings, syslog dates, arrays or
   single-row subquery values, the fixture must too - ISO strings everywhere hide parsing bugs. Upload objects as
   {"Path","Size","UploadId","StoredSize","sha256","md5","StoredName","Components","Accessor"}).
   Best source: a real row from a runner/lab collection, anonymised.
   Every mapped column must be filled by the row unless listed in `_allow_empty`.

## How to find the output fields
Print the definition with the Velociraptor binary of the target version: `velociraptor artifacts show <Name>`
(Exchange / DetectRaptor / SQLiteHunter: `--definitions <folder with the downloaded YAMLs>`).
Read the FINAL SELECT of each source carefully (aliases, `*` expansions, nested dicts, columns that come
from `foreach`/`Artifact.X()` calls - follow those into the called artifact). Do not guess field names.
If the output schema is dynamic (e.g. depends on rules/IOC CSV), map the stable fields and keep the rest
in an `ExtraFields: dynamic` column via `bag_remove_keys(RawData, dynamic([...mapped keys...]))`.

## Mapping rules (incident responder view)
- Column order: Timestamp, Hostname, then the fields a responder scans first
  (what/who: detection/rule name, user, process/image, command line, path, hash, remote address),
  then details, then ExtraFields (if any), then Artifact, Organization, ClientId, FlowId, IngestionTime.
- Timestamp: the time the EVENT happened if the artifact has one (event time, execution time,
  file mtime for persistence/config files, install time, last visit...):
  `| extend Timestamp = coalesce(<eventtime>, Timestamp)`. Keep collection time only when there is
  no meaningful time. Keep the original time fields as their own columns too.
- Types: datetime via todatetime() only for ISO-like strings; numbers via tolong()/toint(), bool via tobool(),
  nested/list values as dynamic, everything else tostring(). Field names with special chars: RawData.["Name with space"].
- Time parsing pitfalls (measured in ADX): `todatetime(<epoch number>)` gives a date in year 0001 (not null,
  so coalesce() does not catch it) -> use unixtime_seconds_todatetime()/unixtime_milliseconds_todatetime();
  `gettype()` of a float is "double" (not "real"); WMI CIM strings (20261215101500.000000+060) parse to a
  WRONG time -> make_datetime() + offset; syslog "Dec 14 09:12:44" and log4j "…,123" give null; "dd.MM.yyyy"
  vs "MM/dd/yyyy" is guessed silently. Treat dates before 1971 (0001, 1601) as null.
- Column names: use the canonical names below for the same kind of value, so tables can be joined and
  unioned (KQL column names are case sensitive). Other fields keep their Velociraptor names (leading
  underscores dropped); avoid clashing with Timestamp/Hostname/Artifact (e.g. `Hostname` result field ->
  `RemoteHostname`). Helper columns of intermediate `extend`s end in `_` and are not projected.
- One `//NOTE:` line for anything non-obvious (e.g. "Timestamp = last execution from the shimcache entry").

- Secrets (passwords, private keys, tokens, cookies, BitLocker recovery keys, credential hashes) ARE mapped
  into typed columns - responders need them (pass-the-hash scope, what an attacker could obtain). Fixture
  values for such fields are obvious dummies (public repo).
- KQL reserved words (title, type, kind, set, by, on, in, has, contains, where, let, project, count, range,
  limit, order, sort, top, print, as, of, with, to, and, or, not, between) are never bare column names or bare
  `RawData.x` accessors: use `RawData["type"]` and a column name like `Type`.

## Canonical column names
| Column | Type | Meaning |
|---|---|---|
| `SHA256` / `SHA1` / `MD5` | string | file hash, hex (compare with `=~`, case differs between sources) |
| `Hash` | dynamic | Velociraptor hash() dict |
| `CommandLine` / `ParentCommandLine` | string | full command line |
| `Pid` / `Ppid` | long | process / parent process id |
| `ProcessName` | string | image basename |
| `Exe` | string | full image path |
| `User` | string | account name (DOMAIN\\name or name) |
| `UserSID` | string | account SID |
| `Uid` / `Gid` | string | POSIX ids |
| `OSPath` | string | full file path |
| `FileName` | string | file basename |
| `Mtime` / `Atime` / `Ctime` / `Btime` | datetime | file times |
| `Size` | long | bytes |
| `Family` | string | `ipv4` / `ipv6` / `unix` |
| `Protocol` | string | TCP / UDP / ... |
| `LocalAddress` / `RemoteAddress` | string | IP only (empty for unix sockets) |
| `LocalPort` / `RemotePort` | int | ports |
| `SocketPath` | string | unix domain socket path |
| `SourceIP` | string | client IP of an inbound logon/request |
| `Rule` / `Level` | string | detection rule name / severity |
| `EventID` | int | event id |
| `Channel` / `Computer` / `Provider` | string | event log record fields |
| `ServiceName` / `TaskName` / `URL` | string | |
| `EventTime` | datetime | event time when kept besides Timestamp |
| `MacAddress` | string | MAC address |
| `RuleId` | string | detection rule id (besides `Rule`) |
| `EventRecordID` | long | event log record number (join back to the EVTX table) |
| `EventLevel` | int | numeric EVTX level (`Level` is the severity text) |
| `Upload` | dynamic | Velociraptor upload object; typed `SHA256`/`MD5`/`Size`/`UploadError` next to it |
| `ExtraFields` | dynamic | the remaining fields of a dynamic output (`bag_remove_keys`) |
| `MFTId` / `ParentMFTId` | long | NTFS MFT entry numbers; `$SI`/`$FN` times as `Created0x10`, `Created0x30` … |

Role prefixes are fine (`Parent*`, `Source*`, `Target*`, `Remote*`, `Local*`) as long as the rest is canonical.
Role-qualified EVTX names (`SubjectUserName`, `TargetUserSid`, …) stay as they are.

## Fixture anonymisation (repo is public!)
Documentation values only: IPs 192.0.2.x / 198.51.100.x / 203.0.113.x, MAC 00:00:5e:00:53:xx,
domains example.org, users alice/bob/vrtest, hosts wintest01/linuxtest01, SIDs
S-1-5-21-1111111111-2222222222-3333333333-1001, hashes may be the real hashes of Windows system files or
"d41d8cd98f00b204e9800998ecf8427e"-style dummies. No real company/person names.

## Additional rules
- Update policies ALWAYS `"IsTransactional": false, "PropagateIngestionProperties": false`.
- Before choosing a table name for a new artifact, check it is not used for something else: `grep -rl '<Table>' mappings/ analysis/` must be empty.
- If the artifact truly has no event time (pure state listing), add `"_collection_time": true` to the fixture line and a `//NOTE: Timestamp = collection time (no event time in output)`. Otherwise the fixture must contain a parseable event time that the mapping turns into Timestamp.
- Event monitors (CLIENT_EVENT): rows arrive continuously, Artifact value = artifact name (no source suffix for single-source monitors). Map the event time (EventTime/Timestamp/System.TimeCreated) as Timestamp.
- Yara/search artifacts: map rule, matched path, offset/hit context, file hashes/times as typed columns; the hit data/strings stay dynamic.

## Checks before a pull request
1. `python3 helper_scripts/check_fixtures.py --only '<regex>'` -> 0 findings (offline: routing, columns, reserved words, transactional policies).
2. Lab cluster (connection in the gitignored `.adx-lab.json`, template `.adx-lab.example.json`):
   `python3 helper_scripts/lab_deploy.py mappings/<Name>.kql` -> all commands Completed, then
   `python3 helper_scripts/test_mappings.py fixtures --only '<regex>'` -> 0 failed (row routed, no empty column, Timestamp is the event time).
3. Never run tests against a production cluster.

## Deferred / out of scope
Artifacts that cannot be mapped without guessing are listed in `coverage/deferred_mappings.md` with the reason and what is needed.
