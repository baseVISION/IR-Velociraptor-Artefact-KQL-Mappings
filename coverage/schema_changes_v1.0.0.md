# Schema changes in v1.0.0

Compared with the last published state of `main` before v1.0.0 (commit e3d2f13, 199 tables). Every case uses a new
ADX database, so no data migration is needed; this list is for saved queries, workbooks and baseline rules that use
the old names. Tables that are new in v1.0.0 are not listed.

## Removed tables (merged)

| Old table | Use instead |
|---|---|
| `ServerImportArtifactExchange` | `ServerImportArtifactBundle` (Server.Import.ArtifactExchange is routed there) |
| `WindowsCollectorsFileAllMatchesMetadata` | `GenericCollectorsFileAllMatchesMetadata` |
| `WindowsCollectorsFileUploads` | `GenericCollectorsFileUploads` |
| `WindowsNetworkInterfaceAddresses` | `GenericNetworkInterfaceAddresses` |
| `WindowsPacksLateralMovementAlternateLogon` | `WindowsEventLogsAlternateLogon` |
| `WindowsPacksPersistenceStartupItems` | `WindowsSysStartupItems` |
| `WindowsPacksPersistenceWMIEventFilters` | `WindowsPersistencePermanentWMIEvents` |
| `WindowsRegistrySysinternalsEulacheckRegistryAPI` | `WindowsRegistrySysinternalsEulacheck` (RegistryAPI and RawRegistry sources in one table) |

## Changed columns

Columns removed or renamed, and columns with a new type. New columns are listed to show where the data went.

