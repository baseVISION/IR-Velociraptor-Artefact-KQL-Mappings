# Deferred and out-of-scope artifacts

Generated from `coverage/artifact_inventory.tsv` by `helper_scripts/coverage_check.py --write-md`.

## Deferred

Mapping these would need guessing. The last column says what is needed to map them.

| Artifact | Reason | What is needed |
|---|---|---|
| Generic.Detection.LunasecLog4shell | output rows are the raw JSON records of the external lunasec log4shell scanner (SELECT * FROM record), schema not visible in the artifact and tool not inspectable offline | one real collection (or the log4shell --json output format of the pinned tool version) to get the field names |
| Linux.Events.SSHLogin | broken upstream (verified with velo774): Event.IP does not match grok key "ip" so SourceIP is always null; timestamp(string="Dec  1 10:00:00") yields year 0000; grok fails entirely on ISO-timestamp auth.log (Ubuntu 24.04+, Debian 12+) so no rows there | decision: map anyway (Time unusable -> collection time, SourceIP always empty; schema Time, User, Method, SourceIP, Pid) or rely on the existing fixed Linux.Syslog.SSHLogin / LinuxDetections |
| Linux.OSQuery.Generic | rows are the osquery result columns of the user-supplied Query (parse_json_array of Stdout), schema varies per query and the Query text is not in the row | decide on a generic table (Result=RawData, Query from flow request via server-side join) or per-query mappings for the queries actually used |
| MacOS.Forensics.KnockKnock | 20 sources (one duplicated: "Library Inserts") whose rows are the per-item JSON of the external KnockKnock 2.5.0 binary (-whosthere); item field names are not visible in the artifact and would have to be guessed; sources 2-20 reference LET results defined only in source 1, so they likely return nothing upstream | A real KnockKnock -whosthere JSON sample (macOS host) to learn item fields (e.g. name/path/plist/hashes/signature), then one shared table with a Category column and ExtraFields; confirm whether sources 2-20 emit rows at all |
| MacOS.OSQuery.Generic | row columns = columns of the user-supplied osquery SQL (parse_json_array of osquery stdout); the Query text is not in the rows, so a table would only duplicate RawData | fixed query per hunt (wrapper artifact or known Query) to map typed columns, or a decision that a generic Result=RawData table is wanted (same for Linux/MacOS.OSQuery.Generic) |
| MacOS.UnifiedLogParser | output = SELECT * FROM parse_csv(output.csv) of the external mandiant unifiedlog_parser v1.0.0 binary; column names not visible in the artifact | run the tool once (or read its CSV writer source) to get the exact CSV header, then map with event time as Timestamp |
| Windows.ActiveDirectory.SharpHound | external tool output: rows are raw SharpHound JSON files (Name, meta, data[] with all AD objects of one type per row), schema owned by SharpHound version; very large dynamic rows | decision whether to map only Name/meta.type/meta.count/meta.version + data as dynamic, or a split per object type; a real SharpHound collection to verify field names and row sizes |
| Windows.Applications.DefenderDHParser | output = one dynamic Detection object (JSON written by the external dhparser.exe v1.0) plus a Hostname column; schema of the JSON depends on the tool | sample JSON from dhparser v1.0 (or its source) to map threat name/path/user/time; Hostname result column must be renamed (clashes) |
| Windows.Applications.NirsoftBrowserViewer | external tool output: SELECT * from BrowsingHistoryView CSV (column names like "Visit Time", "Web Browser" come from the Nirsoft tool version), plus Visited parsed from US local time | a real collection (CSV header of the deployed BrowsingHistoryView version) to fix column names |
| Windows.EventLogs.DeepBlueCLI | Rows come from parse_json_array of DeepBlue.ps1 | ConvertTo-JSON (external tool, schema not in the artifact); PS 5.1 serialises Date as "/Date(ms)/" | Inspect a real DeepBlueCLI JSON output (expected Date, Log, EventID, Message, Results, Command, Decoded) or one collected row, then map with Date parsed from /Date(ms)/ |
| Windows.EventLogs.EvtxHussar | 19 sources, each SELECT * over EvtxHussar jsonl output (external tool, per-category schemas not in the artifact) | EvtxHussar 1.7 jsonl samples per category (or a test collection) to map each source; Powershell_ScriptblocksSummary has fixed fields (FinalName, UploadSHA256, Size, Human Size, First 100 characters of script) and could be mapped alone |
| Windows.Forensics.BulkExtractor | main source = raw stdout lines of external bulk_extractor.exe (execve), FindResults only with FindRegex/-f, Upload = carved files | a real run on a Windows lab host (Stdout/FindResults sample) to decide if anything beyond FindResults Location/Match/Data is worth a table |
| Windows.Forensics.PersistenceSniper | output = SELECT * over the CSV written by the external PersistenceSniper PowerShell module (Find-AllPersistence | ConvertTo-CSV); columns not defined in the artifact | one real collection (or PersistenceSniper v1.16.1 CSV header) to confirm columns (expected Hostname, Technique, Classification, Path, Value, Access Gained, Note, Reference, Signature, IsBuiltinBinary, IsLolbin, VTEntries; Hostname must be renamed) |
| Windows.Forensics.Trawler | output = SELECT * over detections.csv of the external Trawler PowerShell script v1.0.0; columns not defined in the artifact | one real collection or the Trawler 1.0.0 detections.csv header |
| Windows.Forensics.UserAccessLogs | 6 parse_ese sources (SYSTEM_IDENTITY, CHAINED_DATABASES, ROLE_IDS, CLIENTS with Day* dict, VIRTUALMACHINES, DNS): ESE column names not visible in the artifact; VIRTUALMACHINES and DNS reference ContentDatabases which is only defined in the Clients source (likely emit nothing upstream) | sample collection from a Windows Server 2012+ host (SUM databases) to confirm column names/types |
| Windows.Forensics.WindowsNotepadParser | 5 sources, all SELECT * over CSVs from the external WindowsNotepadParser-Minimal.exe; columns unknown; upstream bug: FileTabs source parses NoFileTabs.csv (FileTabs.csv never read) | sample CSVs of the tool (FileTabs/NoFileTabs/StateTabs/WindowStateTabs/UnsavedBufferChunks) from a real run |
| Windows.Nirsoft.LastActivityView | source Upload = SELECT * over NirSoft LastActivityView /scomma CSV; /scomma writes no header line by default, so parse_csv probably takes the first data row as column names (likely broken upstream) | one real collection to see the actual column names (expected Action Time, Description, Filename, Full Path, More Information, File Extension, Data Source if a header is written) |
| Windows.OSQuery.Generic | row columns = columns of the user-supplied osquery SQL (parse_json_array of osquery stdout); the Query text is not in the rows, so a table would only duplicate RawData | fixed query per hunt (wrapper artifact or known Query) to map typed columns, or a decision that a generic Result=RawData table is wanted (same for Linux/MacOS.OSQuery.Generic) |
| Windows.Registry.Hunter | the Results source carries ~300 rules whose Data object differs per rule category (ASEP, execution, user activity, system info); a typed per-category layout is work in progress and not stable yet | finish the per-category column layout and check it against a real Registry Hunter collection |

