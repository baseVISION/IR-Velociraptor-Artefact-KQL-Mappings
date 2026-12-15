# Velociraptor Artefact KQL Mappings

KQL mappings for parsing Velociraptor forensic artifacts into Azure Data Explorer tables. Automatically routes per artifacts from raw ingestion to structured tables.

> **Disclaimer:** This project is a work in progress and covers a subset of available Velociraptor artifacts. Mappings are provided as-is and may contain errors. Always validate against your data before production use.


## Structure

- **`Ingress_Setup_RawVelociraptorEvents.kql`** - Creates the raw ingestion table (one-time setup)
- **`all_mappings.kql`** - Generated deployment artifact (execute against cluster)
- **`mappings/`** - Individual KQL files per artifact (table + routing function + update policy)
- **`helper_scripts/combine_mappings.sh`** - Merges all mappings into deployment file
- **`.github/.copilot-instructions.md`** - Development guidelines for creating new mappings

## Current Parsed Artifacts

Coverage of all built-in, Artifact Exchange, DetectRaptor, SQLiteHunter and Sigma artifacts: [`coverage/artifact_inventory.tsv`](coverage/artifact_inventory.tsv); artifacts that are not mapped and why: [`coverage/deferred_mappings.md`](coverage/deferred_mappings.md); rules for new mappings: [`coverage/mapping_conventions.md`](coverage/mapping_conventions.md).

