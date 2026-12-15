# Mapping conventions

Rules for every file in `mappings/` and `tests/fixtures/` (used by people and by agents writing mappings).

Every Velociraptor result row lands in ADX table `RawVelociraptorEvents`
(IngestionTime, Artifact, ClientId, FlowId, Organization, Hostname, Timestamp, RawData:dynamic).
`Artifact` is "Name" or "Name/SourceName" (source names sanitized: chars outside [a-zA-Z0-9_.] -> "_"
for SQLiteHunter; most other artifacts keep spaces). A mapping file creates a typed table, a
routing function and an update policy so rows are copied into the table on ingestion.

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
   nesting, types: timestamps as ISO strings "2026-12-01T10:00:00Z", Upload objects as
   {"Path","Size","UploadId","StoredSize","sha256","md5","StoredName","Components","Accessor"}).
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
- Types: datetime via todatetime(), numbers via tolong()/toint(), bool via tobool(), nested/list
  values as dynamic, everything else tostring(). Field names with special chars: RawData.["Name with space"].
- Field renames: keep Velociraptor names, only drop leading underscores; avoid clashing with
  Timestamp/Hostname/Artifact (e.g. rename a `Hostname` result field to `RemoteHostname`).
- One `//NOTE:` line for anything non-obvious (e.g. "Timestamp = last execution from the shimcache entry").

- Secrets (passwords, private keys, tokens, BitLocker recovery keys, credential hashes): no column for the
  secret value itself, it stays only in RawData; map the metadata (user, host, path, protocol) and add a `//NOTE`.
  Fixture values for such fields are obvious dummies.
- KQL reserved words (title, type, kind, set, by, on, in, has, contains, where, let, project, count, range,
  limit, order, sort, top, print, as, of, with, to, and, or, not, between) are never bare column names or bare
  `RawData.x` accessors: use `RawData["type"]` and a column name like `Type`.

## Fixture anonymisation (repo is public!)
Documentation values only: IPs 192.0.2.x / 198.51.100.x / 203.0.113.x, MAC 00:00:5e:00:53:xx,
domains example.org, users alice/bob/vrtest, hosts wintest01/linuxtest01, SIDs
S-1-5-21-1111111111-2222222222-3333333333-1001, hashes may be the real hashes of Windows system files or
"d41d8cd98f00b204e9800998ecf8427e"-style dummies. No real company/person names.

## Additional rules
- Update policies ALWAYS `"IsTransactional": false, "PropagateIngestionProperties": false`.
- Before choosing a table name, check it never existed: `git log --oneline -S '.create table <Table> ' | head -1` and `grep -rl '<Table>' analysis/` must both be empty. If not, report it and do NOT write the mapping (the integrator decides).
- If the artifact truly has no event time (pure state listing), add `"_collection_time": true` to the fixture line and a `//NOTE: Timestamp = collection time (no event time in output)`. Otherwise the fixture must contain a parseable event time that the mapping turns into Timestamp.
- Event monitors (CLIENT_EVENT): rows arrive continuously, Artifact value = artifact name (no source suffix for single-source monitors). Map the event time (EventTime/Timestamp/System.TimeCreated) as Timestamp.
- Yara/search artifacts: map rule, matched path, offset/hit context, file hashes/times as typed columns; the hit data/strings stay dynamic.

## Checks before a pull request
1. `python3 helper_scripts/check_fixtures.py --only '<regex>'` -> 0 findings (offline: routing, columns, reserved words, transactional policies, secret columns).
2. Lab cluster (connection in the gitignored `.adx-lab.json`, template `.adx-lab.example.json`):
   `python3 helper_scripts/lab_deploy.py mappings/<Name>.kql` -> all commands Completed, then
   `python3 helper_scripts/test_mappings.py fixtures --only '<regex>'` -> 0 failed (row routed, no empty column, Timestamp is the event time).
3. Never run tests against a production cluster.

## Deferred / out of scope
Artifacts that cannot be mapped without guessing are listed in `coverage/deferred_mappings.md` with the reason and what is needed.
