# Storage-layer encoding, filesystems, and database physical layouts

**Status:** Draft architecture v1.0.0. This is a taxonomy and evidence model, not a raw-disk parser or forensic acquisition procedure.

## 1. Terminology: memory is not storage

The phrase memory/storage encoding can refer to different systems. Keep these separate:

- **Volatile memory:** RAM and CPU-visible memory, addressed through virtual/physical memory and memory pages. It is not ordinarily a filesystem or persistent sector format.
- **Persistent storage:** HDD, SSD/NVMe, USB flash, optical media, persistent-memory devices, and remote block/object services.
- **Logical sector/block:** addressable unit exposed by a block device. Common interfaces expose 512-byte or 4096-byte logical sectors; some expose 512-byte logical sectors over 4096-byte physical sectors (512e). These are examples, not universal constants.
- **Physical sector:** device-level sector size, if exposed. It may be hidden or emulated.
- **NAND page / erase block:** flash-internal program/read and erase units. The SSD flash translation layer (FTL) maps host logical block addresses to flash locations; host software normally cannot infer current physical placement.
- **Filesystem block / cluster / allocation unit:** filesystem allocation granularity, distinct from device sectors.
- **Database page / extent / segment:** database-managed units, distinct from filesystem blocks and device sectors.
- **Application record / serialized object:** logical content and its format, such as JSON, Parquet, RDF, or a database row.

Never use sector, page, block, cluster, record, and chunk as interchangeable terms. Every descriptor must identify its layer and unit.

## 2. Layered encoding model

Represent a storage observation as independently versioned layers:

1. **Semantic:** domain entity, document, event, relationship, unit, identity, and time semantics.
2. **Application serialization:** JSON/XML/CSV/Parquet/RDF/PDF, record/document/graph serialization, codec and schema.
3. **Database physical organization:** heap or clustered table, B-tree, LSM tree, column segment, graph adjacency/index, WAL/redo/undo, snapshot, compression, encryption.
4. **Filesystem/object:** file, directory, inode/MFT record, extent, cluster, allocation bitmap, journal, snapshot, object key/version.
5. **Block-device interface:** logical block addressing, logical sector size, physical sector size if exposed, flush/discard semantics.
6. **Media/device:** magnetic sectors, flash pages/erase blocks, optical recording structures, controller mapping, ECC, wear leveling.
7. **Transport/host:** SATA, SAS, NVMe, USB, virtio, iSCSI, Fibre Channel, network filesystem, cloud API, hypervisor/virtual disk.

Some layers are omitted or virtualized. A cloud object store may expose object keys and byte ranges without a customer-visible filesystem or block device. A VM disk's virtual sectors need not correspond to host physical sectors.

## 3. Common device and allocation units

| Unit | Meaning | Required distinction |
|---|---|---|
| Logical sector size | Smallest addressable block exposed by a device interface | Does not establish physical write granularity |
| Physical sector size | Underlying sector/write granularity when reported | May be hidden or emulated |
| 512e | 512-byte logical sectors on 4096-byte physical sectors | Misaligned writes may require read-modify-write |
| 4Kn | 4096-byte logical and physical sectors | Host/filesystem compatibility matters |
| Filesystem block/cluster | Filesystem allocation granularity | File length may be smaller than allocated space |
| Database page | Database engine storage unit | Engine/version/build/configuration dependent |
| NAND page/erase block | Flash program/read and erase units | FTL makes mapping indirect |
| Object multipart/chunk | API upload or service storage granularity | Not proof of physical layout |
| Memory page | Virtual-memory mapping/protection unit | Not a disk sector |

A logical file offset is not a physical platter/flash coordinate. Extents, RAID, thin provisioning, snapshots, compression, encryption, FTL, virtualization, and cloud abstraction break simple offset-to-location assumptions.

## 4. Filesystem families

The following are common logical structures, not complete on-disk specifications. Version, feature flags, options, and platform affect layout.