## Out of scope

These artifacts emit no rows worth analysing in ADX (collection, upload, remediation, server or development helpers).

| Artifact | Origin | Reason |
|---|---|---|
| ADX.Flows.Upload | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Admin.Client.Remove | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Admin.Client.UpdateClientConfig | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Admin.Client.Upgrade.Debian | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Admin.Client.Upgrade.RedHat | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Admin.Client.Upgrade.Windows | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Azure.Monitor.Upload | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Demo.Plugins.Fifo | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Demo.Plugins.GUI | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| DetectRaptor.Server.ManageContent | DetectRaptor | server_event artifact (runs on the server, not on clients) |
| DetectRaptor.Server.StartHunts | DetectRaptor | server artifact (runs on the server, not on clients) |
| Elastic.Events.Upload | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Elastic.Flows.Upload | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Exchange.Label.User | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Exchange.Windows.EventLogs.Hayabusa.Takajo | artifact exchange | server artifact (runs on the server, not on clients) |
| Generic.Client.Profile | built-in 0.77.4 | all sources emit Go runtime profiling data of the Velociraptor client itself (goroutine stacks, heap allocations, pprof files, client metrics, its own query log); no host evidence |
| Generic.Client.Trace | built-in 0.77.4 | only emits TraceFile = Go runtime trace() files of the Velociraptor client on a clock; client debugging, no host evidence |
| Generic.Detection.Yara.SSH | artifact exchange | server artifact (runs on the server, not on clients) |
| Generic.Forensic.HashLookup | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Generic.Forensic.LocalHashes.Init | built-in 0.77.4 | helper that creates the client hash database and returns only its path (OSPath of hashdb.sqlite); no analysable rows |
| Generic.Utils.Crypto | built-in 0.77.4 | library artifact (export HMAC functions); its only source is a sample query emitting the constant HMAC of 'Secret'/'My Message', no host data |
| Generic.Utils.DeadDiskRemapping | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Generic.Utils.SendEmail | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| IPCheck.Virustotal | artifact exchange | server artifact (runs on the server, not on clients) |
| IRIS.Sync.Asset | artifact exchange | server artifact (runs on the server, not on clients) |
| IRIS.Timeline.Add | artifact exchange | server artifact (runs on the server, not on clients) |
| Label.DomainController | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Linux.Sigma.Base.CaptureTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Linux.Sigma.Base.ReplayTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Linux.Sigma.EBPFBase.CaptureTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Linux.Sigma.EBPFBase.ReplayTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| LogScale.Events.Clients | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| LogScale.Flows.Upload | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| MacOS.Sigma.BaseVQL.CaptureTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| MacOS.Sigma.BaseVQL.ReplayTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Notebooks.Admin.Flows | artifact exchange | notebook artifact (runs on the server, not on clients) |
| Notebooks.Default | built-in 0.77.4 | notebook artifact (runs on the server, not on clients) |
| Notebooks.Demo | built-in 0.77.4 | notebook artifact (runs on the server, not on clients) |
| Notebooks.Sigma.Studio | built-in 0.77.4 | notebook artifact (runs on the server, not on clients) |
| Notebooks.Timelines | built-in 0.77.4 | notebook artifact (runs on the server, not on clients) |
| Notebooks.VQLx2 | built-in 0.77.4 | notebook artifact (runs on the server, not on clients) |
| Reporting.Default | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Reporting.Hunts.Details | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Alerts.GenericMonitor | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.IRIS.Case.Create | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.Mattermost | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.Monitor.IRIS | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.Notification | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.ProcessCreation | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.PsExec | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.TheHive.Alert | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.TheHive.Case | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.TrackNetworkConnections | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.Trackaccount | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Alerts.WinPmem | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Analysis.CyberChefServer | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Analysis.Windows.EventLogs.Hayabusa | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Analysis.Windows.EventLogs.HayabusaEngine | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Audit.Logs | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Enrichment.AI.Anthropic | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.AI.Gemini | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.AI.Ollama | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.AI.OpenAI | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.CortexAnalyzer | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Enrichment.EchoTrail | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.GeoIP | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Enrichment.GeoIPISP | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Enrichment.GreyNoise | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Enrichment.HybridAnalysis | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Enrichment.IRIS.IOCLookup | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.IsMalicious | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.MalwareBazaar | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.NetAPI | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.ScanMalware | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.SecureAnnex | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.Strelka.FileScan | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.Sublime.EmailAnalysis | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.ThreatFox | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Enrichment.Virustotal | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Enrichment.Virustotal.FileScan | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Findflows | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Hunt.Comparison | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Hunts.AddFlow | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Hunts.CancelAndDelete | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Hunts.List | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Hunts.Results | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Import.ArtifactBundle | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Import.DetectRaptor | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Import.Extras | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Import.PreviousReleases | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Import.WatchLocalDirectory | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Import.WatchS3Directory | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Information.Users | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Internal.Alerts | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Internal.ArtifactDescription | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.ArtifactModification | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Internal.ClientConflict | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.ClientDelete | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Internal.ClientInfo | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Server.Internal.ClientInfoSnapshot | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.ClientPing | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.ClientScheduled | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.ClientTasks | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.HuntModification | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.HuntUpdate | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.Interrogate | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Internal.Interrogation | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.Inventory | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.MasterRegistrations | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.MetadataModifications | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Internal.ResumedUploads | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Server.Internal.ToolDependencies | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Server.Internal.UserManager | built-in 0.77.4 | internal artifact (runs on the server, not on clients) |
| Server.Internal.Welcome | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Monitor.Alerts | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.Alerts.UserMessage | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.Autolabeling.Clients | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.Client.Errors.Alert | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.ClientConflict | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.Errors.Alert | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.FlowCompletion | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.Health | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.Profile | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Monitor.Shell | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.StoreClientHWInfo | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.StoreClientInfo | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.VeloMetrics | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Monitor.Windows.EventLogs.Hayabusa | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitor.Windows.EventLogs.HayabusaEngine | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Monitoring.ClientCount | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Monitoring.RSSFeeds | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Monitoring.ScheduleHunt | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Monitoring.TimesketchUpload | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Notification.Mastodon | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Notification.Mattermost | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Orgs.ListOrgs | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Orgs.NewOrg | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.PostProcess.FluentBit | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Powershell.EncodedCommand | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Slack.Clients.Enrolled | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Slack.Clients.Online | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Telegram.Clients.Enrolled | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Utils.AddTimeline | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.AddUser | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.ArtifactVerifier | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.BackupAzure | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Utils.BackupDirectory | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Utils.BackupGCS | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Utils.BackupS3 | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| Server.Utils.CancelHunt | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.Clients | built-in 0.77.4 | notebook artifact (runs on the server, not on clients) |
| Server.Utils.CollectClient | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.CreateCollector | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.CreateLinuxPackages | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.CreateMSI | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.DeadDiskClient | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.DeleteClientLabel | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Utils.DeleteEvents | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.DeleteFavoriteFlow | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| Server.Utils.DeleteManyFlows | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.DeleteMonitoringData | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.DeleteNotebook | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.ExportFlow | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.ExportHunt | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.ImportCollection | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.KillClient | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.ListUsers | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.OrphanedFlows | artifact exchange | server artifact (runs on the server, not on clients) |
| Server.Utils.Policy | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.QuerySummary | artifact exchange | client administration / server-internal helper, no analysable rows |
| Server.Utils.RemoveTimeline | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.SaveFavoriteFlow | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.ScheduledDeletion | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Server.Utils.StartHuntExample | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.StorageAnalysis | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.TimesketchUpload | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Server.Utils.UploadTools | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Splunk.Events.Clients | artifact exchange | server_event artifact (runs on the server, not on clients) |
| Splunk.Flows.Upload | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| System.Flow.Archive | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| System.Flow.Completion | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| System.Hunt.Archive | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| System.Hunt.Creation | built-in 0.77.4 | server_event artifact (runs on the server, not on clients) |
| System.Upload.Completion | built-in 0.77.4 | client administration / server-internal helper, no analysable rows |
| System.VFS.Export | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Windows.Collectors.Remapping | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Windows.Events.TrackProcesses | built-in 0.77.4 | process-tracker enabler; final SELECT only emits update_type='stats' (never produced by process_tracker_updates() in current source) or, with AlsoForwardUpdates, internal tracker sync/start/exit state rows (sync row = whole process table) - no analysable rows by default; use Sysmon/SysmonLogForward instead |
| Windows.Events.TrackProcesses.UseExistingSysmonOnly | artifact exchange | process-tracker enabler, never emits rows |
| Windows.Events.TrackProcessesBasic | built-in 0.77.4 | polled pslist process-tracker enabler; only emits update_type='stats', which process_tracker_updates() never produces -> no rows |
| Windows.Events.TrackProcessesETW | built-in 0.77.4 | ETW process-tracker enabler; same as TrackProcesses (no rows by default, optional AlsoForwardUpdates = internal tracker state) |
| Windows.KapeFiles.Extract | built-in 0.77.4 | server artifact (runs on the server, not on clients) |
| Windows.KapeFiles.Remapping | built-in 0.77.4 | notebook helper: final SELECT emits a single column Remapping = return value of remap(config=GetRemapping(FlowId, ClientId)) built from server filestore paths; no host data, nothing a responder queries |
| Windows.Remediation.QuarantineMonitor | built-in 0.77.4 | remediation (re-applies IPsec quarantine policy every ReloadPeriod; rows are just Windows.Remediation.Quarantine status output) |
| Windows.Sigma.Base.CaptureTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Windows.Sigma.Base.ReplayTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Windows.Sigma.BaseEvents.CaptureTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Windows.Sigma.ETWBase.CaptureTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Windows.Sigma.ETWBase.ReplayTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Windows.Sigma.Events.ReplayTestSet | Sigma | Sigma rule development helper (captures/replays test events) |
| Windows.Sysinternals.SysmonInstall | built-in 0.77.4 | installer/remediation (fetches and installs Sysmon via execve, rows are only raw execve Stdout/Stderr) |