- `Alert.Windows.EVTX.PowerPickHostVersion` (⚠️ not yet validated against real sample data)
- `BaseVISION.Linux.Sys.RpmPackages`
- `Custom.MacOS.Detection.DylibHijacking/dylib loads` (⚠️ not yet validated against real sample data)
- `Custom.MacOS.Detection.DylibHijacking/library validation` (⚠️ not yet validated against real sample data)
- `CyberTriage.Collector/Get Collector File Metadata and Upload` (⚠️ not yet validated against real sample data)
- `CyberTriage.Collector/Run Deployer Script` (⚠️ not yet validated against real sample data)
- `Detection.Application.CursedChrome` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Generic.Detection.BrowserExtensions` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Generic.Detection.YaraFile` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Generic.Detection.YaraWebshell`
- `DetectRaptor.Linux.Detection.WebhistoryLinux` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Linux.Detection.YaraProcessLinux`
- `DetectRaptor.Macos.Detection.WebhistoryMacos` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Macos.Detection.YaraProcessMacos` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.Amcache`
- `DetectRaptor.Windows.Detection.Applications`
- `DetectRaptor.Windows.Detection.BinaryRename`
- `DetectRaptor.Windows.Detection.Bootloaders` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.ChromiumExtensionPersistence/Extensions` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.ChromiumExtensionPersistence/NativeMessagingHosts` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.Evtx`
- `DetectRaptor.Windows.Detection.HijackLibsEnv` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.HijackLibsMFT`
- `DetectRaptor.Windows.Detection.LolDrivers, DetectRaptor.Windows.Detection.LolDriversVulnerable` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.LolDriversMalicious` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.LolRMM`
- `DetectRaptor.Windows.Detection.LolRMM/Processes` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.LolRMM/ResolvedDomains` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.MFT`
- `DetectRaptor.Windows.Detection.NamedPipes` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.Powershell.ISEAutoSave` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.Powershell.PSReadline`
- `DetectRaptor.Windows.Detection.Webhistory`
- `DetectRaptor.Windows.Detection.Yara.LolDrivers` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Detection.YaraProcessWin`
- `DetectRaptor.Windows.Detection.ZoneIdentifier` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Registry.NetworkProvider` (⚠️ not yet validated against real sample data)
- `DetectRaptor.Windows.Registry.NetworkProvider/ProviderOrder` (⚠️ not yet validated against real sample data)
- `Docker.Image.Export` (⚠️ not yet validated against real sample data)
- `Elastic.EventLogs.Sysmon` (⚠️ not yet validated against real sample data)
- `Exchange.Linux.Kunai` (⚠️ not yet validated against real sample data)
- `Exchange.Server.Enrichment.Gimphash` (⚠️ not yet validated against real sample data)
- `Exchange.Windows.System.PowerShell.DetectResponder` (⚠️ not yet validated against real sample data)
- `FreeBSD.Sys.Utx` (⚠️ not yet validated against real sample data)
- `Generic.Applications.Chrome.Cache` (⚠️ not yet validated against real sample data)
- `Generic.Applications.Chrome.SessionStorage`
- `Generic.Applications.Office.Keywords`
- `Generic.Applications.ZeroTier/Identities` (⚠️ not yet validated against real sample data)
- `Generic.Applications.ZeroTier/LocalNetworks` (⚠️ not yet validated against real sample data)
- `Generic.Applications.ZeroTier/Networks` (⚠️ not yet validated against real sample data)
- `Generic.Applications.ZeroTier/Peers` (⚠️ not yet validated against real sample data)
- `Generic.Applications.ZeroTier/Worlds` (⚠️ not yet validated against real sample data)
- `Generic.Client.ADStatus` (⚠️ not yet validated against real sample data)
- `Generic.Client.CleanupTemp` (⚠️ not yet validated against real sample data)
- `Generic.Client.Defender.Health` (⚠️ not yet validated against real sample data)
- `Generic.Client.DiskSpace`
- `Generic.Client.DiskUsage`
- `Generic.Client.HW.Identification` (⚠️ not yet validated against real sample data)
- `Generic.Client.Info/BasicInformation` (⚠️ not yet validated against real sample data)
- `Generic.Client.Info/DetailedInfo` (⚠️ not yet validated against real sample data)
- `Generic.Client.Info/LinuxInfo` (⚠️ not yet validated against real sample data)
- `Generic.Client.Info/Users` (⚠️ not yet validated against real sample data)
- `Generic.Client.Info/WindowsInfo`
- `Generic.Client.LocalLogs` (⚠️ not yet validated against real sample data)
- `Generic.Client.LocalLogsRetrieve` (⚠️ not yet validated against real sample data)
- `Generic.Client.Rekey` (⚠️ not yet validated against real sample data)
- `Generic.Client.Stats` (⚠️ not yet validated against real sample data)
- `Generic.Client.VQL`
- `Generic.Collection.UAC` (⚠️ not yet validated against real sample data)
- `Generic.Collectors.File/All Matches Metadata` (⚠️ not yet validated against real sample data)
- `Generic.Collectors.File/Uploads` (⚠️ not yet validated against real sample data)
- `Generic.CommonLogFormat.AccessLogs` (⚠️ not yet validated against real sample data)
- `Generic.Detection.Athar.Listeners` (⚠️ not yet validated against real sample data)
- `Generic.Detection.Confluence_CVE_2023_22527` (⚠️ not yet validated against real sample data)
- `Generic.Detection.EffluenceWebshell` (⚠️ not yet validated against real sample data)
- `Generic.Detection.GitConfigExecution` (⚠️ not yet validated against real sample data)
- `Generic.Detection.HashHunter`
- `Generic.Detection.log4jRCE` (⚠️ not yet validated against real sample data)
- `Generic.Detection.Logs` (⚠️ not yet validated against real sample data)
- `Generic.Detection.ManageEngineLog` (⚠️ not yet validated against real sample data)
- `Generic.Detection.WebShells/FileSystemChanges` (⚠️ not yet validated against real sample data)
- `Generic.Detection.WebShells/WindowsProcessCreation` (⚠️ not yet validated against real sample data)
- `Generic.Detection.WebShells/YaraHits` (⚠️ not yet validated against real sample data)
- `Generic.Detection.Yara.Glob` (⚠️ not yet validated against real sample data)
- `Generic.Detection.Yara.PHP2Shell` (⚠️ not yet validated against real sample data)
- `Generic.Detection.Yara.Zip` (⚠️ not yet validated against real sample data)
- `Generic.Events.TrackNetworkConnections` (⚠️ not yet validated against real sample data)
- `Generic.File.LineScan.RegexHunter` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.Carving.URLs` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.LocalHashes.Glob` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.LocalHashes.Query` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/AllFiles`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Autofill_Masked Credit Cards, Generic.Forensic.SQLiteHunter/Chromium_Browser_Autofill_Masked_Credit_Cards` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Chromium Browser Autofill_Profiles, Generic.Forensic.SQLiteHunter/Chromium_Browser_Autofill_Profiles` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Chromium Browser Bookmarks, Generic.Forensic.SQLiteHunter/Chromium_Browser_Bookmarks`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Cookies_Cookies, Generic.Forensic.SQLiteHunter/Chromium_Browser_Cookies_Cookies`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Extensions, Generic.Forensic.SQLiteHunter/Chromium_Browser_Extensions`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Favicons, Generic.Forensic.SQLiteHunter/Chromium_Browser_Favicons`
- `Generic.Forensic.SQLiteHunter/Chromium Browser History_Downloads, Generic.Forensic.SQLiteHunter/Chromium_Browser_History_Downloads`
- `Generic.Forensic.SQLiteHunter/Chromium Browser History_Keywords, Generic.Forensic.SQLiteHunter/Chromium_Browser_History_Keywords`
- `Generic.Forensic.SQLiteHunter/Chromium Browser History_Visits, Generic.Forensic.SQLiteHunter/Chromium_Browser_History_Visits`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Media_History, Generic.Forensic.SQLiteHunter/Chromium_Browser_Media_History` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Chromium Browser Media_Playback Session, Generic.Forensic.SQLiteHunter/Chromium_Browser_Media_Playback_Session` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Chromium Browser Network_Predictor, Generic.Forensic.SQLiteHunter/Chromium_Browser_Network_Predictor`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Notifications_App Banners, Generic.Forensic.SQLiteHunter/Chromium_Browser_Notifications_App_Banners`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Notifications_Notification Interactions, Generic.Forensic.SQLiteHunter/Chromium_Browser_Notifications_Notification_Interactions` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Chromium Browser Notifications_Notification Preferences, Generic.Forensic.SQLiteHunter/Chromium_Browser_Notifications_Notification_Preferences` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Chromium Browser Notifications_Site Engagements, Generic.Forensic.SQLiteHunter/Chromium_Browser_Notifications_Site_Engagements`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Shortcuts, Generic.Forensic.SQLiteHunter/Chromium_Browser_Shortcuts`
- `Generic.Forensic.SQLiteHunter/Chromium Browser Top Sites, Generic.Forensic.SQLiteHunter/Chromium_Browser_Top_Sites`
- `Generic.Forensic.SQLiteHunter/Chromium Sessions_Sessions, Generic.Forensic.SQLiteHunter/Chromium_Sessions_Sessions` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Edge Browser Autofill_CombinedAutofill, Generic.Forensic.SQLiteHunter/Edge_Browser_Autofill_CombinedAutofill` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Edge Browser Collections_Collections, Items, and Comments, Generic.Forensic.SQLiteHunter/Edge_Browser_Collections_Collections__Items__and_Comments` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Edge Browser History Screenshots_Screenshots, Generic.Forensic.SQLiteHunter/Edge_Browser_History_Screenshots_Screenshots` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Edge Browser Navigation History_Navigation History, Generic.Forensic.SQLiteHunter/Edge_Browser_Navigation_History_Navigation_History` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Firefox Cookies, Generic.Forensic.SQLiteHunter/Firefox_Cookies`
- `Generic.Forensic.SQLiteHunter/Firefox Downloads, Generic.Forensic.SQLiteHunter/Firefox_Downloads` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Firefox Favicons, Generic.Forensic.SQLiteHunter/Firefox_Favicons`
- `Generic.Forensic.SQLiteHunter/Firefox Form History, Generic.Forensic.SQLiteHunter/Firefox_Form_History` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Firefox Places History Legacy, Generic.Forensic.SQLiteHunter/Firefox_Places_History_Legacy` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Firefox Places History, Generic.Forensic.SQLiteHunter/Firefox_Places_History`
- `Generic.Forensic.SQLiteHunter/Firefox Places_Bookmarks, Generic.Forensic.SQLiteHunter/Firefox_Places_Bookmarks` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Firefox Places_Downloads, Generic.Forensic.SQLiteHunter/Firefox_Places_Downloads` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Google Drive Metadata_Deleted Items, Generic.Forensic.SQLiteHunter/Google_Drive_Metadata_Deleted_Items` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Google Drive Metadata_File Metadata, Generic.Forensic.SQLiteHunter/Google_Drive_Metadata_File_Metadata` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Google Drive Mirrored Files_Mirrored Items, Generic.Forensic.SQLiteHunter/Google_Drive_Mirrored_Files_Mirrored_Items` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Google Drive Mirrored Metadata Files_Mirrored Metadata Items, Generic.Forensic.SQLiteHunter/Google_Drive_Mirrored_Metadata_Files_Mirrored_Metadata_Items` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Google Drive Sync Roots_Sync Folders, Generic.Forensic.SQLiteHunter/Google_Drive_Sync_Roots_Sync_Folders` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/IE or Edge WebCacheV01_All Data, Generic.Forensic.SQLiteHunter/IE_or_Edge_WebCacheV01_All_Data`
- `Generic.Forensic.SQLiteHunter/IE or Edge WebCacheV01_Highlights, Generic.Forensic.SQLiteHunter/IE_or_Edge_WebCacheV01_Highlights`
- `Generic.Forensic.SQLiteHunter/iMessage_Profiles` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/IntelligencePlatform_Wifi` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/MacOS Applications Cache, Generic.Forensic.SQLiteHunter/MacOS_Applications_Cache` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/MacOS NetworkUsage, Generic.Forensic.SQLiteHunter/MacOS_NetworkUsage` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/MacOS Notes, Generic.Forensic.SQLiteHunter/MacOS_Notes` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/MacOS XProtect Detections, Generic.Forensic.SQLiteHunter/MacOS_XProtect_Detections` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Safari Browser History_Visits, Generic.Forensic.SQLiteHunter/Safari_Browser_History_Visits` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Windows Activities Cache_ActivityPackageId, Generic.Forensic.SQLiteHunter/Windows_Activities_Cache_ActivityPackageId`
- `Generic.Forensic.SQLiteHunter/Windows Activities Cache_Clipboard, Generic.Forensic.SQLiteHunter/Windows_Activities_Cache_Clipboard` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Windows Search Service_BrowsingActivity, Generic.Forensic.SQLiteHunter/Windows_Search_Service_BrowsingActivity` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Windows Search Service_SystemIndex_Gthr, Generic.Forensic.SQLiteHunter/Windows_Search_Service_SystemIndex_Gthr` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Windows Search Service_SystemIndex_GthrPth, Generic.Forensic.SQLiteHunter/Windows_Search_Service_SystemIndex_GthrPth` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Windows Search Service_SystemIndex_PropertyStore, Generic.Forensic.SQLiteHunter/Windows_Search_Service_SystemIndex_PropertyStore` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Windows Search Service_SystemIndex_PropertyStore_Highlights, Generic.Forensic.SQLiteHunter/Windows_Search_Service_SystemIndex_PropertyStore_Highlights` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Windows Search Service_UserActivityLogging, Generic.Forensic.SQLiteHunter/Windows_Search_Service_UserActivityLogging` (⚠️ not yet validated against real sample data)
- `Generic.Forensic.SQLiteHunter/Windows WPNDatabase - Notifications_Notifications, Generic.Forensic.SQLiteHunter/Windows_WPNDatabase___Notifications_Notifications`
- `Generic.Forensic.Timeline` (⚠️ not yet validated against real sample data)
- `Generic.Forensics.CyLR` (⚠️ not yet validated against real sample data)
- `Generic.Forensics.HashSameness` (⚠️ not yet validated against real sample data)
- `Generic.Forensics.VMWareInventory/VMWare_Config_Audit` (⚠️ not yet validated against real sample data)
- `Generic.Network.InterfaceAddresses`
- `Generic.System.EfiSignatures/Certificates`
- `Generic.System.EfiSignatures/Hashes` (⚠️ not yet validated against real sample data)
- `Generic.System.HostsFile/Hosts` (⚠️ not yet validated against real sample data)
- `Generic.System.HostsFile/HostsFlattened` (⚠️ not yet validated against real sample data)
- `Generic.System.ProcessSiblings`
- `Generic.System.Pstree` (⚠️ not yet validated against real sample data)
- `Generic.Utils.FetchBinary` (⚠️ not yet validated against real sample data)
- `Generic.VSCode.Extensions` (⚠️ not yet validated against real sample data)
- `HashRunKeys` (⚠️ not yet validated against real sample data)
- `IRIS.Sync.Asset`
- `Linux.Applications.Chrome.Extensions` (⚠️ not yet validated against real sample data)
- `Linux.Applications.Chrome.Extensions.Upload` (⚠️ not yet validated against real sample data)
- `Linux.Applications.Docker.Info`
- `Linux.Applications.Docker.Ps` (⚠️ not yet validated against real sample data)
- `Linux.Applications.Docker.Version`
- `Linux.Applications.WgetHSTS` (⚠️ not yet validated against real sample data)
- `Linux.Carving.SSHLogs` (⚠️ not yet validated against real sample data)
- `Linux.Collection.*`
- `Linux.Collection.CatScale`
- `Linux.Debian.AptSources/Sources`
- `Linux.Debian.AptSources/SourcesCacheFiles`
- `Linux.Debian.AptSources/SourcesFlattened`
- `Linux.Debian.GPGKeys/KeyringKeys` (⚠️ not yet validated against real sample data)
- `Linux.Debian.Packages/DebPackages`
- `Linux.Debian.Packages/Snaps`
- `Linux.Detection.AnomalousFiles`
- `Linux.Detection.BruteForce/btmp.logs`
- `Linux.Detection.BruteForce/wtmp.logs`
- `Linux.Detection.ConfluenceLogs` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CopyFail.Exploitation/Journal` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CopyFail.Exploitation/KernelLogs` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CVE20214034` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CVE20214034/AuthLogs` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CVE202514847.MongoBleed/MongoDBLogAnalysis, Linux.Detection.CVE202514847.MongoBleed/DockerMongoDBLogs` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CVE202514847.MongoBleed/RawConnectionEvents` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CVE202685706.GitLabFileRead/ExploitAttempts` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CVE202685706.GitLabFileRead/RailsApiEvidence` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CVE202685706.GitLabFileRead/TargetedFiles` (⚠️ not yet validated against real sample data)
- `Linux.Detection.CVE202685706.GitLabFileRead/VersionAssessment` (⚠️ not yet validated against real sample data)
- `Linux.Detection.Honeyfiles` (⚠️ not yet validated against real sample data)
- `Linux.Detection.IncorrectPermissions/Discrepancies`
- `Linux.Detection.MemFD/findMemFD` (⚠️ not yet validated against real sample data)
- `Linux.Detection.SSHKeyFileCmd/findSSHAuthKeyCmd` (⚠️ not yet validated against real sample data)
- `Linux.Detection.vRealizeLogInsightExploitation` (⚠️ not yet validated against real sample data)
- `Linux.Detection.Yara.Process` (⚠️ not yet validated against real sample data)
- `Linux.EBPF.Monitoring` (⚠️ not yet validated against real sample data)
- `Linux.Event.Network.Nethogs` (⚠️ not yet validated against real sample data)
- `Linux.Events.DNS` (⚠️ not yet validated against real sample data)
- `Linux.Events.EBPF` (⚠️ not yet validated against real sample data)
- `Linux.Events.EBPFEnriched` (⚠️ not yet validated against real sample data)
- `Linux.Events.HTTPConnections` (⚠️ not yet validated against real sample data)
- `Linux.Events.Journal` (⚠️ not yet validated against real sample data)
- `Linux.Events.ProcessExecutions` (⚠️ not yet validated against real sample data)
- `Linux.Events.SSHBruteforce` (⚠️ not yet validated against real sample data)
- `Linux.Events.TrackProcesses` (⚠️ not yet validated against real sample data)
- `Linux.ExtractKthread/extractKthread`
- `Linux.Forensics.EnvironmentVariables/LoginScriptsDetection`
- `Linux.Forensics.EnvironmentVariables/ModifierDetection`
- `Linux.Forensics.EnvironmentVariables/NetworkUtilsDetection`
- `Linux.Forensics.EnvironmentVariables/ScriptingDetection`
- `Linux.Forensics.ImmutableFiles` (⚠️ not yet validated against real sample data)
- `Linux.Forensics.Journal`
- `Linux.Forensics.Journal.Fields/JournalFields` (⚠️ not yet validated against real sample data)
- `Linux.Forensics.Journal.Fields/JournalFieldValues` (⚠️ not yet validated against real sample data)
- `Linux.Forensics.ProcFD/*` (DeletedFiles, DeviceFiles, RegularFiles, Sockets)
- `Linux.Forensics.RecentlyUsed/Recent Entries`
- `Linux.Forensics.Targets/*`
- `Linux.LogAnalysis.ChopChopGo` (⚠️ not yet validated against real sample data)
- `Linux.Memory.AVML`
- `Linux.Mounts`
- `Linux.Network.Nethogs` (⚠️ not yet validated against real sample data)
- `Linux.Network.Netstat.Watcher/RemoteConnectionsDiffMonitor`
- `Linux.Network.Netstat.Watcher/RemoteConnectionsSnapshot` (⚠️ not yet validated against real sample data)
- `Linux.Network.Netstat/TCP4`
- `Linux.Network.Netstat/TCP6`
- `Linux.Network.NetstatEnriched`
- `Linux.Network.NM.Connections/ConnectionConfigs`
- `Linux.Network.NM.Connections/Connections` (⚠️ not yet validated against real sample data)
- `Linux.Network.NM.Connections/DeviceStatus` (⚠️ not yet validated against real sample data)
- `Linux.Network.NM.Connections/State` (⚠️ not yet validated against real sample data)
- `Linux.Network.PacketCapture` (⚠️ not yet validated against real sample data)
- `Linux.Persistence.LdPreload` (⚠️ not yet validated against real sample data)
- `Linux.Persistence.LdPreload/Environment Variable` (⚠️ not yet validated against real sample data)
- `Linux.Proc.Arp`
- `Linux.Proc.Modules`
- `Linux.Remediation.Quarantine` (⚠️ not yet validated against real sample data)
- `Linux.Remediation.Quarantine.IPTables` (⚠️ not yet validated against real sample data)
- `Linux.RHEL.Packages` (⚠️ not yet validated against real sample data)
- `Linux.Search.FileFinder` (⚠️ not yet validated against real sample data)
- `Linux.Sigma.Base` (⚠️ not yet validated against real sample data)
- `Linux.Sigma.EBPFBase` (⚠️ not yet validated against real sample data)
- `Linux.Sigma.Triage` (⚠️ not yet validated against real sample data)
- `Linux.Ssh.AuthorizedKeys`
- `Linux.Ssh.KnownHosts`
- `Linux.Ssh.KnownHosts/HostPublicKeys`
- `Linux.Ssh.PrivateKeys` (⚠️ not yet validated against real sample data)
- `Linux.SuSE.Packages` (⚠️ not yet validated against real sample data)
- `Linux.Sys.ACPITables`
- `Linux.Sys.APTHistory` (⚠️ not yet validated against real sample data)
- `Linux.Sys.BashHistory`
- `Linux.Sys.BashShell` (⚠️ not yet validated against real sample data)
- `Linux.Sys.CPUTime`
- `Linux.Sys.Crontab/CronScripts`
- `Linux.Sys.Crontab/CronTabs` (⚠️ not yet validated against real sample data)
- `Linux.Sys.Crontab/Uploaded` (⚠️ not yet validated against real sample data)
- `Linux.Sys.Getcap`
- `Linux.Sys.Groups`
- `Linux.Sys.JournalCtl`
- `Linux.Sys.LastUserLogin`
- `Linux.Sys.LogGrep` (⚠️ not yet validated against real sample data)
- `Linux.Sys.LogHunter`
- `Linux.Sys.Maps`
- `Linux.Sys.Modinfo`
- `Linux.Sys.Pslist`
- `Linux.Sys.Services`
- `Linux.Sys.SUID`
- `Linux.Sys.SystemdTimer`
- `Linux.Sys.Users`
- `Linux.Sysinternals.Autoruns` (⚠️ not yet validated against real sample data)
- `Linux.Sysinternals.Sysmon` (⚠️ not yet validated against real sample data)
- `Linux.Sysinternals.SysmonEvent` (⚠️ not yet validated against real sample data)
- `Linux.Syslog.SSHLogin`
- `Linux.System.BashLogout`
- `Linux.System.PAM`
- `Linux.Triage.ProcessMemory` (⚠️ not yet validated against real sample data)
- `Linux.Triage.UAC/All Matches Metadata, Linux.Triage.UAC/All_Matches_Metadata` (⚠️ not yet validated against real sample data)
- `Linux.Triage.UAC/SearchGlobs` (⚠️ not yet validated against real sample data)
- `Linux.Triage.UAC/Uploads` (⚠️ not yet validated against real sample data)
- `Linux.Users.InteractiveUsers`
- `Linux.Users.RootUsers`
- `Linux.Utils.InstallDeb` (⚠️ not yet validated against real sample data)
- `Linux.Volatility.Create.Profile` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.Cache` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.Chrome.History` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.Firefox.History` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.KnowledgeC/Application Activities` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.MRU` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.NetworkUsage` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.Notes` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.Safari.Downloads/Downloads` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.Safari.History/History` (⚠️ not yet validated against real sample data)
- `MacOS.Applications.SavedState` (⚠️ not yet validated against real sample data)
- `MacOS.Collection.Aftermath` (⚠️ not yet validated against real sample data)
- `MacOS.Detection.Autoruns/crontabs` (⚠️ not yet validated against real sample data)
- `MacOS.Detection.Autoruns/LaunchAgentsDaemons` (⚠️ not yet validated against real sample data)
- `MacOS.Detection.Autoruns/LoginItems` (⚠️ not yet validated against real sample data)
- `MacOS.Detection.Autoruns/Sandboxed Loginitems` (⚠️ not yet validated against real sample data)
- `MacOS.Detection.Autoruns/ScriptingAdditions, MacOS.Detection.Autoruns/StartupItems, MacOS.Detection.Autoruns/MiscItems` (⚠️ not yet validated against real sample data)
- `MacOS.Detection.InstallHistory/Install History` (⚠️ not yet validated against real sample data)
- `MacOS.Events.InfostealerExec` (⚠️ not yet validated against real sample data)
- `MacOS.Files.FileMonitor` (⚠️ not yet validated against real sample data)
- `MacOS.Forensics.AppleDoubleZip` (⚠️ not yet validated against real sample data)
- `MacOS.Forensics.ASL` (⚠️ not yet validated against real sample data)
- `MacOS.Forensics.FSEvents` (⚠️ not yet validated against real sample data)
- `MacOS.Logs.MacMonitor` (⚠️ not yet validated against real sample data)
- `MacOS.Network.ApplicationLayerFirewall` (⚠️ not yet validated against real sample data)
- `MacOS.Network.Bluetooth` (⚠️ not yet validated against real sample data)
- `MacOS.Network.DHCP` (⚠️ not yet validated against real sample data)
- `MacOS.Network.LittleSnitch` (⚠️ not yet validated against real sample data)
- `MacOS.Network.Netstat` (⚠️ not yet validated against real sample data)
- `MacOS.Network.PacketCapture` (⚠️ not yet validated against real sample data)
- `MacOS.Network.RecentWifiNetworks` (⚠️ not yet validated against real sample data)
- `MacOS.ParallelsVM.SuspendedMemory/ParallelsMemoryFiles` (⚠️ not yet validated against real sample data)
- `MacOS.Remediation.Quarantine` (⚠️ not yet validated against real sample data)
- `MacOS.Search.FileFinder` (⚠️ not yet validated against real sample data)
- `MacOS.Sigma.BaseVQL` (⚠️ not yet validated against real sample data)
- `MacOS.Sigma.Triage` (⚠️ not yet validated against real sample data)
- `MacOS.Sys.Automator/Actions` (⚠️ not yet validated against real sample data)
- `MacOS.Sys.Automator/Workflows` (⚠️ not yet validated against real sample data)
- `MacOS.Sys.BashHistory/History` (⚠️ not yet validated against real sample data)
- `MacOS.Sys.BashHistory/Sessions` (⚠️ not yet validated against real sample data)
- `MacOS.System.Dock` (⚠️ not yet validated against real sample data)
- `MacOS.System.LocationServices` (⚠️ not yet validated against real sample data)
- `MacOS.System.Man` (⚠️ not yet validated against real sample data)
- `MacOS.System.MountedDiskImages` (⚠️ not yet validated against real sample data)
- `MacOS.System.Packages` (⚠️ not yet validated against real sample data)
- `MacOS.System.Plist` (⚠️ not yet validated against real sample data)
- `MacOS.System.QuarantineEvents` (⚠️ not yet validated against real sample data)
- `MacOS.System.TCC` (⚠️ not yet validated against real sample data)
- `MacOS.System.TimeMachine` (⚠️ not yet validated against real sample data)
- `MacOS.System.Users` (⚠️ not yet validated against real sample data)
- `MacOS.System.Wifi` (⚠️ not yet validated against real sample data)
- `MacOS.UnifiedLogHunter` (⚠️ not yet validated against real sample data)
- `Network.ExternalIpAddress`
- `PSList.VTLookup` (⚠️ not yet validated against real sample data)
- `Server.Hunts.CancelAndDelete/HuntFiles`
- `Server.Import.ArtifactExchange`
- `Server.Import.Extras`
- `Server.Orgs.NewOrg`
- `Server.Utils.CreateLinuxPackages`
- `Server.Utils.CreateMSI`
- `Server.Utils.DeleteEvents`
- `System.VFS.DownloadFile`
- `System.VFS.ListDirectory/Listing`
- `System.VFS.ListDirectory/Stats` (⚠️ not yet validated against real sample data)
- `Triage.Collection.Upload` (⚠️ not yet validated against real sample data)
- `Triage.Collection.UploadTable` (⚠️ not yet validated against real sample data)
- `Windows.ActiveDirectory.PrivilegedUsers` (⚠️ not yet validated against real sample data)
- `Windows.ADCS.CertificateAuthority.EDB` (⚠️ not yet validated against real sample data)
- `Windows.Analysis.Capa` (⚠️ not yet validated against real sample data)
- `Windows.Analysis.EvidenceOfDownload`
- `Windows.Analysis.SuspiciousWMIConsumers` (⚠️ not yet validated against real sample data)
- `Windows.Applications.AnyDesk` (⚠️ not yet validated against real sample data)
- `Windows.Applications.AnyDesk.LogParser` (⚠️ not yet validated against real sample data)
- `Windows.Applications.ChocolateyPackages` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Chrome.Cookies` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Chrome.Extensions` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Chrome.History` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Cylance` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Cylance/Exploits` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Cylance/Scripts` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Cylance/Threats` (⚠️ not yet validated against real sample data)
- `Windows.Applications.DefenderHistory` (⚠️ not yet validated against real sample data)
- `Windows.Applications.DefenderQuarantineExtract` (⚠️ not yet validated against real sample data)
- `Windows.Applications.DIEC` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Edge.Favicons` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Edge.History` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Firefox.Downloads` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Firefox.History` (⚠️ not yet validated against real sample data)
- `Windows.Applications.FreeFileSync/FileUpload` (⚠️ not yet validated against real sample data)
- `Windows.Applications.FreeFileSync/GlobalInfo` (⚠️ not yet validated against real sample data)
- `Windows.Applications.FreeFileSync/Latest Data Transfer, Windows.Applications.FreeFileSync/Latest_Data_Transfer` (⚠️ not yet validated against real sample data)
- `Windows.Applications.FTKImager` (⚠️ not yet validated against real sample data)
- `Windows.Applications.GoodSync/good_sync_account` (⚠️ not yet validated against real sample data)
- `Windows.Applications.GoodSync/sync files, Windows.Applications.GoodSync/sync_files` (⚠️ not yet validated against real sample data)
- `Windows.Applications.IISLogs` (⚠️ not yet validated against real sample data)
- `Windows.Applications.KACE_SW_Process` (⚠️ not yet validated against real sample data)
- `Windows.Applications.LECmd` (⚠️ not yet validated against real sample data)
- `Windows.Applications.MegaSync` (⚠️ not yet validated against real sample data)
- `Windows.Applications.MegaSync/LogFiles` (⚠️ not yet validated against real sample data)
- `Windows.Applications.MouseWithoutBorders/Configuration` (⚠️ not yet validated against real sample data)
- `Windows.Applications.MouseWithoutBorders/ModuleInterfaceLogs` (⚠️ not yet validated against real sample data)
- `Windows.Applications.MouseWithoutBorders/RuntimeLogs` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/AppPools` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/Carrier` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/Framework` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/Hotfixes` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/HttpProtocols` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/HttpSysPatch` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/IISPatch` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/MachineKeys` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/ShortNames` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/Sites` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/Summary` (⚠️ not yet validated against real sample data)
- `Windows.Applications.NemesIISExposure/WebConfig` (⚠️ not yet validated against real sample data)
- `Windows.Applications.OfficeMacros` (⚠️ not yet validated against real sample data)
- `Windows.Applications.OfficeMacros.MacroRaptor` (⚠️ not yet validated against real sample data)
- `Windows.Applications.OfficeServerCache` (⚠️ not yet validated against real sample data)
- `Windows.Applications.SBECmd`
- `Windows.Applications.Tailscale/Configuration` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Tailscale/Logs` (⚠️ not yet validated against real sample data)
- `Windows.Applications.Tailscale/Partial File Transfers, Windows.Applications.Tailscale/Partial_File_Transfers` (⚠️ not yet validated against real sample data)
- `Windows.Applications.TeamViewer.Incoming` (⚠️ not yet validated against real sample data)
- `Windows.Applications.WinGet/Events` (⚠️ not yet validated against real sample data)
- `Windows.Attack.ParentProcess`
- `Windows.Attack.Prefetch`
- `Windows.Attack.UnexpectedImagePath` (⚠️ not yet validated against real sample data)
- `Windows.Audit.CISCat_Lite` (⚠️ not yet validated against real sample data)
- `Windows.Audit.CISCat_Lite/CISOutput` (⚠️ not yet validated against real sample data)
- `Windows.Binary.Exports` (⚠️ not yet validated against real sample data)
- `Windows.Bulk.File` (⚠️ not yet validated against real sample data)
- `Windows.Carving.BRc4` (⚠️ not yet validated against real sample data)
- `Windows.Carving.BumbleBee` (⚠️ not yet validated against real sample data)
- `Windows.Carving.CobaltStrike` (⚠️ not yet validated against real sample data)
- `Windows.Carving.Evtx` (⚠️ not yet validated against real sample data)
- `Windows.Carving.Evtx/UploadRecostruction` (⚠️ not yet validated against real sample data)
- `Windows.Carving.Qakbot` (⚠️ not yet validated against real sample data)
- `Windows.Carving.SquirrelWaffle` (⚠️ not yet validated against real sample data)
- `Windows.Carving.SystemBC` (⚠️ not yet validated against real sample data)
- `Windows.Carving.USN` (⚠️ not yet validated against real sample data)
- `Windows.Collectors.File/All Matches Metadata`
- `Windows.Collectors.File/Uploads` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Amcache`
- `Windows.Detection.BinaryHunter`
- `Windows.Detection.BinaryRename`
- `Windows.Detection.BruteRatel` (⚠️ not yet validated against real sample data)
- `Windows.Detection.EnvironmentVariables` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ForwardedImports` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Honeyfiles` (⚠️ not yet validated against real sample data)
- `Windows.Detection.HttpSysListeners/QueueHandles` (⚠️ not yet validated against real sample data)
- `Windows.Detection.HttpSysListeners/RequestQueues` (⚠️ not yet validated against real sample data)
- `Windows.Detection.HyperV` (⚠️ not yet validated against real sample data)
- `Windows.Detection.HyperV/Microsoft-Windows-Hyper-V-VMMS-Admin, Windows.Detection.HyperV/Microsoft_Windows_Hyper_V_VMMS_Admin` (⚠️ not yet validated against real sample data)
- `Windows.Detection.HyperV/Microsoft-Windows-VHDMP-Operational, Windows.Detection.HyperV/Microsoft_Windows_VHDMP_Operational` (⚠️ not yet validated against real sample data)
- `Windows.Detection.IdatLoader` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Impersonation` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ISOMount` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Keylogger` (⚠️ not yet validated against real sample data)
- `Windows.Detection.LOLBins` (⚠️ not yet validated against real sample data)
- `Windows.Detection.LotusBlossom.Chrysalis` (⚠️ not yet validated against real sample data)
- `Windows.Detection.LotusBlossom.Chrysalis/Chrysalis network indicators, Windows.Detection.LotusBlossom.Chrysalis/Chrysalis_network_indicators` (⚠️ not yet validated against real sample data)
- `Windows.Detection.LotusBlossom.Chrysalis/Disk YARA, Windows.Detection.LotusBlossom.Chrysalis/Disk_YARA` (⚠️ not yet validated against real sample data)
- `Windows.Detection.LotusBlossom.Chrysalis/Suspicious files, Windows.Detection.LotusBlossom.Chrysalis/Suspicious_files` (⚠️ not yet validated against real sample data)
- `Windows.Detection.LotusBlossom.Chrysalis/Warbird clipc.dll, Windows.Detection.LotusBlossom.Chrysalis/Warbird_clipc.dll` (⚠️ not yet validated against real sample data)
- `Windows.Detection.MagicWeb` (⚠️ not yet validated against real sample data)
- `Windows.Detection.MagicWeb/BinaryPayload` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Malfind`
- `Windows.Detection.MoveIt/Evtx` (⚠️ not yet validated against real sample data)
- `Windows.Detection.MoveIt/Yara` (⚠️ not yet validated against real sample data)
- `Windows.Detection.MsdtFollina` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Mutants/Handles`
- `Windows.Detection.Mutants/ObjectTree` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/AccountsAndPersistence` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/AspNetErrors` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/AuthBypassLogs` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/CodeGenYara` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/CompiledPages` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/Crashes` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/IIS2BleedLogs` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/IISModules` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/LiveProcesses` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/NemesIISLogs` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/Network` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/PowerShellEvents` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/ProcessEvents` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/TempFiles` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/UsnJournal` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/ViewStateEvents` (⚠️ not yet validated against real sample data)
- `Windows.Detection.NemesIIS/WebShells` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Network.Changed` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Ntdsutil` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Onenote` (⚠️ not yet validated against real sample data)
- `Windows.Detection.PipeHunter` (⚠️ not yet validated against real sample data)
- `Windows.Detection.PrefetchHunter` (⚠️ not yet validated against real sample data)
- `Windows.Detection.PrintNightmare` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ProcessCreation` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ProxyHunter` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ProxyHunter/ActiveConnections` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ProxyHunter/PortProxy` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ProxyLogon.ProxyShell` (⚠️ not yet validated against real sample data)
- `Windows.Detection.PsexecService` (⚠️ not yet validated against real sample data)
- `Windows.Detection.PsexecService.Kill` (⚠️ not yet validated against real sample data)
- `Windows.Detection.PublicIP` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ReflectedAssemblies` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ReflectedAssemblies/Module Methods` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Registry` (⚠️ not yet validated against real sample data)
- `Windows.Detection.RemoteIconForcedAuth` (⚠️ not yet validated against real sample data)
- `Windows.Detection.ScmanagerBackdoor` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Service.Upload` (⚠️ not yet validated against real sample data)
- `Windows.Detection.SmoothOperator` (⚠️ not yet validated against real sample data)
- `Windows.Detection.SmoothOperator/AMCache` (⚠️ not yet validated against real sample data)
- `Windows.Detection.SmoothOperator/VAD - 3CX process` (⚠️ not yet validated against real sample data)
- `Windows.Detection.SysAid/Disk.Ntfs` (⚠️ not yet validated against real sample data)
- `Windows.Detection.SysAid/Evtx.Defender, Windows.Detection.SysAid/Evtx.NetworkIOC, Windows.Detection.SysAid/Evtx.Powershell` (⚠️ not yet validated against real sample data)
- `Windows.Detection.SysAid/Forensic.Usn` (⚠️ not yet validated against real sample data)
- `Windows.Detection.SysAid/Yara.Process` (⚠️ not yet validated against real sample data)
- `Windows.Detection.TeamViewerLanguage` (⚠️ not yet validated against real sample data)
- `Windows.Detection.TemplateInjection` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Termsrv/Services` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Termsrv/VAD` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Termsrv/Yara.NTFS` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Thumbdrives.List` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Thumbdrives.OfficeKeywords` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Thumbdrives.OfficeMacros` (⚠️ not yet validated against real sample data)
- `Windows.Detection.UnattendXML` (⚠️ not yet validated against real sample data)
- `Windows.Detection.USBYara` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Usn` (⚠️ not yet validated against real sample data)
- `Windows.Detection.WMIProcessCreation` (⚠️ not yet validated against real sample data)
- `Windows.Detection.WonkaVision/RunWonkaVison` (⚠️ not yet validated against real sample data)
- `Windows.Detection.WS_FTP/Evtx` (⚠️ not yet validated against real sample data)
- `Windows.Detection.WS_FTP/Yara` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Yara.Device` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Yara.NTFS` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Yara.PhysicalMemory` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Yara.Process` (⚠️ not yet validated against real sample data)
- `Windows.Detection.Yara.UEFI` (⚠️ not yet validated against real sample data)
- `Windows.Detection.YaraX.Glob` (⚠️ not yet validated against real sample data)
- `Windows.ESET.Logs/Antivirus` (⚠️ not yet validated against real sample data)
- `Windows.ESET.Logs/BlockedFiles` (⚠️ not yet validated against real sample data)
- `Windows.ESET.Logs/DeviceControl` (⚠️ not yet validated against real sample data)
- `Windows.ESET.Logs/FilteredWebsites` (⚠️ not yet validated against real sample data)
- `Windows.ESET.Logs/Firewall` (⚠️ not yet validated against real sample data)
- `Windows.ESET.Logs/HIPS` (⚠️ not yet validated against real sample data)
- `Windows.ETW.AMSI` (⚠️ not yet validated against real sample data)
- `Windows.ETW.DetectProcessSpoofing` (⚠️ not yet validated against real sample data)
- `Windows.ETW.DNS` (⚠️ not yet validated against real sample data)
- `Windows.ETW.DNSOfflineCollector` (⚠️ not yet validated against real sample data)
- `Windows.ETW.DNSQueriesServer` (⚠️ not yet validated against real sample data)
- `Windows.ETW.DotNetRundown` (⚠️ not yet validated against real sample data)
- `Windows.ETW.EdgeURLs` (⚠️ not yet validated against real sample data)
- `Windows.ETW.ETWSessions` (⚠️ not yet validated against real sample data)
- `Windows.ETW.KernelFile` (⚠️ not yet validated against real sample data)
- `Windows.ETW.KernelNetwork` (⚠️ not yet validated against real sample data)
- `Windows.ETW.KernelProcess` (⚠️ not yet validated against real sample data)
- `Windows.ETW.Monitoring` (⚠️ not yet validated against real sample data)
- `Windows.ETW.Powershell` (⚠️ not yet validated against real sample data)
- `Windows.ETW.Registry` (⚠️ not yet validated against real sample data)
- `Windows.ETW.ScreenshotTaken` (⚠️ not yet validated against real sample data)
- `Windows.ETW.ViewSessions` (⚠️ not yet validated against real sample data)
- `Windows.ETW.WMIEventing` (⚠️ not yet validated against real sample data)
- `Windows.ETW.WMIProcessCreate` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.AlternateLogon` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Aurora` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Bitsadmin` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Chainsaw` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Cleared` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.CondensedAccountUsage` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.DHCP/AssignedDHCP, Windows.EventLogs.DHCP/RejectedDHCP` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Evtx`
- `Windows.EventLogs.EvtxHunter` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.ExplicitLogon` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Hayabusa/Results`
- `Windows.EventLogs.Hayabusa/Upload` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Kerberoasting` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.LogonSessions`
- `Windows.EventLogs.Modifications/Channels` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Modifications/Providers` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.MoveIt` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.PowershellModule` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.PowershellScriptblock` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.RDPAuth` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.RDPClientActivity` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.RecordIDCheck` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.RemoteAccessVPN/NPS Server` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.RemoteAccessVPN/VPN Clients` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.RemoteAccessVPN/VPN Server` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.RPCFirewall` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.ScheduledTasks` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.ServiceCreationComspec/ServiceCreation` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Symantec` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.SysmonProcessEnriched.yaml` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Telerik` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.WonkaVision` (⚠️ not yet validated against real sample data)
- `Windows.EventLogs.Zircolite` (⚠️ not yet validated against real sample data)
- `Windows.Events.EventLogModifications` (⚠️ not yet validated against real sample data)
- `Windows.Events.Kerberoasting/Kerberoasting` (⚠️ not yet validated against real sample data)
- `Windows.Events.Mutants` (⚠️ not yet validated against real sample data)
- `Windows.Events.ProcessCreation` (⚠️ not yet validated against real sample data)
- `Windows.Events.ServiceCreation` (⚠️ not yet validated against real sample data)
- `Windows.Events.SysmonArchiveMonitor` (⚠️ not yet validated against real sample data)
- `Windows.Events.SysmonRegistry` (⚠️ not yet validated against real sample data)
- `Windows.Events.Trackaccount` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.AdvancedPortScanner/AdvancedPortScanner` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.AdvancedPortScanner/State` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Amcache/File` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Amcache/Generic` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Amcache/InventoryApplication` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Amcache/InventoryApplicationFile`
- `Windows.Forensics.Amcache/InventoryApplicationShortcut` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Amcache/InventoryDeviceContainer` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Amcache/InventoryDevicePnp`
- `Windows.Forensics.Amcache/InventoryDriverBinary`
- `Windows.Forensics.Amcache/InventoryDriverPackage` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Amcache/Programs` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.AngryIPScanner` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Bam`
- `Windows.Forensics.BitLocker/ManagementEvents` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.BitLocker/Policies` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.BitLocker/VolumeStatus` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.BITS/Files` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.BITS/Jobs` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.BITS/Upload` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.CBS/DismOperations` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.CBS/FeatureChanges` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.CBS/PackageChanges` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.CertUtil`
- `Windows.Forensics.Clipboard`
- `Windows.Forensics.FilenameSearch`
- `Windows.Forensics.FileZilla/FileZilla` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.FileZilla/Queue_SQLITE3` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.FileZilla/RecentServers` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.JumpLists`
- `Windows.Forensics.Jumplists_JLECmd` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Lnk`
- `Windows.Forensics.LocalHashes.Usn` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.MPLog/Blocks` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.MPLog/Lines` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.MPLog/Uploads` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.NotepadParser/TabState` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.NotepadParser/WindowState` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.NotificationsDatabase` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.OneNoteHunt/FileSummary` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.OneNoteHunt/ImageSignatureHits` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.OneNoteHunt/KeywordHits` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.PartitionTable`
- `Windows.Forensics.Prefetch`
- `Windows.Forensics.Pst` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.RDPCache/Parsed` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.RDPCache/TargetFiles`
- `Windows.Forensics.Recall/ImageSnapshots` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Recall/StorageValidation` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Recall/TextSearch` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Recall/WindowCaptures` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.RecentApps` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.RecentFileCache` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.RecycleBin`
- `Windows.Forensics.SAM.Enriched/AccountPolicy` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SAM.Enriched/Aliases` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SAM.Enriched/GroupMembers` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SAM.Enriched/Groups` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SAM.Enriched/MachineSID` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SAM.Enriched/Users` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SAM/CreateTimes`
- `Windows.Forensics.SAM/Parsed` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Shellbags`
- `Windows.Forensics.SoftPerfectNetworkScanner` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SolarwindsSunburst` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SRUM/Application Resource Usage` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SRUM/Execution Stats`
- `Windows.Forensics.SRUM/Network Connections` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SRUM/Network Usage` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.SRUM/SruDbIdMapTable` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.TabState` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.ThumbCache` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Timeline`
- `Windows.Forensics.UEFI`
- `Windows.Forensics.UEFI.BootApplication` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.UEFI.BootApplication/AllParsed` (⚠️ not yet validated against real sample data)
- `Windows.Forensics.Usn`
- `Windows.Generic.Internet.BlockAccess` (⚠️ not yet validated against real sample data)
- `Windows.Hayabusa.Monitoring` (⚠️ not yet validated against real sample data)
- `Windows.Hayabusa.Rules`
- `Windows.Hunter.Yara.LOLDrivers/MalwareYaraRule` (⚠️ not yet validated against real sample data)
- `Windows.Hunter.Yara.LOLDrivers/VulnerabilityYaraRule` (⚠️ not yet validated against real sample data)
- `Windows.Install.Wazuh.Agent/Install` (⚠️ not yet validated against real sample data)
- `Windows.Kerberos.GoldenTicketTriage/CacheTickets` (⚠️ not yet validated against real sample data)
- `Windows.Kerberos.GoldenTicketTriage/SessionTickets` (⚠️ not yet validated against real sample data)
- `Windows.LastDomainUsers` (⚠️ not yet validated against real sample data)
- `Windows.Memory.Acquisition` (⚠️ not yet validated against real sample data)
- `Windows.Memory.DotnetDumper` (⚠️ not yet validated against real sample data)
- `Windows.Memory.DotnetDumper/Modules` (⚠️ not yet validated against real sample data)
- `Windows.Memory.DotnetDumper/PatchDetection` (⚠️ not yet validated against real sample data)
- `Windows.Memory.HollowsHunter/Output` (⚠️ not yet validated against real sample data)
- `Windows.Memory.HollowsHunter/Summary` (⚠️ not yet validated against real sample data)
- `Windows.Memory.HollowsHunter/Uploads` (⚠️ not yet validated against real sample data)
- `Windows.Memory.InjectedThreadEx` (⚠️ not yet validated against real sample data)
- `Windows.Memory.InjectedThreadEx/RawResults` (⚠️ not yet validated against real sample data)
- `Windows.Memory.Intezer` (⚠️ not yet validated against real sample data)
- `Windows.Memory.Mem2Disk` (⚠️ not yet validated against real sample data)
- `Windows.Memory.PEDump` (⚠️ not yet validated against real sample data)
- `Windows.Memory.ProcessDump` (⚠️ not yet validated against real sample data)
- `Windows.Memory.ProcessInfo` (⚠️ not yet validated against real sample data)
- `Windows.MobaXterm.Passwords` (⚠️ not yet validated against real sample data)
- `Windows.Monitor.USBPlugIn` (⚠️ not yet validated against real sample data)
- `Windows.Monitoring.PrintNightmare` (⚠️ not yet validated against real sample data)
- `Windows.Mounted.Mass.Storage` (⚠️ not yet validated against real sample data)
- `Windows.Network.ArpCache`
- `Windows.Network.InterfaceAddresses`
- `Windows.Network.ListeningPorts`
- `Windows.Network.Netstat`
- `Windows.Network.NetstatEnriched/Netstat`
- `Windows.Network.PacketCapture` (⚠️ not yet validated against real sample data)
- `Windows.NTFS.ADSHunter`
- `Windows.NTFS.ExtendedAttributes` (⚠️ not yet validated against real sample data)
- `Windows.NTFS.I30/AnalyzeI30` (⚠️ not yet validated against real sample data)
- `Windows.NTFS.MFT`
- `Windows.NTFS.MFT.HiveNightmare` (⚠️ not yet validated against real sample data)
- `Windows.NTFS.Recover/Upload` (⚠️ not yet validated against real sample data)
- `Windows.NTFS.Timestomp` (⚠️ not yet validated against real sample data)
- `Windows.Office.MRU` (⚠️ not yet validated against real sample data)
- `Windows.Packs.LateralMovement/AlternateLogon`
- `Windows.Packs.Persistence/Startup Items`
- `Windows.Packs.Persistence/WMI Event Filters` (⚠️ not yet validated against real sample data)
- `Windows.Persistence.Debug` (⚠️ not yet validated against real sample data)
- `Windows.Persistence.PermanentWMIEvents`
- `Windows.Persistence.PowershellProfile` (⚠️ not yet validated against real sample data)
- `Windows.Persistence.PowershellRegistry` (⚠️ not yet validated against real sample data)
- `Windows.Persistence.VscodeTasks` (⚠️ not yet validated against real sample data)
- `Windows.Persistence.Wow64cpu` (⚠️ not yet validated against real sample data)
- `Windows.Registry.AppCompatCache` (⚠️ not yet validated against real sample data)
- `Windows.Registry.AteraNetworks` (⚠️ not yet validated against real sample data)
- `Windows.Registry.BackupRestore` (⚠️ not yet validated against real sample data)
- `Windows.Registry.Bulk.ComputerName` (⚠️ not yet validated against real sample data)
- `Windows.Registry.CapabilityAccessManager` (⚠️ not yet validated against real sample data)
- `Windows.Registry.COMAutoApprovalList` (⚠️ not yet validated against real sample data)
- `Windows.Registry.CortexEDRDisabled` (⚠️ not yet validated against real sample data)
- `Windows.Registry.CVE_2021_40444` (⚠️ not yet validated against real sample data)
- `Windows.Registry.DefenderConfig` (⚠️ not yet validated against real sample data)
- `Windows.Registry.Domain` (⚠️ not yet validated against real sample data)
- `Windows.Registry.EnabledMacro` (⚠️ not yet validated against real sample data)
- `Windows.Registry.EnableUnsafeClientMailRules` (⚠️ not yet validated against real sample data)
- `Windows.Registry.HiddenUsers` (⚠️ not yet validated against real sample data)
- `Windows.Registry.HVCI` (⚠️ not yet validated against real sample data)
- `Windows.Registry.MountPoints2` (⚠️ not yet validated against real sample data)
- `Windows.Registry.NetshHelperDLLs` (⚠️ not yet validated against real sample data)
- `Windows.Registry.NTUser`
- `Windows.Registry.NTUser.Upload` (⚠️ not yet validated against real sample data)
- `Windows.Registry.PortProxy/PortProxy` (⚠️ not yet validated against real sample data)
- `Windows.Registry.PrintNightmare` (⚠️ not yet validated against real sample data)
- `Windows.Registry.PuttyHostKeys` (⚠️ not yet validated against real sample data)
- `Windows.Registry.RDP/Mru` (⚠️ not yet validated against real sample data)
- `Windows.Registry.RDP/Servers` (⚠️ not yet validated against real sample data)
- `Windows.Registry.RecentDocs` (⚠️ not yet validated against real sample data)
- `Windows.Registry.ScheduledTasks`
- `Windows.Registry.Sysinternals.Eulacheck/RegistryAPI, Windows.Registry.Sysinternals.Eulacheck/RawRegistry`
- `Windows.Registry.TaskCache` (⚠️ not yet validated against real sample data)
- `Windows.Registry.TaskCache.HiddenTasks` (⚠️ not yet validated against real sample data)
- `Windows.Registry.UserAssist`
- `Windows.Registry.WDigest` (⚠️ not yet validated against real sample data)
- `Windows.Remediation.Glob` (⚠️ not yet validated against real sample data)
- `Windows.Remediation.KillProcess` (⚠️ not yet validated against real sample data)
- `Windows.Remediation.PrintSpooler` (⚠️ not yet validated against real sample data)
- `Windows.Remediation.Process` (⚠️ not yet validated against real sample data)
- `Windows.Remediation.Quarantine` (⚠️ not yet validated against real sample data)
- `Windows.Remediation.Registry` (⚠️ not yet validated against real sample data)
- `Windows.Remediation.ScheduledTasks` (⚠️ not yet validated against real sample data)
- `Windows.Remediation.Sinkhole` (⚠️ not yet validated against real sample data)
- `Windows.Scanner.Yara.Parsed` (⚠️ not yet validated against real sample data)
- `Windows.Search.FileFinder` (⚠️ not yet validated against real sample data)
- `Windows.Search.SMBFileFinder` (⚠️ not yet validated against real sample data)
- `Windows.Search.VSS` (⚠️ not yet validated against real sample data)
- `Windows.Search.WSLFileFinder` (⚠️ not yet validated against real sample data)
- `Windows.Search.Yara` (⚠️ not yet validated against real sample data)
- `Windows.Services.Hijacking` (⚠️ not yet validated against real sample data)
- `Windows.Sigma.Base` (⚠️ not yet validated against real sample data)
- `Windows.Sigma.BaseEvents` (⚠️ not yet validated against real sample data)
- `Windows.Sigma.BaseVQL` (⚠️ not yet validated against real sample data)
- `Windows.Sigma.ETWBase` (⚠️ not yet validated against real sample data)
- `Windows.Sigma.EventLogs` (⚠️ not yet validated against real sample data)
- `Windows.Sigma.Triage` (⚠️ not yet validated against real sample data)
- `Windows.Ssh.AuthorizedKeys/Admin Keys` (⚠️ not yet validated against real sample data)
- `Windows.Ssh.AuthorizedKeys/User Keys` (⚠️ not yet validated against real sample data)
- `Windows.Sys.AllUsers` (⚠️ not yet validated against real sample data)
- `Windows.Sys.AppcompatShims` (⚠️ not yet validated against real sample data)
- `Windows.Sys.BitLocker` (⚠️ not yet validated against real sample data)
- `Windows.Sys.CertificateAuthorities` (⚠️ not yet validated against real sample data)
- `Windows.Sys.DiskInfo` (⚠️ not yet validated against real sample data)
- `Windows.Sys.Drivers/RunningDrivers` (⚠️ not yet validated against real sample data)
- `Windows.Sys.Drivers/SignedDrivers` (⚠️ not yet validated against real sample data)
- `Windows.Sys.FirewallRules`
- `Windows.Sys.Interfaces`
- `Windows.Sys.LoggedInUsers` (⚠️ not yet validated against real sample data)
- `Windows.Sys.PhysicalMemoryRanges` (⚠️ not yet validated against real sample data)
- `Windows.Sys.Programs` (⚠️ not yet validated against real sample data)
- `Windows.Sys.StartupItems`
- `Windows.Sys.Users`
- `Windows.Sysinternals.Autoruns`
- `Windows.Sysinternals.Autoruns.Filtered` (⚠️ not yet validated against real sample data)
- `Windows.Sysinternals.PSShutdown` (⚠️ not yet validated against real sample data)
- `Windows.Sysinternals.SysmonArchive` (⚠️ not yet validated against real sample data)
- `Windows.Sysinternals.SysmonLogForward` (⚠️ not yet validated against real sample data)
- `Windows.System.AccessControlList` (⚠️ not yet validated against real sample data)
- `Windows.System.AppCompatPCA`
- `Windows.System.AppCompatPCAExtend/AppLaunchDic` (⚠️ not yet validated against real sample data)
- `Windows.System.AppCompatPCAExtend/GeneralDB` (⚠️ not yet validated against real sample data)
- `Windows.System.AuditPolicy` (⚠️ not yet validated against real sample data)
- `Windows.System.AutoLoggerDiagtrackListener` (⚠️ not yet validated against real sample data)
- `Windows.System.BinaryVersion` (⚠️ not yet validated against real sample data)
- `Windows.System.CatFiles` (⚠️ not yet validated against real sample data)
- `Windows.System.CmdShell` (⚠️ not yet validated against real sample data)
- `Windows.System.CriticalServices` (⚠️ not yet validated against real sample data)
- `Windows.System.DLLs` (⚠️ not yet validated against real sample data)
- `Windows.System.DNSCache` (⚠️ not yet validated against real sample data)
- `Windows.System.DomainRole` (⚠️ not yet validated against real sample data)
- `Windows.System.Handles` (⚠️ not yet validated against real sample data)
- `Windows.System.HostsFile` (⚠️ not yet validated against real sample data)
- `Windows.System.IsClrProcess` (⚠️ not yet validated against real sample data)
- `Windows.System.LocalAdmins`
- `Windows.System.PowerEfficiencyDiagnostics` (⚠️ not yet validated against real sample data)
- `Windows.System.PowerShell` (⚠️ not yet validated against real sample data)
- `Windows.System.Powershell.ISEAutoSave` (⚠️ not yet validated against real sample data)
- `Windows.System.Powershell.ISEAutoSave/UserConfig` (⚠️ not yet validated against real sample data)
- `Windows.System.Powershell.ModuleAnalysisCache`
- `Windows.System.Powershell.PSReadline`
- `Windows.System.PrinterDriver` (⚠️ not yet validated against real sample data)
- `Windows.System.PrinterDriver/BinaryCheck` (⚠️ not yet validated against real sample data)
- `Windows.System.Pslist`
- `Windows.System.Recall.AllWindowEvents` (⚠️ not yet validated against real sample data)
- `Windows.System.Recall.WindowCaptureEvent` (⚠️ not yet validated against real sample data)
- `Windows.System.RootCAStore` (⚠️ not yet validated against real sample data)
- `Windows.System.Services`
- `Windows.System.Services.SliverPsexec/Sliver PsExec - Service Installed Event Log` (⚠️ not yet validated against real sample data)
- `Windows.System.Services.SliverPsexec/Sliver PsExec - Services Registry Key` (⚠️ not yet validated against real sample data)
- `Windows.System.Shares`
- `Windows.System.Signers` (⚠️ not yet validated against real sample data)
- `Windows.System.SVCHost` (⚠️ not yet validated against real sample data)
- `Windows.System.TaskScheduler/Analysis`
- `Windows.System.Threads` (⚠️ not yet validated against real sample data)
- `Windows.System.UntrustedBinaries` (⚠️ not yet validated against real sample data)
- `Windows.System.VAD` (⚠️ not yet validated against real sample data)
- `Windows.System.VBScript` (⚠️ not yet validated against real sample data)
- `Windows.System.WindowsErrorReporting/AppCrashReport` (⚠️ not yet validated against real sample data)
- `Windows.System.WindowsErrorReporting/WERInternalMetadata` (⚠️ not yet validated against real sample data)
- `Windows.System.WindowsErrorReporting/WERProcessTree` (⚠️ not yet validated against real sample data)
- `Windows.System.WMIProviders`
- `Windows.System.WMIQuery`
- `Windows.Timeline.MFT`
- `Windows.Timeline.Prefetch`
- `Windows.Timeline.Prefetch.Improved` (⚠️ not yet validated against real sample data)
- `Windows.Timeline.Registry.RunMRU` (⚠️ not yet validated against real sample data)
- `Windows.Triage.HighValueMemory` (⚠️ not yet validated against real sample data)
- `Windows.Triage.ScreenConnect/Files` (⚠️ not yet validated against real sample data)
- `Windows.Triage.ScreenConnect/SecurityEvents` (⚠️ not yet validated against real sample data)
- `Windows.Triage.ScreenConnect/UserXml` (⚠️ not yet validated against real sample data)
- `Windows.Triage.ScreenConnect/Webshells` (⚠️ not yet validated against real sample data)
- `Windows.Triage.ScreenConnect/WebshellsUsn` (⚠️ not yet validated against real sample data)
- `Windows.Triage.SDS` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Sysmon` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Targets/AdaptiveScheduledTasks_Commands, Windows.KapeFiles.Targets/AdaptiveScheduledTasks_Commands` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Targets/AdaptiveServices_Executables, Windows.KapeFiles.Targets/AdaptiveServices_Executables` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Targets/All Matches Metadata, Windows.Triage.Targets/All_Matches_Metadata, Windows.KapeFiles.Targets/All Matches Metadata, Windows.KapeFiles.Targets/All_Matches_Metadata` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Targets/LnkTargets_Targets, Windows.KapeFiles.Targets/LnkTargets_Targets` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Targets/Netstat_NetstatEnriched, Windows.KapeFiles.Targets/Netstat_NetstatEnriched` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Targets/PrefetchBinaries_Executables, Windows.KapeFiles.Targets/PrefetchBinaries_Executables` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Targets/PsList_From_Pslist, Windows.KapeFiles.Targets/PsList_From_Pslist` (⚠️ not yet validated against real sample data)
- `Windows.Triage.Targets/SearchGlobs, Windows.KapeFiles.Targets/SearchGlobs`
- `Windows.Triage.Targets/Uploads, Windows.KapeFiles.Targets/Uploads` (⚠️ not yet validated against real sample data)
- `Windows.Utils.DefenderExclusion/InitialExclusions` (⚠️ not yet validated against real sample data)
- `Windows.Veeam.RestorePoints.BackupFiles` (⚠️ not yet validated against real sample data)
- `Windows.Veeam.RestorePoints.MetadataFiles` (⚠️ not yet validated against real sample data)
- `Windows.Vhdx.Sys.Users` (⚠️ not yet validated against real sample data)
- `Windows.Vhdx.VirtualClientRemover` (⚠️ not yet validated against real sample data)
- `Windows.Vhdx.VirtualClientRunner` (⚠️ not yet validated against real sample data)
- `Windows.WinSCP.Passwords` (⚠️ not yet validated against real sample data)

## Quick Start

1. **One-time setup:** Execute `Ingress_Setup_RawVelociraptorEvents.kql` against your Azure Data Explorer cluster
2. **Deploy mappings:** Execute `all_mappings.kql` against your cluster
3. **Ingest data:** Send Velociraptor output to `RawVelociraptorEvents` table
4. **Query:** Data automatically routes to artifact-specific tables (e.g., `WindowsForensicsPrefetch`, `LinuxSysPslist`)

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
4. Build: `./helper_scripts/combine_mappings.sh`
5. Deploy: Execute updated `all_mappings.kql` against cluster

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

## Analysis Functions

Pre-built KQL functions for cross-artifact analysis. Located in `analysis/`. Deployed as part of `all_mappings.kql`.

### `WindowsSupertimeline` — `analysis/Windows.Supertimeline.Timeline.kql`

Unions ~40 Windows artifact tables into a single chronological timeline.

```kusto
WindowsSupertimeline(ago(7d), now())
WindowsSupertimeline(ago(7d), now(), targetHostname="DESKTOP-ABC")
WindowsSupertimeline(ago(7d), now(), filterEventCategory="Execution,Persistence")
WindowsSupertimeline(ago(7d), now(), filterUser="admin", filterDescription="mimikatz")
```

Parameters: `startTime`, `endTime`, `targetHostname`, `targetOrg`, `filterEventCategory`, `filterEventType`, `filterPath`, `filterUser`, `filterDescription`

Companion: `WindowsSupertimelineSchema()` — lists all EventCategory/EventType/SourceTable combinations.

### `WindowsPersistenceOverview` — `analysis/Windows.Persistence.Overview.kql`

Unions all persistence snapshot tables into a normalized view with automated suspicion flagging.

Sources: Autoruns, ScheduledTask, StartupItem, WMISubscription, WMIProvider, LocalAccount, LocalAdmin

```kusto
WindowsPersistenceOverview("DESKTOP-ABC")
WindowsPersistenceOverview("DESKTOP-ABC", filterType="ScheduledTask")
WindowsPersistenceOverview("DESKTOP-ABC", filterType="LocalAccount,LocalAdmin")
WindowsPersistenceOverview("", targetOrg="CaseOrg1")
```

Suspicion flags (in the `Suspicious` column): `Unsigned`, `NoMetadata`, `SuspiciousPath`, `EncodedCommand`, `LOLBin`, `WMISubscription`, `NonStandardTask`, `ElevatedUserPath`, `NeverLoggedIn`, `DisabledWithHash`

Companion: `WindowsPersistenceOverviewSchema()` — lists all PersistenceType values and their source tables.

### `ApplyTimelineBaseline` — `analysis/Windows.Supertimeline.Baseline.kql`

Post-processing invoke function for noise reduction on Supertimeline results. Adds an `IsBaseline` column; filter it out for a clean timeline. Rule data is stored in the ADX lookup table `BaselineRules`, populated separately from a private source — not included in this repo.

```kusto
// Materialise once, then apply filters cheaply on the cached result
.set stored_query_result Timeline_Host1 with (expiresAfter=7d) <|
    WindowsSupertimeline(datetime(2026-03-20), datetime(2026-03-27), targetHostname="HOST1")

// Noise-free view (baseline removed)
stored_query_result("Timeline_Host1") | invoke ApplyTimelineBaseline() | where not(IsBaseline)

// Complete raw view (no invoke = no filtering)
stored_query_result("Timeline_Host1") | order by EventTime asc
```

**Rule schema** (`BaselineRules` CSV columns):

| Column | Description | Valid values |
|---|---|---|
| `RuleId` | Unique integer | 1, 2, 3… |
| `RuleName` | Human-readable label | Any string |
| `Scope` | Target function | `Supertimeline` |
| `EventCategory` | Scoping filter | Empty = all categories |
| `EventType` | Scoping filter | Empty = all types |
| `Column1` | Primary match column | `Path`, `Description`, `Details`, `User`, `Hash`, `SourceArtifact` |
| `Mode1` | Primary match operator | `has`, `contains`, `==`, `startswith` |
| `Value1` | Primary match value | Any string |
| `Column2` | Second condition column (AND logic) | Same as Column1, or empty |
| `Mode2` | Second condition operator | Same as Mode1, or empty |
| `Value2` | Second condition value | Any string, or empty |
| `IsEnabled` | Toggle without deleting | `true`, `false` |

**Rule examples:**
```csv
RuleId,RuleName,Scope,EventCategory,EventType,Column1,Mode1,Value1,Column2,Mode2,Value2,IsEnabled
1,SRUM_svchost,Supertimeline,Execution,SRUMExecution,Path,has,svchost.exe,,,,true
2,Prefetch_System32,Supertimeline,Execution,PrefetchHit,Path,startswith,C:\Windows\System32\,,,,true
3,WinUpdate_Detail,Supertimeline,EventLog,EvtxEvent,Description,has,Windows Update,Details,has,WindowsUpdateClient,true
```

**Rule management helpers** (`analysis/Windows.Supertimeline.RuleHelpers.kql`):
- `TestBaselineRule("storedResult", "Path", "has", "svchost.exe", "Execution", "SRUMExecution")` — preview which rows a candidate rule would filter
- `BaselineRulesSummary()` — rule statistics by scope and column

**Loading rules from Azure Blob Storage** (Phase 2 deployment):
```kusto
.set-or-replace BaselineRules <|
externaldata(RuleId:int, RuleName:string, Scope:string, EventCategory:string, EventType:string,
             Column1:string, Mode1:string, Value1:string, Column2:string, Mode2:string,
             Value2:string, IsEnabled:bool)
[h@"https://yourstorage.blob.core.windows.net/rules/baseline_rules.csv;SAS_TOKEN"]
with (format="csv", ignoreFirstRecord=true)
```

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