| Table | Removed / renamed | New type | New columns |
|---|---|---|---|
| `DetectRaptorGenericDetectionBrowserExtensions` | ExtensionId, ReferenceUrl, ChromeWebstoreUrl | – | User, Browser, ExtensionID, Permissions, HostPermissions, UpdateURL, ReferenceURL, ChromeWebstoreURL, InstallTime |
| `DetectRaptorGenericDetectionYaraWebshell` | UploadSha256 | – | UploadSHA256 |
| `DetectRaptorLinuxDetectionYaraProcessLinux` | – | Pid int→long | ProcessDump |
| `DetectRaptorWindowsDetectionAmcache` | DetectionName, DetectionCriticality, DetectionReference, EntryName, EntryPath, KeyMTime, DetectionKeywordRegex | – | Rule, RuleID, Level, Category, Technique, Confidence, FileName, OSPath, LocationContext, RMMDisposition, Disposition, KeyMtime, Reference, KeywordRegex, Source, SourceID, WhitelistCandidate |
| `DetectRaptorWindowsDetectionApplications` | Category | InstallDate string→datetime | Rule, InstallDateRaw |
| `DetectRaptorWindowsDetectionBinaryRename` | Name, OriginalFilename | – | FileName, OriginalFileName |
| `DetectRaptorWindowsDetectionEvtx` | DetectionName, Username, DetectionRegex, DetectionEventId, DetectionIgnore | – | Rule, User, SubjectUserName, TargetUserName, TargetServerName, CommandLine, Exe, ParentExe, ServiceName, ImagePath, RuleRegex, RuleEventIdRegex, RuleIgnoreRegex |
| `DetectRaptorWindowsDetectionHijackLibsMFT` | FileSize, DllAuthenticodeTrusted, DllAuthenticodeSubjectName, DllImpHash, DllMD5, DllSHA1, DllSHA256, HijackUrl | – | AuthenticodeTrusted, AuthenticodeSubjectName, SHA256, SHA1, MD5, Size, FolderFileCount, Folder, HijackExecutableSHA256, CompanyName, OriginalFileName, ImpHash, HijackURL |
| `DetectRaptorWindowsDetectionLolDrivers` | KeyMTime, Name, LolDriversUrl | – | DriverName, KeyMtime, LolDriversURL, DriverList |
| `DetectRaptorWindowsDetectionLolRMM` | Name, EventDisplayName, EventPublisher, EventDisplayVersion, EventInstallLocation, EventInstallDate, EventInstallSource, EventUninstallString, HitPathRegex, HitDomainRegex, LolRMMLink, HitRegex | – | Rule, DisplayName, DisplayVersion, Publisher, InstallLocation, UninstallString, InstallDate, InstallSource, InstallDateRaw, LolRMMURL, PathRegex, DomainRegex |
| `DetectRaptorWindowsDetectionLolRMMProcesses` | Name, HitPathRegex, HitDomainRegex, LolRMMLink, HitRegex, Event | – | Rule, AuthenticodeTrusted, AuthenticodeSubjectName, OriginalFileName, LolRMMURL, PathRegex |
| `DetectRaptorWindowsDetectionLolRMMResolvedDomains` | Name, HitPathRegex, HitDomainRegex, LolRMMLink, HitRegex, Event | – | Rule, LolRMMURL, DomainRegex |
| `DetectRaptorWindowsDetectionMFT` | DetectionName, DetectionCriticality, DetectionStringHit, FileSize, SICreated, SILastModified, SILastRecordChange, SILastAccess, FNCreated, FNLastModified, FNLastRecordChange, FNLastAccess, DetectionKeywordRegex, DetectionPathRegex, DetectionIgnoreRegex, SITimestamps, FNTimestamps | – | Rule, RuleID, Level, Category, Technique, Confidence, FileName, Size, StringHit, LocationContext, RMMDisposition, Disposition, Created0x10, LastModified0x10, LastRecordChange0x10, LastAccess0x10, Created0x30, LastModified0x30, LastRecordChange0x30, LastAccess0x30, KeywordRegex, PathRegex, IgnoreRegex, Reference, Source, SourceID, WhitelistCandidate |
| `DetectRaptorWindowsDetectionPowershellPSReadline` | RuleName, Username, FileMtime, FileCtime, FileBtime, FileSize | – | Rule, User, OSPath, Mtime, Ctime, Btime, Size |
| `DetectRaptorWindowsDetectionWebhistory` | DetectionCategory, Category, DetectionDomainRegex, DetectionAllowRegex, DetectionComment, Detection | – | Rule, TargetPath, ReferrerURL, MimeType, DownloadDate, DomainRegex, AllowRegex, Comment |
| `DetectRaptorWindowsDetectionYaraProcessWin` | ExePath | Pid int→long | Exe, ProcessDump |
| `DetectRaptorWindowsDetectionZoneIdentifier` | HostBtime, HostMtime, HostCtime, HostAtime, Category, ReferrerUrl, HostUrl, HostObject, HostTimestampsSI | ZoneId string→int | Rule, FileName, URL, ReferrerURL, Btime, Mtime, Ctime, Atime, AdsPath |
| `GenericApplicationsOfficeKeywords` | OfficePath, OfficeMtime, OfficeSize | – | User, ContextText, ZipMember, Size, Mtime |
| `GenericClientDiskSpace` | FreeSpace, Size | – | MountPoint, SizeText, UsedText, FreeText |
| `GenericClientDiskUsage` | DirPath | – | OSPath |
| `GenericClientInfoBasicInformation` | Name, Version, MACAddresses, build_url, install_time | – | MacAddresses, ClientName, ClientVersion, InstallTime, BuildURL |
| `GenericClientInfoLinuxInfo` | NetworkInfo | – | IPAddresses, NetworkInterfaces |
| `GenericClientInfoUsers` | Name, Description | – | User, UserSID, RegistryKey |
| `GenericClientVQL` | Path, Name, Mode | – | SessionId, FileName, FileMode, ExtraFields |
| `GenericDetectionHashHunter` | Name, HashMD5, HashSHA1, HashSHA256 | – | FileName, SHA256, SHA1, MD5 |
| `GenericForensicSQLiteHunterChromiumBrowserBookmarks` | Type | – | User, IsFolder, Root |
| `GenericForensicSQLiteHunterChromiumBrowserCookiesCookies` | HostKey | IsSecure string→bool, IsHttpOnly string→bool, HasExpiration string→bool, IsPersistent string→bool, SourcePort long→int | User, Host, LastUpdateUTC |
| `GenericForensicSQLiteHunterChromiumBrowserExtensions` | Image | – | User, ExtensionID, Version, HostPermissions, ContentScriptMatches, ManifestVersion, ImageUpload |
| `GenericForensicSQLiteHunterChromiumBrowserFavicons` | Image | – | User, ImageUpload |
| `GenericForensicSQLiteHunterChromiumBrowserHistoryDownloads` | DownloadURL | – | User, FileName, URL |
| `GenericForensicSQLiteHunterChromiumBrowserHistoryVisits` | URLTitle | Hidden string→bool | User, Title |
| `GenericForensicSQLiteHunterChromiumBrowserNetworkPredictor` | – | ID string→long | User |
| `GenericForensicSQLiteHunterChromiumBrowserNotificationsAppBanners` | Setting | – | User, SettingData |
| `GenericForensicSQLiteHunterChromiumBrowserShortcuts` | Type, ID | – | User, MatchType, ShortcutID |
| `GenericForensicSQLiteHunterFirefoxCookies` | IsHTTPOnly | IsSecure string→bool | User, IsHttpOnly |
| `GenericForensicSQLiteHunterFirefoxPlacesHistory` | VisitDate, LastVisitDate | Typed string→bool, Hidden string→bool | User, VisitTime, LastVisitedTime, PlaceId |
| `GenericForensicSQLiteHunterIEOrEdgeWebCacheV01AllData` | Url, Type, Flags, EntryId, FileSize | CreationTime long→datetime, SecureDirectory long→int, SyncTime string→datetime, PostCheckTime long→datetime | URL, FileName, FileExtension, RedirectURL, Size, EntryType, CacheFlags, EntryID, RequestHeaders |
| `GenericForensicSQLiteHunterIEOrEdgeWebCacheV01Highlights` | Url | – | URL |
| `GenericForensicSQLiteHunterWindowsActivitiesCacheActivityPackageId` | ActivityId | – | User, ActivityID |
| `GenericForensicSQLiteHunterWindowsWPNDatabaseNotificationsNotifications` | Payload, ActivityId | WNSCreatedTime string→datetime, WNSExpirationTime string→datetime | User, IsExpired, PayloadUpload, ActivityID |
| `GenericNetworkInterfaceAddresses` | Name, HardwareAddr | – | InterfaceName, Family, PrefixLength, MacAddress |
| `GenericSystemEfiSignaturesCertificates` | Name, Owner, Certificate | – | Variable, IsTestKey, OwnerGuid |
| `GenericSystemEfiSignaturesHashes` | Name, Owner, Hash | – | Variable, SHA256, OwnerGuid |
| `GenericSystemProcessSiblings` | Name, Username, CommandLine, StartTime, EndTime, ChildPid | Pid string→long, Ppid string→long | ProcessName, SiblingPid, SiblingCommandLine, SiblingUser, SiblingStartTime, SiblingEndTime |
| `GenericSystemPstree` | Name, Username | – | ProcessName, User |
| `IRISSyncAsset` | IRIS_AssetId | – | AssetName, AssetIP, IrisAssetId, CompromiseStatusId, HttpStatus |
| `LinuxApplicationsDockerInfo` | ID, KernelMemory, Name | – | DockerHostname, DaemonID |
| `LinuxApplicationsDockerVersion` | Os | BuildTime string→datetime | OS |
| `LinuxCollectionCatScale` | UploadPath, UploadSize, UploadId, Sha256, Md5, Accessor | Components string→dynamic | OSPath, Size, SHA256, MD5 |
| `LinuxCollectionUploads` | UploadPath, UploadSize, UploadId, Sha256, Md5, UploadAccessor, UploadComponents, UploadStoredName | – | FileName, Size, SHA256, MD5, StoredName, Components |
| `LinuxDetectionAnomalousFiles` | Host | – | FileName, HasSGID |
| `LinuxDetectionBruteForce` | IP, Reps, Date | – | SourceIP, LoginResult, Attempts, LoginTime |
| `LinuxDetectionIncorrectPermissions` | UID, EUser, GID, EGroup, EMode | – | ExpectedUser, ExpectedGroup, ExpectedMode, Uid, Gid |
| `LinuxExtractKthread` | Kthread | – | Pid, IsKthread |
| `LinuxForensicsEnvironmentVariables` | UploadPath, UploadId, StoredSize, Sha256, Md5, UploadAccessor, UploadComponents, UploadStoredName | – | User, SHA256, MD5, Upload |
| `LinuxForensicsProcFD` | FDPath, FDLink, ProcessCmdLine, Process, LoginUID, Mtime, Atime, Ctime, Btime, OctalMode, StringMode, FileType | – | FdType, Pid, ProcessName, CommandLine, LoginUid, OSPath, Deleted, SocketInode, FdLink, FdPath |
| `LinuxForensicsRecentlyUsed` | FilePath, UID | – | Uid, OSPath, FileName, URL, Applications |
| `LinuxForensicsTargets` | UploadPath, UploadId, StoredSize, Sha256, Md5, UploadAccessor, UploadComponents, UploadStoredName | – | FileName, SHA256, MD5, Upload |
| `LinuxMemoryAVML` | UploadPath, UploadId, StoredSize, Sha256, Md5, UploadAccessor, UploadComponents, UploadStoredName | – | SHA256, MD5, UploadError, Upload |
| `LinuxMounts` | – | Options string→dynamic | – |
| `LinuxNetworkNMConnections` | Name, Device | – | ConnectionName, Interface, Active |
| `LinuxNetworkNMDeviceStatus` | Device, Mac, Gateway, Addresses, Routes, DNSServers, DNSDomains, DNSSearches | MTU string→int | Interface, StateCode, MacAddress, IPv4Addresses, IPv4Gateway, IPv4DNSServers, IPv4DNSDomains, IPv4DNSSearches, IPv4Routes |
| `LinuxNetworkNMState` | – | NetworkingEnabled string→bool, WirelessEnabled string→bool, WWANEnabled string→bool | – |
| `LinuxNetworkNetstat` | LocalAddr, RemoteAddr, State, ProcessPid, ProcessCommand, ProcessCommandLine, ProcessFilename, ProcessType, ProcessInode, Type | LocalPort string→int, RemotePort string→int | Family, Status, LocalAddress, RemoteAddress, SocketPath, Pid, Ppid, ProcessName, Exe, CommandLine, User, SocketLink |
| `LinuxNetworkNetstatEnriched` | Laddr, Lport, Raddr, Rport | CallChain dynamic→string | Family, Protocol, LocalAddress, LocalPort, RemoteAddress, RemotePort, SocketPath, Ppid, ProcessName, Exe, CommandLine, User, ProcessCreateTime |
| `LinuxNetworkNetstatWatcherDiffMonitor` | FamilyString, Laddr, Raddr, EventTimestamp, NowUtc | – | Family, Protocol, LocalAddress, LocalPort, RemoteAddress, RemotePort, SocketPath, Ppid, ProcessName, Exe, CommandLine, User, ProcessCreateTime |
| `LinuxNetworkNetstatWatcherSnapshot` | FamilyString, Laddr, Raddr, NowUtc | – | Family, Protocol, LocalAddress, LocalPort, RemoteAddress, RemotePort, SocketPath, Ppid, ProcessName, Exe, CommandLine, User, ProcessCreateTime |
| `LinuxProcArp` | Device, IPAddress, HWAddress, Mask | – | RemoteAddress, RemoteMacAddress, State, InterfaceAlias |
| `LinuxProcModules` | Name | UsedBy string→dynamic | ModuleName |
| `LinuxSshAuthorizedKeys` | UploadSha256 | – | UploadSHA256 |
| `LinuxSysACPITables` | HashMD5, HashSHA1, HashSHA256 | – | MD5, SHA1, SHA256 |
| `LinuxSysCPUTime` | User, Nice, System, Idle, IOWait, IRQ, SoftIRQ, Steal, Guest, GuestNice | – | UserTicks, NiceTicks, SystemTicks, IdleTicks, IOWaitTicks, IRQTicks, SoftIRQTicks, StealTicks, GuestTicks, GuestNiceTicks |
| `LinuxSysCrontabCronTabs` | Path, Event | – | Schedule, ScheduleKeyword, OSPath |
| `LinuxSysCrontabUploaded` | UploadPath, UploadId, StoredSize, Sha256, Md5, StoredName, Components, Accessor | – | SHA256, MD5, UploadError, Upload |
| `LinuxSysGroups` | GID | – | Gid |
| `LinuxSysJournalCtl` | EventTimestamp, EventHostname, SourceMonoTS | Priority string→int, SyslogFacility string→int, MonotonicTS string→long | JournalHostname, SourceMonotonicTS, EventTime |
| `LinuxSysLastUserLogin` | LoginID, LoginPID, LoginHost, LoginUser, LoginIpAddr, LoginTerminal | – | User, SourceIP, RemoteHostname, Terminal, TerminalId, Pid, SessionDuration |
| `LinuxSysMaps` | Name, Size, Username, SizeHex, Filename | – | ProcessName, User, OSPath, Executable, Writable, RegionSize, Start, End, Offset, OffsetHex |
| `LinuxSysModinfo` | Filename, Intree | Depends string→dynamic, Retpoline string→bool | OSPath, ModinfoError, Signed, Signer, SigKey, SigHashAlgo, InTree, Source |
| `LinuxSysPslist` | Name, HashMD5, HashSHA1, HashSHA256, Username, CreatedTime | Pid string→long, Ppid string→long | ProcessName, User, SHA256, SHA1, MD5, CreateTime, Hash |
| `LinuxSysSUID` | OwnerID, GroupID | – | FileName |
| `LinuxSysServices` | Unit | – | ServiceName |
| `LinuxSysSystemdTimer` | Name, Mode, IsDir, Data, Globs | – | FileName, User, TimerUnit, OnCalendar, OnBootSec, OnUnitActiveSec |
| `LinuxSystemBashLogout` | UploadPath, UploadSize, UploadId, StoredSize, Sha256, Md5, StoredName, Components, Accessor | – | User, SHA256, MD5, Upload |
| `LinuxUsersInteractiveUsers` | Host | – | – |
| `LinuxUsersRootUsers` | Host | – | – |
| `NetworkExternalIpAddress` | IP | – | ExternalIP, Error |
| `ServerHuntsCancelAndDeleteHuntFiles` | Id | – | VFSPath, TargetClientId, TargetFlowId |
| `ServerImportExtras` | Name, Source | – | ArtifactName |
| `ServerUtilsCreateLinuxPackages` | Name, Sha256 | – | FileName, SHA256, MD5, Size, ClientConfig |
| `ServerUtilsCreateMSI` | BuildResult, Sha256 | – | Target, FileName, SHA256, MD5, Size, Upload, ClientConfig |
| `SystemVFSDownloadFile` | Path, Sha256, Md5 | – | OSPath, FileName, SHA256, MD5 |
| `SystemVFSListDirectoryListing` | Name, Idx | – | FileName, IsDir |
| `WindowsAnalysisEvidenceOfDownload` | DownloadedFilePath, HostUrl, ReferrerUrl, FileHashMD5, FileHashSHA1, FileHashSHA256 | ZoneId string→int | User, UserSID, OSPath, FileName, URL, ReferrerURL, SHA256, SHA1, MD5 |
| `WindowsApplicationsSBECmd` | UserName | HasExplored string→bool | User |
| `WindowsAttackParentProcess` | Username, ActualProcessName, ActualParentName, ExpectedParentName | Pid string→long, Ppid string→long | ProcessName, ParentProcessName, ExpectedParentRegex, User |
| `WindowsAttackPrefetch` | Name, ModTime, Modified | – | ProcessName, FileName, OSPath, Mtime |
| `WindowsDetectionAmcache` | KeyMTime, EntryPath | – | OSPath, Version, KeyMtime |
| `WindowsDetectionBinaryHunter` | FileOSPath, FileSize, HashSHA256, HashSHA1, HashMD5, FileBtime, FileMtime, FileAtime, FileCtime, PEProductName, PECompanyName, PEFileDescription, PEFileVersion, PEOriginalFilename, PEGUIDAge, PEPDB, PEImpHash, Hash, File | – | OSPath, SHA256, SHA1, MD5, Size, Btime, Mtime, Ctime, Atime, AuthenticodeSigningTime, OriginalFileName, CompanyName, ProductName, FileDescription, FileVersion, ImpHash, PDB, GUIDAge, Upload |
| `WindowsDetectionBinaryRename` | Name, OriginalFilename, Hash | – | FileName, OriginalFileName |
| `WindowsDetectionMalfind` | Name, YaraRule | Address string→long | ProcessName, Rule, Rules, SectionDump |
| `WindowsDetectionMutantsHandles` | Name, Type, ProcPid, ProcName | Handle int→long | MutantName, ProcessName, Pid |
| `WindowsDetectionMutantsObjectTree` | Name, Type | – | MutantName |
| `WindowsEventLogsEvtx` | Level, ProcessID, TimeCreated | ThreadID int→long | UserSID, UserData, EventLevel, Pid, ActivityID |
| `WindowsEventLogsHayabusaResults` | EventTimestamp, RuleTitle, RecordID | Details string→dynamic, ExtraFieldInfo string→dynamic | Rule, EventRecordID, MitreTactics, MitreTags, RuleFile, EvtxFile, ExtraFields |
| `WindowsEventLogsHayabusaUpload` | Accessor, Path, UploadId, StoredName, Components, StoredSize, Sha256, Md5 | – | UploadPath, SHA256, MD5, Upload |
| `WindowsEventLogsLogonSessions` | SourceHost, ProcessName, IpAddress | TargetUserName dynamic→string, TargetDomainName dynamic→string, TargetLogonId dynamic→string, LogonType dynamic→string, SubjectUserName dynamic→string, SubjectDomainName dynamic→string, SubjectUserSid dynamic→string, LogonProcessName dynamic→string | SourceIP, Exe, Computer, Events |
| `WindowsForensicsAmcacheInventoryApplicationFile` | Name, FullPath | LinkDate string→datetime | OSPath, FileName |
| `WindowsForensicsAmcacheInventoryDevicePnp` | ParentId | InstallDate string→datetime | ParentID |
| `WindowsForensicsAmcacheInventoryDriverBinary` | Service, FullPath | DriverTimeStamp long→datetime | OSPath, ServiceName |
| `WindowsForensicsBam` | UserName, SID, Binary | – | User, UserSID, ProcessName, Exe, VolumePath |
| `WindowsForensicsCertUtil` | UrlTLD, Hash, FileSize, ContentPath, MetdataUpload | VersionInformation string→dynamic, Authenticode string→dynamic, Upload string→dynamic | UrlHost, User, OSPath, Size, SHA256, ETag, OriginalFileName, AuthenticodeTrusted, AuthenticodeSubjectName, MetadataUpload |
| `WindowsForensicsClipboard` | Path | Payload string→dynamic | OSPath |
| `WindowsForensicsFilenameSearch` | FullPath, SICreateTime, SIFileModifiedTime, SIMFTModifiedTime, SIAccessedTime, MFTID | – | FileName, Btime, Mtime, Ctime, Atime, FNBtime, FNMtime, MFTId |
| `WindowsForensicsJumpLists` | FileSize, Name | – | User, LinkDescription, TargetSize |
| `WindowsForensicsLnk` | SourceFilePath, SourceFileMtime, SourceFileBtime, LinkTargetPath, Name, SourceFileSize, FileSize | – | User, OSPath, LinkTargetIDListPath, ArgumentsDecoded, SuspiciousFlags, LinkDescription, Mtime, Btime, Size, TargetSize |
| `WindowsForensicsPartitionTable` | – | Size string→long | SizeHuman |
| `WindowsForensicsPrefetch` | Executable, Hash, ExecutableDosPath, CreationTime, ModificationTime, Binary, SCCAHeader | – | ProcessName, Exe, LastRunTime, PrefetchHash, Btime, Mtime |
| `WindowsForensicsRecycleBin` | Name, FileSize | Upload string→dynamic | UserSID, FileName, Size, InUse, MFTId |
| `WindowsForensicsSAMCreateTimes` | Username | – | User |
| `WindowsForensicsSAMParsed` | Key, Hive, Flags, Username, Fullname, Driveletter, LmpwdHash, NtpwdHash, F, V, ParsedF, ParsedV | – | User, FullName, AccountFlags, AccountDisabled, PasswordNotRequired, PrimaryGroupID, HomeDrive, NTHashEnc, LMHashEnc, RawF, RawV, RegistryKey, HivePath |
| `WindowsForensicsSRUMApplicationResourceUsage` | UserSid | SRUMId string→long, ForegroundCycleTime string→long, BackgroundCycleTime string→long, FaceTime string→long, ForegroundContextSwitches string→long, BackgroundContextSwitches string→long, ForegroundBytesRead string→long, ForegroundBytesWritten string→long, ForegroundNumReadOperations string→long, ForegroundNumWriteOperations string→long, ForegroundNumberOfFlushes string→long, BackgroundBytesRead string→long, BackgroundBytesWritten string→long, BackgroundNumReadOperations string→long, BackgroundNumWriteOperations string→long, BackgroundNumberOfFlushes string→long | UserSID, ProcessName |
| `WindowsForensicsSRUMExecutionStats` | ID, UserSid | NetworkBytesRaw string→long | UserSID, ProcessName, SRUMId |
| `WindowsForensicsSRUMNetworkConnections` | UserSid | SRUMId string→long, InterfaceLuid string→long, ConnectedTime string→long | UserSID, ProcessName, InterfaceType |
| `WindowsForensicsSRUMNetworkUsage` | UserSid | SRUMId string→long, UserId string→long, InterfaceLuid string→long, BytesSent string→long, BytesRecvd string→long, L2ProfileId string→long, L2ProfileFlags string→long | UserSID, ProcessName, InterfaceType |
| `WindowsForensicsShellbags` | Hive, FullPath, ModTime, DescriptionType, DescriptionLongName, DescriptionShortName, RawData | Slot string→long | User, BagPath, ItemName, ShortName, ItemType, FolderModified, FolderAccessed, FolderCreated, MFTId, MFTSeq, HivePath, KeyMtime, ItemIdListB64 |
| `WindowsForensicsTimeline` | LastExecutionTS | – | – |
| `WindowsForensicsUEFI` | Partition | – | FileName, CompileTime, OriginalFileName, Company, PDB, ImpHash, PartitionInfo |
| `WindowsForensicsUsn` | EventTimestamp, Filename | – | FileName |
| `WindowsHayabusaRules` | Title, EID, EventTimestamp, Enrichment, Source | – | Rule, EventID, Provider, ExtraFields |
| `WindowsNTFSADSHunter` | HostObject, HostTimestampsSI, HostTimestampsMtime, HostTimestampsCtime, HostTimestampsAtime, HostTimestampsBtime | – | HostPath, ZoneId, HostURL, ReferrerURL, Mtime, Atime, Ctime, Btime, MFTId, Upload |
| `WindowsNTFSMFT` | FileSize, Created0x10, LastModified0x10, LastAccess0x10, LastRecordChange0x10, Created0x30, LastModified0x30, LastAccess0x30, LastRecordChange0x30, EntryNumber, ParentEntryNumber | – | Size, Btime, Mtime, Ctime, Atime, FNBtime, FNMtime, FNCtime, FNAtime, MFTId, ParentMFTId, Drive, NtfsMetadata |
| `WindowsNTFSTimestomp` | SI_Created0x10, FN_Created0x30, SIltFN | SuspiciousCompileTime string→bool | Btime, FNBtime, SI_Lt_FN, SuspiciousShimcache, SuspiciousI30, Magic, ExtraFields |
| `WindowsNetworkArpCache` | AddressFamily, HardwareAddr, RemoteMACAddress | – | RemoteMacAddress, Family, LocalMacAddress |
| `WindowsNetworkListeningPorts` | Name, Port, Address | Pid int→long | ProcessName, LocalAddress, LocalPort |
| `WindowsNetworkNetstat` | EventTimestamp, Name, Type, LaddrIP, LaddrPort, RaddrIP, RaddrPort | Pid int→long | Protocol, LocalAddress, LocalPort, RemoteAddress, RemotePort, SocketPath, Ppid, ProcessName, Exe, CommandLine, User, SocketCreateTime |
| `WindowsNetworkNetstatEnrichedNetstat` | Username, Name, Type, Path, Laddr, Lport, Raddr, Rport | – | Protocol, LocalAddress, LocalPort, RemoteAddress, RemotePort, SocketPath, Pid, Ppid, ProcessName, Exe, CommandLine, User, SHA256, SocketCreateTime |
| `WindowsRegistryNTUser` | Mtime, Username, UUID | – | User, UserSID, KeyPath, ValueName, KeyMtime, HivePath |
| `WindowsRegistryScheduledTasks` | Path, Command, UserId, Hash, Date | – | TaskName, CommandLine, Exe, User, ActionsText, RegistrationDate, MissingSD, XmlSHA256B64 |
| `WindowsRegistryUserAssist` | Name, KeyPath, LastExecutionTS | NumberOfExecutions long→int | FileName, OSPath |
| `WindowsSysAllUsers` | Mtime, Name, UUID | Uid int→string, Gid int→string | User, UserSID, AccountSource, ProfileLoadTime, ProfileUnloadTime, LastLoginDate, PasswordResetDate, PasswordFailDate, LoginCount, FailedLoginCount, Flags, AccountType, LmpwdHash, NtpwdHash, ProfileKeyMtime |
| `WindowsSysFirewallRules` | Value, Active, Dir, LPort, App | – | Enabled, Direction, LocalPorts, Exe, RuleID |
| `WindowsSysInterfaces` | Name, MAC | – | InterfaceName, IP, MacAddress, Gateway, DNSServer, DHCPServer |
| `WindowsSysStartupItems` | – | Details string→dynamic, Enabled string→bool, Upload string→dynamic | CommandLine, UserSID, User, SHA256, MD5, Mtime, Btime |
| `WindowsSysUsers` | Mtime, Name, UUID, Gid, Description | Uid long→string | User, UserSID, ProfileKeyMtime, ProfileKey |
| `WindowsSysinternalsAutoruns` | LaunchString, ImagePath, Time, IMP | Enabled string→bool | CommandLine, Exe, ImpHash, EntryTime |
| `WindowsSystemAppCompatPCA` | FullPath, ExePath | – | Exe, SourceFile |
| `WindowsSystemLocalAdmins` | Name, SID | – | User, UserSID |
| `WindowsSystemPowershellModuleAnalysisCache` | OSPath | – | User, ModulePath, ModuleMtime, CacheFile |
| `WindowsSystemPowershellPSReadline` | Username, StatBtime, StatMtime, StatAtime, StatCtime, StatSize, Stat | – | User, Mtime, Btime, Atime, Ctime, Size |
| `WindowsSystemPslist` | Name, Hash, Subject, Username | TokenIsElevated string→bool | ProcessName, User, UserSID, SubjectName |
| `WindowsSystemServices` | Name, UserAccount, AbsoluteExePath, ServiceExeMD5, ServiceExeSHA1, ServiceExeSHA256, ServiceExeTrusted, ServiceExeSubjectName, ServiceDllMD5, ServiceDllSHA1, ServiceDllSHA256, ServiceDllTrusted, ServiceDllSubjectName, HashServiceExe, CertinfoServiceExe, HashServiceDll, CertinfoServiceDll | – | ServiceName, User, Exe, SHA256, SHA1, MD5, Trusted, SubjectName, DllSHA256, DllSHA1, DllMD5, DllTrusted, DllSubjectName, ExeAuthenticode, DllAuthenticode |
| `WindowsSystemShares` | Path | – | OSPath, Hidden |
| `WindowsSystemTaskSchedulerAnalysis` | UserId, Command | – | Exe, CommandLine, User, UserSID, Author, Hidden, Enabled, ExecActionCount, Actions, Triggers |
| `WindowsSystemWMIProviders` | BinaryPath | – | OSPath |
| `WindowsSystemWMIQuery` | Description, Caption, Priority, Status, ProcessId, ParentProcessId, ExecutablePath, ThreadCount, HandleCount, PeakWorkingSetSize, PageFileUsage, PeakPageFileUsage, VirtualSize, PeakVirtualSize, PrivatePageCount, UserModeTime, KernelModeTime, ReadOperationCount, WriteOperationCount, OtherOperationCount, ReadTransferCount, WriteTransferCount, OtherTransferCount, Handle, WindowsVersion, OSName, PageFaults, QuotaPeakPagedPoolUsage, QuotaPagedPoolUsage, QuotaPeakNonPagedPoolUsage, QuotaNonPagedPoolUsage, CreationClassName, OSCreationClassName, CSCreationClassName, MaximumWorkingSetSize, MinimumWorkingSetSize, ExecutionState | WorkingSetSize string→long | WmiClass, Pid, Ppid, Exe, ExtraFields |
| `WindowsTimelineMFT` | Path, Message, FileSize, SI_Created, SI_LastModified, SI_LastAccess, SI_LastRecordChange, FN_Created, FN_LastModified, FN_LastAccess, FN_LastRecordChange, EventTime, Parser, Source | – | OSPath, FileName, Size, Created0x10, LastModified0x10, LastAccess0x10, LastRecordChange0x10, Created0x30, LastModified0x30, LastAccess0x30, LastRecordChange0x30, MFTPath |
| `WindowsTimelinePrefetch` | FileName, PrefetchFile, PrefetchCount, PrefetchVersion, PrefetchCtime, PrefetchMtime, EventTime, Source, Parser | – | ProcessName, EventType, RunCount, OSPath, CreationTime, ModificationTime, Version |
| `WindowsTriageTargetsAllMatchesMetadata` | Type, SourceFile, Created, Modified, Changed, LastAccessed | – | OSPath, FileName, Mtime, Btime, Ctime, Atime, MatchType, Glob, SHA256 |
| `WindowsTriageTargetsPrefetchBinariesExecutables` | Executable, Hash, Version, FileSize, OSPath, CreationTime, ModificationTime, ExecutablePath, ExecutableDosPath, SourceFile, Modified, SCCAHeader, Source | – | ProcessName, Exe, SHA256, SHA1, MD5, Magic, SignatureTrusted, SignatureSubject, ShouldUpload, LastRun, PrefetchCtime, PrefetchMtime, Mtime, DevicePath, PrefetchHash, PrefetchVersion, PrefetchPath, PrefetchSize |
| `WindowsTriageTargetsUploads` | SourceFile, FileSize, Created, Modified, Changed, LastAccessed, DestinationFile, SourceFileSha256, StoredName, UploadId, UploadSize, UploadAccessor, UploadComponents | – | OSPath, FileName, SHA256, SHA1, MD5, Size, Mtime, Btime, Ctime, Atime, Magic, SignatureTrusted, SignatureSubject, ShouldUpload, Uploaded, Accessor, Upload |