| Filesystem | Common organization | Features and cautions |
|---|---|---|
| FAT12/16/32 | Allocation-table chains, clusters, directory entries | Broad compatibility; limited permissions and journaling; FAT32 size limits |
| exFAT | Allocation bitmap, FAT chains where needed, clusters | Removable media; feature support varies |
| NTFS | MFT records, attributes, data runs/extents, clusters | Journaling, ACLs, alternate data streams, compression, EFS, sparse files |
| ReFS | Tree-based metadata and extents | Integrity/resiliency features depend on version and deployment |
| ext2/3/4 | Block groups, superblocks, inodes, extents (ext4) | Journaling and checksums depend on version/features |
| XFS | Allocation groups, inodes, extents, B+ trees | Metadata journal, checksums/reflink depending on feature set |
| Btrfs | Copy-on-write B-trees, extents | Snapshots, checksums, compression, RAID profiles; feature compatibility matters |
| ZFS | Pools, metaslabs, copy-on-write trees and blocks | End-to-end checksums, snapshots, compression, encryption; vdev topology and feature flags matter |
| APFS | Containers, volumes, copy-on-write metadata and extents | Snapshots, clones, encryption; Apple ecosystem |
| HFS+ | Catalog B-tree, extents overflow, allocation bitmap | Legacy Apple format; resource forks and Unicode/case behavior |
| UFS/FFS | Cylinder groups, inodes, direct/indirect block pointers | Platform variants differ |
| F2FS | Log-structured flash-aware segments and node/data blocks | Checkpointing and roll-forward recovery |
| ISO 9660/UDF | Optical volume descriptors, directory records, extents | Mastered vs rewritable media differ |
| NFS/SMB | Remote namespace and protocol operations | Server controls actual filesystem, ACLs, caching, snapshots |
| Object stores | Object keys, metadata, versions, multipart objects | Not POSIX filesystems by default; semantics are service-specific |

A mounted path may be a network share, FUSE mount, container overlay, encrypted volume, virtual disk, or object-backed gateway. Do not infer filesystem or device from a filename or path.

### Filesystem descriptor fields

Record filesystem family/implementation/version/features; volume identity; allocation unit; inode/MFT/object identifier; logical and allocated file size; sparse/compressed/encrypted flags; extents if safely available; timestamps and their semantics; permissions/ACLs/xattrs/alternate streams; journal/log/checkpoint/snapshot identifiers; checksum algorithm and coverage; mount options; case and Unicode normalization behavior; evidence source, tool/version, observation time, privilege, confidence, and limitations.

An extent map is an observed logical allocation mapping, not stable physical placement. Copy-on-write, defragmentation, compaction, snapshots, TRIM, remapping, and writes can change it.

## 5. File-format encoding versus storage allocation

| Format family | Application-level encoding | What filesystem/device sees |
|---|---|---|
| TXT/Markdown/HTML/XML/JSON/YAML | Byte stream, character encoding, syntax | Ordinary file bytes; filesystem does not understand semantic fields |
| JSONL/NDJSON/CSV/TSV | Records/rows separated by delimiters or newlines | Byte stream; record boundaries may cross filesystem blocks |
| XLSX/ODS/DOCX/PPTX/EPUB | ZIP-like package with XML, media, relationships, metadata | One file; package members are not filesystem files unless extracted |
| Parquet/ORC | Columnar files, row groups/stripes, pages, metadata | File extents; internal pages are not device sectors |
| Arrow IPC/Feather | Columnar buffers and schema metadata | File bytes or memory buffers; Arrow buffers are not sectors |
| PDF/PDF-A | Objects, streams, cross-reference structures, embedded resources | File bytes; document pages are not filesystem pages |
| RDF serializations | Triples/quads, terms, graph names, datatypes, language tags | File bytes; graph semantics are independent of allocation |
| GeoTIFF/COG | TIFF directories, tiles/strips, geospatial metadata | File bytes/extents; tiles are not physical disk blocks |
| NetCDF/HDF5/Zarr | Groups, dimensions, chunks, datasets, attributes | One file or a directory/object-key collection; chunks differ from device units |
| WARC/ZIP/TAR/BagIt | Container headers, member streams, manifests, checksums | Archive file or bundle; member offsets are not independent files unless extracted |
| Audio/video | Frames, packets, samples, timestamps, codec blocks | Container bytes; filesystem does not understand frame semantics |

