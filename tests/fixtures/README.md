# Mapping test fixtures

One file per artifact (`<Artifact>.jsonl`), one line per artifact source:

```json
{"_artifact": "Linux.Sys.Crontab/Uploaded", "_allow_empty": ["SomeColumn"], "row": { ...one Velociraptor result row... }}
```

- `_artifact`: exactly the `Artifact` value as it arrives in `RawVelociraptorEvents`
  (`Name` or `Name/Source`).
- `row`: one result row as Velociraptor returns it (`RawData`).
- `_allow_empty` (optional): mapped columns that may stay empty for this row. Every
  other mapped column must be filled, otherwise the test fails. That catches renamed
  Velociraptor output fields (e.g. `CreatedTime` -> `CreateTime` in 0.77).
- `_collection_time` (optional, `true`): the row has no event time, so the mapped
  `Timestamp` is the collection time. Without it the test fails when the mapped
  `Timestamp` equals the raw (collection) Timestamp - the symptom of an event time
  that was not parsed.
- `_source` (optional): where the row comes from (`synthetic from artifact definition
  <date>` or `artifact-tests run <id>`).

`python3 helper_scripts/test_mappings.py --cluster <lab> --database <db> fixtures`
ingests all rows with a unique `FlowId` (`F.TEST.<random>`), checks each row arrived in
the table(s) of its routing function and deletes the test rows afterwards (`--keep` keeps them).

## Rules for new fixtures

- Never commit customer or personal data. Use documentation values:
  IPs `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`, MAC `00:00:5e:00:53:xx`,
  domains `example.org`, users `alice`/`bob`/`root`, host `linuxtest01`/`wintest01`,
  machine/boot IDs all zeros.
- Prefer a row from a real collection of the current Velociraptor version, then anonymise.
  A synthetic row written from the artifact definition is allowed until a real one exists
  (`_source` says which); the README marks such mappings as not yet validated. Rows from a local run lack uploads: fill `Upload`/`_Upload`
  in the server format (`Path, Size, UploadId, StoredSize, sha256, md5, StoredName, Components, Accessor`).
- After a Velociraptor / Exchange / DetectRaptor update: regenerate the rows of
  changed artifacts and run the test - a failing column shows the renamed field.

## Origin of the current rows

Linux fixtures: Velociraptor 0.77.4 on Fedora 43 (Dec 2026); Debian packages, apt
sources, SSH login, authorized keys and the webshell hit come from synthetic input files
(no Debian host / no real webshell); Docker.Info values are synthetic (no Docker on the
test host).