## Changed `Timestamp`

`Timestamp` is the time of the event wherever the artifact has one; the collection time is only the fallback,
and invalid times (0001, 1601, before 1971) are treated as missing. Old and new assignment in the routing function
(`<envelope Timestamp>` = the time the row was collected).

| Table | Before | Now |
|---|---|---|
| `DetectRaptorGenericDetectionBrowserExtensions` | `Mtime` | `coalesce(InstallTime, Mtime, Timestamp)` |
| `DetectRaptorWindowsDetectionAmcache` | `KeyMTime` | `coalesce(KeyMtime, Timestamp)` |
| `DetectRaptorWindowsDetectionApplications` | `KeyLastWriteTimestamp` | `coalesce(KeyLastWriteTimestamp, InstallDate, Timestamp)` |
| `DetectRaptorWindowsDetectionBinaryRename` | `Mtime` | `coalesce(Btime, Mtime, Timestamp)` |
| `DetectRaptorWindowsDetectionEvtx` | `EventTime` | `coalesce(EventTime, Timestamp)` |
| `DetectRaptorWindowsDetectionLolDrivers` | `KeyMTime` | `coalesce(KeyMtime, Timestamp)` |
| `DetectRaptorWindowsDetectionLolRMM` | `<envelope Timestamp>` | `coalesce(InstallDate, Timestamp)` |
| `DetectRaptorWindowsDetectionMFT` | `SILastModified` | `coalesce(Created0x10, Created0x30, Timestamp)` |
| `DetectRaptorWindowsDetectionPowershellPSReadline` | `FileMtime` | `coalesce(Mtime, Timestamp)` |
| `DetectRaptorWindowsDetectionWebhistory` | `VisitDate` | `coalesce(VisitDate, DownloadDate, Timestamp)` |
| `DetectRaptorWindowsDetectionZoneIdentifier` | `HostBtime` | `coalesce(Btime, Mtime, Timestamp)` |
| `GenericApplicationsOfficeKeywords` | `<envelope Timestamp>` | `coalesce(Mtime, Timestamp)` |
| `GenericClientInfoUsers` | `<envelope Timestamp>` | `coalesce(LastLogin, Timestamp)` |
| `GenericClientVQL` | `Mtime` | `coalesce(Mtime, EventTime_, Timestamp)` |
| `GenericDetectionHashHunter` | `<envelope Timestamp>` | `coalesce(Mtime, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserBookmarks` | `DateAdded` | `coalesce(DateAdded, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserCookiesCookies` | `LastAccessUTC` | `coalesce(LastAccessUTC, CreationUTC, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserFavicons` | `LastUpdated` | `coalesce(LastUpdated, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserHistoryDownloads` | `StartTime` | `coalesce(StartTime, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserHistoryKeywords` | `LastVisitedTime` | `coalesce(LastVisitedTime, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserHistoryVisits` | `VisitTime` | `coalesce(VisitTime, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserNotificationsAppBanners` | `LastModified` | `coalesce(LastModified, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserNotificationsSiteEngagements` | `LastEngagementTime` | `coalesce(LastEngagementTime, LastModified, Timestamp)` |
| `GenericForensicSQLiteHunterChromiumBrowserShortcuts` | `LastAccessTime` | `coalesce(LastAccessTime, Timestamp)` |
| `GenericForensicSQLiteHunterFirefoxCookies` | `LastAccessedTime` | `coalesce(LastAccessedTime, CreationTime, Timestamp)` |
| `GenericForensicSQLiteHunterFirefoxPlacesHistory` | `VisitDate` | `coalesce(VisitTime, Timestamp)` |
| `GenericForensicSQLiteHunterIEOrEdgeWebCacheV01AllData` | `AccessedTime` | `coalesce(AccessedTime, Timestamp)` |
| `GenericForensicSQLiteHunterIEOrEdgeWebCacheV01Highlights` | `AccessedTime` | `coalesce(AccessedTime, Timestamp)` |
| `GenericForensicSQLiteHunterWindowsWPNDatabaseNotificationsNotifications` | `ArrivalTime` | `coalesce(ArrivalTime, Timestamp)` |
| `GenericSystemProcessSiblings` | `<envelope Timestamp>` | `coalesce(SiblingStartTime, Timestamp)` |
| `GenericSystemPstree` | `<envelope Timestamp>` | `coalesce(StartTime, Timestamp)` |
| `LinuxApplicationsDockerInfo` | `coalesce(todatetime(RawData.timestamp), Timestamp)` | `<envelope Timestamp>` |
| `LinuxApplicationsDockerVersion` | `coalesce(todatetime(RawData.timestamp), Timestamp)` | `<envelope Timestamp>` |
| `LinuxCollectionCatScale` | `coalesce(todatetime(RawData.timestamp), Timestamp)` | `<envelope Timestamp>` |
| `LinuxCollectionUploads` | `coalesce(todatetime(RawData.timestamp), Timestamp)` | `coalesce(Mtime, Timestamp)` |
| `LinuxDetectionBruteForce` | `<envelope Timestamp>` | `coalesce(LoginTime, Timestamp)` |
| `LinuxDetectionIncorrectPermissions` | `Mtime` | `coalesce(Ctime, Mtime, Timestamp)` |
| `LinuxForensicsProcFD` | `Mtime` | `<envelope Timestamp>` |
| `LinuxForensicsRecentlyUsed` | `TimeModified` | `coalesce(TimeModified, TimeVisited, TimeAdded, Timestamp)` |
| `LinuxForensicsTargets` | `coalesce(todatetime(RawData.timestamp), Timestamp)` | `<envelope Timestamp>` |
| `LinuxNetworkNMConnections` | `<envelope Timestamp>` | `coalesce(LastActivated, Timestamp)` |
| `LinuxNetworkNetstatWatcherDiffMonitor` | `<envelope Timestamp>` | `coalesce(NowUtc_, iff(Timestamp > datetime(1971-01-01), Timestamp, IngestionTime))` |
| `LinuxNetworkNetstatWatcherSnapshot` | `<envelope Timestamp>` | `coalesce(NowUtc_, iff(Timestamp > datetime(1971-01-01), Timestamp, IngestionTime))` |
| `LinuxSysBashHistory` | `<envelope Timestamp>` | `coalesce(HistTime, Timestamp)` |
| `LinuxSysCrontabCronScripts` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `LinuxSysGetcap` | `Mtime` | `coalesce(Ctime, Mtime, Timestamp)` |
| `LinuxSysJournalCtl` | `EventTimestamp` | `coalesce(EventTime, Timestamp)` |
| `LinuxSysLastUserLogin` | `LoginTime` | `coalesce(LoginTime, Timestamp)` |
| `LinuxSysLogHunter` | `<envelope Timestamp>` | `coalesce(LogTime, Timestamp)` |
| `LinuxSysModinfo` | `<envelope Timestamp>` | `coalesce(iff(Mtime_ < datetime(1971-01-01), datetime(null), Mtime_), Timestamp)` |
| `LinuxSysPslist` | `coalesce(CreatedTime, Timestamp)` | `coalesce(CreateTime, Timestamp)` |
| `LinuxSysSUID` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `LinuxSysSystemdTimer` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `LinuxSystemBashLogout` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `LinuxSystemPAM` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `SystemVFSListDirectoryListing` | `<envelope Timestamp>` | `coalesce(Mtime, Timestamp)` |
| `WindowsAnalysisEvidenceOfDownload` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `WindowsApplicationsSBECmd` | `LastWriteTime` | `coalesce(LastWriteTime, LastInteracted, FirstInteracted, Timestamp)` |
| `WindowsAttackParentProcess` | `todatetime(RawData.StartTime)` | `coalesce(StartTime, Timestamp)` |
| `WindowsAttackPrefetch` | `ModTime` | `coalesce(Mtime, Timestamp)` |
| `WindowsDetectionAmcache` | `KeyMTime` | `coalesce(KeyMtime, Timestamp)` |
| `WindowsDetectionBinaryHunter` | `<envelope Timestamp>` | `coalesce(Btime, Mtime, Timestamp)` |
| `WindowsDetectionBinaryRename` | `Mtime` | `coalesce(Btime, Mtime, Timestamp)` |
| `WindowsDetectionMalfind` | `todatetime(RawData.CreateTime)` | `coalesce(CreateTime, Timestamp)` |
| `WindowsEventLogsEvtx` | `TimeCreated` | `coalesce(EventTime_, Timestamp)` |
| `WindowsEventLogsHayabusaResults` | `EventTimestamp` | `coalesce(EventTime, Timestamp)` |
| `WindowsEventLogsLogonSessions` | `<envelope Timestamp>` | `coalesce(Start, Timestamp)` |
| `WindowsForensicsAmcacheInventoryApplicationFile` | `todatetime(RawData.Timestamp)` | `coalesce(todatetime(RawData.Timestamp), Timestamp)` |
| `WindowsForensicsAmcacheInventoryDevicePnp` | `todatetime(RawData.Timestamp)` | `coalesce(todatetime(RawData.Timestamp), Timestamp)` |
| `WindowsForensicsAmcacheInventoryDriverBinary` | `todatetime(RawData.Timestamp)` | `coalesce(todatetime(RawData.Timestamp), Timestamp)` |
| `WindowsForensicsBam` | `BamTime` | `coalesce(BamTime, Timestamp)` |
| `WindowsForensicsCertUtil` | `DownloadTime` | `coalesce(DownloadTime, Timestamp)` |
| `WindowsForensicsClipboard` | `LastModifiedOnClient` | `coalesce(StartTime, LastModifiedOnClient, CreatedTime, Timestamp)` |
| `WindowsForensicsFilenameSearch` | `SIFileModifiedTime` | `coalesce(Btime, Mtime, Timestamp)` |
| `WindowsForensicsJumpLists` | `WriteTime` | `coalesce(WriteTime, AccessTime, Timestamp)` |
| `WindowsForensicsLnk` | `WriteTime` | `coalesce(Mtime, Btime, WriteTime, Timestamp)` |
| `WindowsForensicsPrefetch` | `ModificationTime` | `coalesce(LastRunTime, Mtime, Timestamp)` |
| `WindowsForensicsRDPCacheTargetFiles` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `WindowsForensicsRecycleBin` | `DeletedTimestamp` | `coalesce(DeletedTimestamp, Timestamp)` |
| `WindowsForensicsSAMCreateTimes` | `CreatedTime` | `coalesce(CreatedTime, Timestamp)` |
| `WindowsForensicsSAMParsed` | `LastLoginDate` | `coalesce(LastLoginDate, PasswordResetDate, Timestamp)` |
| `WindowsForensicsSRUMApplicationResourceUsage` | `todatetime(RawData.TimeStamp)` | `coalesce(TimeStamp_, Timestamp)` |
| `WindowsForensicsSRUMExecutionStats` | `todatetime(RawData.TimeStamp)` | `coalesce(TimeStamp_, Timestamp)` |
| `WindowsForensicsSRUMNetworkConnections` | `todatetime(RawData.TimeStamp)` | `coalesce(TimeStamp_, Timestamp)` |
| `WindowsForensicsSRUMNetworkUsage` | `todatetime(RawData.TimeStamp)` | `coalesce(TimeStamp_, Timestamp)` |
| `WindowsForensicsShellbags` | `todatetime(RawData.ModTime)` | `coalesce(KeyMtime, Timestamp)` |
| `WindowsForensicsTimeline` | `LastModifiedTime` | `coalesce(LastModifiedTime, Timestamp)` |
| `WindowsForensicsUEFI` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `WindowsForensicsUsn` | `EventTimestamp` | `coalesce(iff(EventTime_ < datetime(1971-01-01), datetime(null), EventTime_), Timestamp)` |
| `WindowsHayabusaRules` | `EventTimestamp` | `coalesce(EventTime_, Timestamp)` |
| `WindowsNTFSADSHunter` | `HostTimestampsMtime` | `coalesce(Mtime, Timestamp)` |
| `WindowsNTFSMFT` | `LastModified0x10` | `coalesce(Mtime, Timestamp)` |
| `WindowsNTFSTimestomp` | `SI_Created0x10` | `coalesce(Btime, Timestamp)` |
| `WindowsNetworkNetstat` | `EventTimestamp` | `coalesce(SocketCreateTime, iff(Timestamp > datetime(1971-01-01), Timestamp, IngestionTime))` |
| `WindowsNetworkNetstatEnrichedNetstat` | `todatetime(RawData.Timestamp)` | `coalesce(SocketCreateTime, iff(Timestamp > datetime(1971-01-01), Timestamp, IngestionTime))` |
| `WindowsRegistryNTUser` | `Mtime` | `coalesce(KeyMtime, Timestamp)` |
| `WindowsRegistryScheduledTasks` | `Mtime` | `coalesce(iff(Mtime < datetime(1971-01-01), datetime(null), Mtime), Timestamp)` |
| `WindowsRegistryUserAssist` | `LastExecution` | `coalesce(LastExecution, Timestamp)` |
| `WindowsSysAllUsers` | `iff(isnotnull(Mtime), Mtime, Timestamp)` | `coalesce(ProfileKeyMtime, LastLoginDate, Timestamp)` |
| `WindowsSysStartupItems` | `<envelope Timestamp>` | `coalesce(Mtime, Timestamp)` |
| `WindowsSysUsers` | `iff(isnotnull(Mtime), Mtime, Timestamp)` | `coalesce(ProfileKeyMtime, Timestamp)` |
| `WindowsSysinternalsAutoruns` | `todatetime(Time)` | `<envelope Timestamp>` |
| `WindowsSystemAppCompatPCA` | `LastExecuted` | `coalesce(LastExecuted, Timestamp)` |
| `WindowsSystemPowershellModuleAnalysisCache` | `todatetime(RawData.Timestamp)` | `coalesce(ModuleMtime, Timestamp)` |
| `WindowsSystemPowershellPSReadline` | `todatetime(RawData.Stat.Mtime)` | `coalesce(Mtime, Timestamp)` |
| `WindowsSystemPslist` | `todatetime(RawData.Timestamp)` | `coalesce(CreateTime, Timestamp)` |
| `WindowsSystemServices` | `<envelope Timestamp>` | `coalesce(Created, Timestamp)` |
| `WindowsSystemShares` | `<envelope Timestamp>` | `coalesce(InstallDate, Timestamp)` |
| `WindowsSystemTaskSchedulerAnalysis` | `Mtime` | `coalesce(Mtime, Timestamp)` |
| `WindowsSystemWMIQuery` | `CreationDate` | `coalesce(CreationDate, InstallDate, Timestamp)` |
| `WindowsTimelineMFT` | `case(` | `coalesce(iff(EventTime_ < datetime(1971-01-01), datetime(null), EventTime_), Timestamp)` |
| `WindowsTimelinePrefetch` | `EventTime` | `coalesce(iff(EventTime_ < datetime(1971-01-01), datetime(null), EventTime_), CreationTime, Timestamp)` |
| `WindowsTriageTargetsAllMatchesMetadata` | `<envelope Timestamp>` | `coalesce(Mtime, Timestamp)` |
| `WindowsTriageTargetsPrefetchBinariesExecutables` | `ModificationTime` | `coalesce(LastRun, PrefetchMtime, Timestamp)` |
| `WindowsTriageTargetsUploads` | `<envelope Timestamp>` | `coalesce(Mtime, Timestamp)` |