Application chunks/pages/tiles may be larger or smaller than filesystem blocks and device sectors. Chunk alignment can be a performance optimization, not a semantic equivalence.

## 6. Database families and common physical patterns

These are common implementation patterns, not guaranteed byte layouts for every version/deployment.

| Database family / examples | Common physical pattern | Persisted structures and translation |
|---|---|---|
| PostgreSQL | Heap pages, tuple versions, B-tree indexes, TOAST | Relation files, FSM/visibility maps, WAL, checkpoints; MVCC means table bytes alone do not express full history |
| MySQL/MariaDB InnoDB | Clustered B+ tree, secondary indexes, pages/extents | Tablespaces, redo/undo, doublewrite; page and row formats vary |
| SQLite | B-tree pages in database file; optional WAL | Header, page 1, freelist, b-tree pages, WAL/SHM; consistent backup must account for journal mode |
| SQL Server | Common 8 KiB page model, extents, allocation maps | Data/log files, transaction log; engine features affect representation |
| Oracle | Data blocks, extents, segments, tablespaces | Datafiles, control files, redo/undo; block size configurable |
| MongoDB/WiredTiger | B-tree-like stores, pages, compression, checkpoints | Collection/index files, journal; BSON API semantics differ from engine file encoding |
| CouchDB | Append-oriented B-tree and revision structures | Database files, compaction, sequence/revision metadata |
| Redis | In-memory structures plus optional RDB/AOF persistence | Runtime structures differ from RDB/AOF encodings; persistence configurable |
| RocksDB/LevelDB | Log-structured merge tree | WAL, memtables, SSTables, MANIFEST, compaction |
| Cassandra/ScyllaDB/HBase/Bigtable | Partitioned LSM-like storage | Commit log/WAL, memtables, SSTables/HFiles, indexes, compaction |
| Neo4j | Node/relationship/property records and indexes | Store files, transaction logs, schema/index metadata; use supported APIs |
| RDF stores | Triple/quad indexes, dictionaries, named-graph metadata | Jena/GraphDB/Virtuoso/RDF4J physical layouts are vendor-specific |
| Elasticsearch/OpenSearch/Solr | Lucene immutable segments and merges | Translogs, segment files, commit points, mappings/analyzers; index is often derived |
| InfluxDB/TimescaleDB/Prometheus | Time-partitioned chunks/blocks and series indexes | Timestamp precision, labels, units, retention, downsampling matter |
| DuckDB | Columnar vectors, row groups, database-file structures | Use supported engine APIs; internal format is versioned |
| Warehouses/lakehouses | Distributed columnar files, manifests, snapshots | Parquet/ORC, Iceberg metadata, Delta log, Hudi timeline; logical table may span many objects |
| Vector stores | Product-specific ANN indexes and vector payloads | Preserve embedding model/version/dimension/metric/chunk provenance; similarity is not verification |
| Kafka/Redpanda | Append-only partitioned segments and indexes | Partition/offset/time indexes; ordering is partition-scoped, not global |

Do not assume page size, byte order, index format, compression, encryption, or record layout without versioned evidence. Prefer documented exports, consistent backups, and supported APIs over raw-file parsing.

## 7. Cross-layer translation rules

