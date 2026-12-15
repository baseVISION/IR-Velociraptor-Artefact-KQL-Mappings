# Artifact tests

These tests catch changes in Velociraptor, the Artifact Exchange and DetectRaptor
before the KQL mappings break silently. Examples: a renamed or removed column, a
column that is always empty, or a detection that no longer fires.

## Flow

1. **seed**: `seed_linux.sh` / `seed_windows.ps1` create harmless traces with the marker
   `vrtest` on a throw-away machine. They cover logins (failed and successful), persistence
   (cron, systemd, run keys, tasks, services, WMI), a renamed binary, Zone.Identifier, ADS,
   timestomping, EICAR, a process with a YARA marker and an RWX region, named pipes, and so on.
   Both scripts refuse to run unless `VRTEST_THROWAWAY=1` is set and they run as root/admin.
2. **fetch**: `helper_scripts/artifact_test.py fetch` downloads the packs listed in `sources.json`.
3. **collect**: `artifact_test.py collect --os linux|windows` runs `velociraptor artifacts collect`
   (offline, no server) for each artifact in `<os>.json`. It then:
   - checks the `expect` markers (the seed trace must be found),
   - compares the schema with `schema_<os>.json` (removed columns = failure; new columns,
     type changes, always-empty columns, error log lines and 3x runtime = warnings),
   - writes `report.md`, `report.json`, `schema.json` and one fixture row per source.

The GitHub workflow `.github/workflows/artifact-tests.yml` runs all three steps on
`ubuntu-24.04` and `windows-2022` (manual start only). It needs no secrets and
never talks to ADX. Deploying and checking the mappings stays local
(`helper_scripts/test_mappings.py`).

## Spec format (`linux.json`, `windows.json`)

```json
{"name": "Linux.Sys.Crontab",
 "args": {"Param": "value"},                     // collection parameters (as in the hunts)
 "timeout": 1200,                                // seconds, default 900
 "expect": [{"source": "Linux.Sys.Crontab/CronTabs", // optional, default = any source
             "contains": "vrtest",               // case-insensitive, searched in the JSON row
             "requires": ["systemd"],            // only checked if the machine has it (systemd, docker)
             "soft": true}],                     // best-effort seed step: warning instead of failure
 "skip": "reason"}                               // not collected
```

`{{seed:key}}` in an argument is replaced with `values.key` from the seed manifest
(`--seed-manifest`, written by `seed_windows.ps1` to `C:\vrtest\seed_manifest.json`).
One example is the SHA1 of a real driver on the runner, used for the LolDrivers IOC test.

## Baseline

`schema_<os>.json` is the `schema.json` of a reviewed run. Download it from the workflow
artifact, check the diff, and commit it. Without a baseline, only the expectations and
always-empty columns are checked.

## Known issues

`tests/known_issues.json` (local, in `.gitignore`) lists upstream bugs and accepted
differences. Failures and warnings for those artifacts are reported as `KNOWN`.

## Local run (Linux, in a container, the host stays untouched)

```bash
python3 helper_scripts/artifact_test.py fetch --out /tmp/defs
podman run --rm -v $PWD:/repo:ro,Z -v /tmp/defs:/defs:ro,Z -v /path/velociraptor:/opt/velociraptor:ro,Z \
  -v /tmp/out:/out:Z docker.io/library/ubuntu:24.04 bash -c \
  'VRTEST_THROWAWAY=1 bash /repo/tests/artifact_tests/seed_linux.sh >/out/seed.log 2>&1;
   python3 /repo/helper_scripts/artifact_test.py collect --os linux --velociraptor /opt/velociraptor \
     --definitions /defs --out /out/run'
```

Containers have no systemd and no docker, so the expectations marked with `requires` are skipped there.

## Privacy

Fixture rows from a runner contain the runner's host name and user names. Review them,
and anonymise them as described in `tests/fixtures/README.md`, before copying any into `tests/fixtures/`.