| Translation | Safe representation | What is not automatically preserved |
|---|---|---|
| File bytes → filesystem object | Content, logical size, path/key, metadata, digest | Physical placement, ACLs, sparse regions, alternate streams, snapshots |
| Filesystem → block device | Reported sector sizes and device identity through supported APIs | Stable physical location, FTL mapping, RAID/virtual mapping |
| Database → normalized records | Logical rows/documents/edges and schema via official APIs | WAL history, internal indexes, transaction IDs, fragmentation |
| Database → backup | Engine-consistent snapshot at a defined point | Portability across engine versions/products |
| Parquet/HDF5/Zarr chunks → storage blocks | Parser-reported chunk/row-group offsets and lengths | One-to-one mapping to filesystem blocks or device sectors |
| RDF → relational tables | Explicit graph-aware mapping | Named graphs, blank nodes, language/datatype tags, inference/provenance unless mapped |
| Object store → filesystem view | Object content/key and selected metadata | POSIX locking, atomic rename, directory semantics, ACL equivalence |
| RAM page → persistent checkpoint | Explicit application serialization | Pointer identity, process address space, unsynchronized transient state |

Every translation declares source/target layer, method/version, assumptions, preserved/omitted properties, reversibility, and lineage. If the mapping is not bijective, do not call it lossless.

## 8. Evidence model and inference guardrails

Each descriptor records:
- layer: semantic, serialization, database, filesystem, block_device, media, transport, or memory;
- technology, implementation, exact version/build when known;
- unit name, unit bytes, unit scope, and whether observed/configured/inferred/documented;
- encoding, byte order, compression, encryption, checksum, and codec only when known;
- mapping to the next layer: stable, indirect, virtualized, or opaque;
- features/configuration; evidence source/tool/version/time/privilege/confidence; limitations.

Evidence grades:
- DIRECT_OBSERVATION: supported OS/device/database interface with method/version.
- DOCUMENTED_CONFIGURATION: authoritative config or vendor documentation for exact deployment/version.
- DECLARED_BY_PROVIDER: provider assertion not independently verified.
- INFERRED: indirect evidence plus explicit assumptions/confidence.
- UNKNOWN: not established.
- CONFLICTING: reliable observations disagree; preserve both and block conclusions requiring resolution.

Mandatory rules:
1. Logical sector size does not establish physical sector size.
2. Filesystem allocation unit is not device sector size.
3. Database page size is not inferred from filesystem or device units.
4. File offsets/extents do not establish stable physical media placement.
5. Exchange format does not reveal a provider's database backend.
6. Host-visible logical block addresses do not reveal stable NAND placement.
7. A 4 KiB I/O does not prove 4 KiB physical sectors.
8. A database family does not prove its page size.

## 9. Safe inspection

Prefer read-only OS, filesystem, database, and cloud APIs. Do not write raw sectors, alter partition tables, mount unknown media read-write, or run repair/recovery utilities as discovery. Do not bypass encryption or access controls. Raw-device imaging is a separate explicitly authorized workflow with scope, chain-of-custody, write-blocking, hashes, and legal/retention review. Deleted/unallocated space, slack space, journal remnants, and recovered fragments are not complete/current records. Record whether evidence is logical file content, allocated bytes, device-level data, or a forensic image.

Never assume a copy preserves ACLs, xattrs, alternate streams, resource forks, sparse regions, hard links, timestamps, or snapshot history. Declare copy mode and verify.

## 10. Formal tests and implementation boundary

Test that:
- logical and physical sector sizes are separate;
- 512e and 4Kn are distinguished;
- filesystem allocation and database page units remain separate;
- logical length and allocated size remain distinct;
- VM/RAID/network/object abstractions are represented;
- FTL prevents claims of stable flash placement;
- format-internal chunks are not conflated with filesystem blocks;
- unknown versions/features remain unknown/needs-review;
- logical database exports do not claim physical equivalence;
- WAL/journal sidecars are considered for consistency;
- lossy copies record omitted metadata;
- read-only discovery never triggers repair, raw writes, or code execution;
- conflicting observations remain visible.

This phase defines taxonomy, descriptors, and formal checks. It does not implement raw disk readers, filesystem parsers, forensic carving, database-file parsers, or device drivers. Those require specialized libraries, version-specific specifications, test images, security review, and separate authorization.

Suggested sequence: read-only device/filesystem inventory; database engine/backup metadata adapters; format-level chunk/page metadata readers using supported libraries; cross-layer consistency checks; separately approved forensic acquisition only if needed.
