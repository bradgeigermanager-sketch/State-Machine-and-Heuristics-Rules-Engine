## Trust & Security Template — *Who do we believe, what can they do, and how do we prove it?*

### Part 0: The System in One Sentence

**Fill in:**

> This system has **[actors]** that can **[actions]** on **[objects]** in **[namespaces]**, where **[actors]** are **[trusted / untrusted / semi-trusted]**, and the system must **[guarantee]** even if **[actor is malicious / buggy / compromised]**.

**Examples:**
- *Knowledgebase:* Has **devices + central** that can **edit, delete, replace** on **notes** in **vaults**, where **devices are trusted to author their own edits, central is trusted to relay but not to read (E2EE) or author**, and the system must **never allow a device to author another device's edit, never allow central to read #private notes** even if **central is compromised**.
- *Network:* Has **routers + peers** that can **advertise, withdraw** on **routes** in **VRFs**, where **peers are trusted to advertise their own prefixes, but not others'**, and the system must **never accept a forged route, never leak between VRFs** even if **a peer is malicious**.
- *Database:* Has **transactions + replicas** that can **insert, update, delete** on **rows** in **tenants**, where **transactions are trusted for their own tenant only**, and the system must **never allow tenant A to read tenant B's rows** even if **a replica is compromised**.
- *Config:* Has **controllers + operators + devices** that can **edit, commit, apply** on **configs** in **environments**, where **controllers are trusted to propose, devices are trusted to validate**, and the system must **never apply a broken or unauthorized config** even if **controller is compromised**.

**Check:** If your sentence says "all actors are trusted," you are lying. In any real system, some actors are buggy, some are compromised, some are curious. Write down who is *not* trusted, and for what.

---

### Part 1: Actors & Trust — *Who is who, and what do we trust them for?*

Trust is not binary. Trust is scoped: "I trust you to do X, but not Y."

| # | Question | Your Answer |
| --- | --- | --- |
| 1.1 | **What are the Actor Types?** | Example: `Phone`, `Laptop`, `Central`, `Router`, `Peer`, `Controller`, `Operator`, `Replica`, `Client` |
| 1.2 | **What is the Trust Level for Each Actor?** | Choose: **Fully Trusted** (can do anything) / **Semi-Trusted** (can do X, not Y) / **Untrusted** (can do nothing without verification) / **Curious** (can relay, but must not read) |
| 1.3 | **What is the Trust Scope?** What is each actor trusted to say about *itself* vs. *others*? | Example: `Phone is trusted to say "I edited this note", but not "Laptop edited this note"` |
| 1.4 | **What happens if Trust is Violated?** | Example: `Quarantine actor, reject its messages, alert operator` |

**Fill in Actor Trust Table:**

| Actor Type | Trust Level | Trusted To Author? | Trusted To Relay? | Trusted To Read? | Trusted To Delete? | What Is It NOT Trusted To Do? |
| --- | --- | --- | --- | --- | --- | --- |
| Example: Phone | Semi-Trusted | Yes, own edits only | No (only via Central) | Yes, own vaults only | Yes, own notes only | Cannot author Laptop's edits, cannot read other user's vaults |
| Example: Central | Curious / Semi-Trusted | No, cannot author | Yes, can relay | No, if E2EE — cannot read content, only metadata | No | Cannot author, cannot read content, cannot delete without device ack |
| Example: Router (Peer) | Semi-Trusted | Yes, own prefixes only | Yes, can relay with AS-Path | No, cannot read payload (if encrypted) | Yes, own routes only | Cannot author other AS's prefixes |
| Example: Controller | Semi-Trusted | Yes, can propose config | Yes | Yes, can read config | No, cannot delete without approval | Cannot apply config without device validation |
|  |  |  |  |  |  |  |

**Rules:**
1.  **Trust is scoped, not global.** Never write "Actor is trusted." Write "Actor is trusted to do X, for objects in namespace Y, with proof Z."
2.  **Curious actors exist.** Central, cloud, transit router — they can relay, but they must not read. If you treat a curious actor as fully trusted, you will leak data when they are compromised or curious.
3.  **Least Privilege.** Each actor gets the minimum trust needed to do its job. Phone does not need to read other users' vaults. Central does not need to author notes. Router does not need to read packet payload.
4.  **Trust must be revocable.** If an actor is compromised, you must be able to revoke its trust. Revocation must propagate faster than the actor can do damage.

---

### Part 2: Identity & Authentication — *How do we prove who an actor is?*

| # | Question | Your Answer |
| --- | --- | --- |
| 2.1 | **What is the Actor Identity?** How is an actor identified? | Example: `Device ID (UUID) + Public Key`, `Router ID + AS Number + Certificate`, `User ID + Token` |
| 2.2 | **How is Identity Established?** How does an actor get its identity? | Example: `Device generates keypair on first run, registers public key with central`, `Router gets certificate from CA` |
| 2.3 | **How is Authentication Done?** How does actor prove it is who it claims? | Choose: **Signature** / **Token** / **Certificate** / **Password** / **Mutual TLS** / **API Key** |
| 2.4 | **How Often is Authentication?** Per connection, per message, per operation? | Example: `Per connection (TLS handshake), then per message signature`, `Per BGP session (TCP-AO), then per UPDATE (RPKI)` |
| 2.5 | **What is the Key Rotation?** How often do keys rotate, and what happens on rotation? | Example: `Device key rotates every 90 days, old key kept for 30 days to verify old edits` |
| 2.6 | **What is the Revocation?** How do you revoke an actor's identity? | Example: `Device de-authorized via central, revocation list pushed to all devices`, `Certificate revocation via CRL / OCSP` |

**Authentication Taxonomy:**

| Method | How It Works | Strength | When to Use |
| --- | --- | --- | --- |
| **Signature (Public Key)** | Actor signs message with private key, verifier checks with public key | Strong, per-message, non-repudiable | Need to prove authorship of each edit, need audit |
| **Token (Bearer)** | Actor presents token, verifier checks token is valid | Medium, token can be stolen | Need simple auth for API, token is short-lived |
| **Certificate / mTLS** | Both sides present certificates, verify via CA | Strong, per-connection, mutual | Need mutual auth, e.g., device ↔ central, router ↔ peer |
| **Password** | Actor presents password, verifier checks hash | Weak, password can be guessed / stolen | Only for user login, never for machine-to-machine |
| **API Key** | Actor presents key, verifier checks key | Weak, key can be leaked | Only for low-risk, internal services |

**Your Authentication:** [Signature / Token / Certificate / mTLS / Hybrid] because [reason]

**Example — Knowledgebase:** Device authenticates via mTLS to Central (per connection), then signs each edit with device private key (per message). Central verifies signature, but does not need to know device private key. Device key rotates every 90 days.

**Example — Network:** BGP peer authenticates via TCP-AO (per session), then RPKI verifies route origin (per UPDATE). Router verifies that peer is authorized to advertise that prefix.

**Rules:**
1.  **Authentication must be per-message for authorship.** Per-connection auth is not enough to prove authorship. If Central relays Phone's edit to Laptop, Laptop must be able to verify that Phone authored it, not Central. That requires per-message signature, not just TLS.
2.  **Identity must be stable.** Actor ID must not change on rotation. If you rotate key, keep same Actor ID, add new key. If you change Actor ID, version vectors break.
3.  **Revocation must propagate.** If you revoke a device, all actors must learn about revocation quickly. If revocation is slow, revoked device can keep sending edits.

---

### Part 3: Authorization — *What is an actor allowed to do?*

Authentication says "Who are you?" Authorization says "What can you do?"

| # | Question | Your Answer |
| --- | --- | --- |
| 3.1 | **What is the Authorization Model?** | Choose: **RBAC** (Role-Based) / **ABAC** (Attribute-Based) / **ACL** (Access Control List) / **Capability** / **Policy (Deny by Default)** |
| 3.2 | **What are the Permissions?** | Example: `Create, Read, Edit, Delete, Replace, Fork, Move, Share, Admin` — List all. |
| 3.3 | **What is the Scope of Permission?** Is permission per-object, per-namespace, per-actor, per-operation? | Example: `Phone can Edit notes in Work vault, but not in Personal vault`, `Router can Advertise routes in VRF-A, but not VRF-B` |
| 3.4 | **Who Defines Authorization?** | Example: `User defines who can read their vault`, `Admin defines who can advertise which prefixes`, `Tenant defines who can read its rows` |
| 3.5 | **Where is Authorization Enforced?** At source, at relay, at destination, or all? | Must be: **At destination, always.** Source and relay can also check, but destination must check. If you only check at source, a malicious relay can bypass it. |
| 3.6 | **What is the Default?** If no rule matches, allow or deny? | Must be: **Deny by default** for security. Allow by default is a leak. |

**Authorization Table:**

| Actor | Object / Namespace | Permission | Condition | Example |
| --- | --- | --- | --- | --- |
| Example: Phone | Vault `Work` | Read, Edit, Create, Delete | Own vault only | Phone can edit Work notes |
| Example: Phone | Vault `Personal` | Read, Edit | Own vault only, but cannot sync to Central if #private | Phone can edit Personal, but Central cannot read #private |
| Example: Central | Vault `Work` | Relay, Store (metadata + encrypted content) | Cannot Read content (E2EE), Cannot Author | Central can relay Work notes, but cannot read them |
| Example: Laptop | Vault `Work` | Read, Edit, Create, Delete, Share | Own vault only | Laptop can share Work notes |
| Example: BGP Peer A | VRF `Customer-A` | Advertise routes for prefix `10.0.0.0/8` | Only own prefixes, must have RPKI | Peer A can advertise its own prefix |
| Example: BGP Peer A | VRF `Customer-B` | None | Deny | Peer A cannot advertise Customer B's routes |
|  |  |  |  |  |

**Rules:**
1.  **Enforce at destination.** Always. If you only enforce at source, a compromised relay can forge. Destination must verify signature + authorization.
2.  **Deny by default.** If no rule allows it, deny it. Log the denial.
3.  **Authorization must be per-namespace.** Phone's permission in Vault A is not permission in Vault B. Router's permission in VRF-A is not permission in VRF-B. If you have global permission, you have a leak.
4.  **Authorization must be versioned.** If you change authorization (e.g., revoke a device), old authorizations must expire. Use TTL / version for auth rules.

**Check:** Can a Phone read a note in a vault it doesn't have permission for? If you say "It shouldn't," that's not a check — it's hope. Write down where the check happens (destination) and what happens on failure (deny + log + quarantine if repeated).

---

### Part 4: Provenance & Non-Repudiation — *Who said what, and can they deny it?*

Provenance is "I heard this from X, who heard it from Y." Non-repudiation is "X cannot deny it said this."

| # | Question | Your Answer |
| --- | --- | --- |
| 4.1 | **What is Provenance?** Do you preserve origin? | Example: `Version vector includes actor ID`, `AS-Path preserves origin`, `Sync packet includes original author ID, not relayer ID` |
| 4.2 | **How is Provenance Preserved on Relay?** When Central relays Phone's edit to Laptop, does Laptop know it came from Phone? | Must be: **Yes.** Relayer must not strip provenance. Relayer must append its own ID, not replace origin. |
| 4.3 | **What is the Chain?** How long is the provenance chain? | Example: `Phone → Central → Laptop (chain: Phone, Central)`, `Origin AS → Transit AS → Peer (AS-Path: 100, 200, 300)` |
| 4.4 | **What is Non-Repudiation?** Can author deny it authored an edit? | Example: `No, because edit is signed with device private key, signature is in log` |
| 4.5 | **What is the Audit Log?** Do you log who did what, when, with what proof? | Example: `Log: actor, operation, object ID, version, signature, timestamp` — Must be append-only, tamper-evident. |
| 4.6 | **What is the Tamper Evidence?** How do you know log was not tampered with? | Example: `Hash chain: each log entry hashes previous entry`, `Merkle tree`, `Signed log` |

**Provenance Taxonomy:**

| Provenance Type | How It Works | Example |
| --- | --- | --- |
| **Origin Only** | Keep only origin actor, drop relayers | `Edit authored by Phone` — simple, but loses path |
| **Full Chain** | Keep full chain of relayers | `Phone → Central → Laptop` — full audit, but chain grows |
| **Version Vector** | Vector includes all actors that contributed | `{Phone:6, Laptop:7}` — shows who contributed, not order |
| **Path (AS-Path style)** | Ordered list of actors that relayed | `AS-Path: 100 200 300` — shows path, can detect loops |

**Your Provenance:** [Origin Only / Full Chain / Version Vector / Path] because [reason]

**Rules:**
1.  **Relay ≠ Author.** Relayer must not claim to be author. If Central relays Phone's edit, it must preserve Phone as author. If it replaces author with itself, Laptop can't verify.
2.  **Provenance must be verifiable.** If provenance says "Phone authored this," Laptop must be able to verify signature. If provenance is just a string "Phone," anyone can forge it.
3.  **Audit log must be append-only.** Never delete or mutate log entries. If you do, you lose non-repudiation. If you need to delete for privacy (GDPR), you must have a separate process: "Log entry deleted per GDPR, with proof of deletion."
4.  **Loops must be detected.** If provenance chain shows same actor twice, it's a loop. Drop it. This is how BGP detects loops via AS-Path.

**Example — Knowledgebase:** Phone signs edit, includes `author=Phone, version={P:6}`. Central relays, appends `relayed_by=Central`, does not change author. Laptop verifies signature is from Phone, checks that Central is authorized to relay, accepts.

**Example — Network:** Origin AS signs route with RPKI, includes `origin=AS100`. Transit AS appends itself to AS-Path: `100, 200`. Peer verifies RPKI, checks AS-Path for loops, accepts.

---

### Part 5: Confidentiality — *Who can read it?*

| # | Question | Your Answer |
| --- | --- | --- |
| 5.1 | **What is Confidential?** What data is sensitive? | Example: `Note content if #private`, `Packet payload`, `PII in rows`, `Config secrets` |
| 5.2 | **What is the Encryption Model?** | Choose: **Transport Only** (TLS, data is plaintext on central) / **At-Rest** (encrypted on disk, plaintext in memory) / **End-to-End (E2EE)** (encrypted on device, central cannot read) / **None** |
| 5.3 | **Who Can Read?** Who has keys to decrypt? | Example: `E2EE: Only devices in vault have keys, Central cannot read`, `Transport: Central can read, but attacker on wire cannot` |
| 5.4 | **What is the Key Management?** How are keys generated, distributed, rotated, revoked? | Example: `Vault key generated on first device, shared via secure channel to other devices, rotated on device revocation` |
| 5.5 | **What is the Metadata Leakage?** Even if content is encrypted, what metadata leaks? | Example: `Central sees note IDs, titles, timestamps, sizes, even if content is encrypted` — Metadata is data. Write down what leaks. |
| 5.6 | **What is the Cross-Namespace Leakage?** Can data from Namespace A leak to Namespace B via cache, log, error message? | Example: `Phone shows "Note in Work vault" in search for Personal vault — leak via search index` |

**Confidentiality Taxonomy:**

| Model | Who Can Read? | Cost | When to Use |
| --- | --- | --- | --- |
| **None** | Anyone | Low | Public data, no secrets |
| **Transport Only (TLS)** | Anyone on endpoints, but not on wire | Low | Need to protect wire, but central is trusted |
| **At-Rest** | Anyone with access to server, but not with disk stolen | Medium | Need to protect disk theft, server is trusted |
| **End-to-End (E2EE)** | Only devices / actors with keys, central cannot read | High (key management, search is hard) | Central is curious / untrusted, content is sensitive |

**Your Confidentiality:** [None / Transport / At-Rest / E2EE / Hybrid] because [reason]

**Example — Knowledgebase:** Hybrid — `Work` notes: Transport + At-Rest (Central is trusted for Work). `#private` notes: E2EE (Central cannot read, only devices can). Metadata (titles) is not encrypted, so Central can show list, but cannot read content.

**Example — Network:** Transport: BGP session is encrypted (TCP-AO), but routes are not confidential — they are public. Packet payload may be encrypted (IPsec), but header is not.

**Rules:**
1.  **Metadata is data.** If you encrypt content but not metadata, you leak: "User has a note titled 'Launch Plan' with 5 edits at 2am." Write down what metadata leaks.
2.  **E2EE makes search hard.** If content is encrypted, central cannot search it. You need client-side search, or searchable encryption. If you need server-side search, you cannot have E2EE for that field.
3.  **Key rotation must re-encrypt.** If you rotate vault key, old content encrypted with old key must be re-encrypted, or old key must be kept. If you lose old key, you lose old content.
4.  **Cross-namespace leak via cache is a bug.** If Phone caches Work notes and Personal notes in same cache, and search returns Work note when searching Personal, that's a leak. Cache must be per-namespace.

---

### Part 6: Integrity — *How do we know data wasn't tampered with?*

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1 | **How is Integrity Verified?** | Choose: **Hash** (SHA-256) / **Signature** (private key) / **MAC** (shared key) / **Checksum** |
| 6.2 | **What is Hashed / Signed?** Content, metadata, version, or all? | Example: `Sign: content + version + object ID + namespace`, `Hash: content` |
| 6.3 | **When is Integrity Checked?** On receipt, on storage, on read, or all? | Must be: **On receipt, always.** Also on read if storage is untrusted. |
| 6.4 | **What Happens on Integrity Failure?** | Example: `Reject, quarantine sender, alert operator, do not store` |
| 6.5 | **What is the Version Integrity?** How do you know version vector wasn't tampered with? | Example: `Version vector is signed with edit`, `Version is part of signed payload` |

**Rules:**
1.  **Sign the version, not just content.** If you sign content but not version, an attacker can replay old content with new version, or new content with old version. Sign `content + version + object ID + namespace`.
2.  **Check on receipt.** Never store unverified data. If you store it and check later, you have already stored bad data.
3.  **Reject, don't fix.** If integrity fails, reject. Don't try to fix it. Fixing is guessing.

---

### Part 7: Availability & DoS — *Can an attacker take us down?*

| # | Question | Your Answer |
| --- | --- | --- |
| 7.1 | **What is the Rate Limit?** How many operations per actor per time? | Example: `Phone: max 100 syncs/min`, `Peer: max 1000 BGP UPDATEs/min`, `Tenant: max 100 writes/sec` |
| 7.2 | **What is the Quota?** How much storage / bandwidth per actor / namespace? | Example: `Vault: max 10GB`, `Tenant: max 1000 rows`, `Peer: max 1000 routes` |
| 7.3 | **What is the Resource Exhaustion Protection?** | Example: `Per-namespace queues, per-tenant rate limits, drop if queue full, reject if quota exceeded` |
| 7.4 | **What is the Amplification?** Can one small input cause large output? | Example: `One sync packet triggers fan-out to 100 devices — amplification 100x`, `One BGP UPDATE triggers flood to all peers` — Amplification must be bounded. |
| 7.5 | **What is the Poisoned Update Protection?** Can one bad update poison all? | Example: `Validate before relay, quarantine sender on validation fail, don't relay invalid updates` |
| 7.6 | **What is the Sybil Protection?** Can attacker create many fake actors? | Example: `Device registration requires invitation, Peer requires certificate from CA` |

**Rules:**
1.  **Rate limit per actor, not globally.** If you have global rate limit, one bad actor will block all good actors. Rate limit per actor, per namespace.
2.  **Quota per namespace.** If one vault fills disk, it must not fill disk for other vaults. Quota per namespace.
3.  **Validate before relay.** If you relay invalid updates, you amplify the attack. Validate, then relay. If invalid, drop and quarantine sender.

---

### Part 8: Privacy & Compliance — *What does the law require?*

| # | Question | Your Answer |
| --- | --- | --- |
| 8.1 | **What is the Data Retention?** How long do you keep data? | Example: `Notes: until user deletes, then 30 days in Trash, then GC`, `Logs: 90 days` |
| 8.2 | **What is the Deletion Policy?** How do you delete per GDPR / compliance? | Example: `Delete Wins (see Consistency), tombstone kept 30 days, then GC, audit log kept with hash only` |
| 8.3 | **What is the Right to be Forgotten?** Can user request deletion of all their data? | Example: `Yes — delete all vaults, all versions, all logs with content, keep only hash in audit log` |
| 8.4 | **What is the Data Residency?** Where must data stay? | Example: `Tenant A data must stay in EU region, Tenant B in US` — Affinity policy. |
| 8.5 | **What is the Audit for Compliance?** Can you prove who accessed what, when? | Example: `Log: actor, operation, object, timestamp, signature` |

**Rule:** Compliance deletion is Delete Wins, not Fork. If user requests GDPR deletion, you must not Fork the edit. You must delete, even if it loses work. Compliance overrides consistency. Write that down as an exception in Consistency template.

---

### Part 9: The Attack Checklist — *Fill This In For Every Attack*

| Attack | How Would It Work in Your System? | How Do You Prevent? | How Do You Detect? | What Happens If It Succeeds? |
| --- | --- | --- | --- | --- |
| **Forge another actor's edit** | Phone forges Laptop's edit | Signature with Laptop's key, Phone doesn't have it | Signature verification fails | Reject, quarantine Phone |
| **Replay old edit** | Attacker replays old sync packet | Version vector check, nonce, timestamp | Version is older than current, reject | Reject as stale |
| **Read other tenant's data** | Tenant A reads Tenant B's rows | Namespace in lookup key, authorization check at destination | Authorization fails, log | Deny, alert |
| **Poison route / config** | Peer advertises false route | RPKI, validation, quarantine | Validation fails | Reject, quarantine peer |
| **Eavesdrop on wire** | Attacker sniffs sync packets | TLS / mTLS, E2EE for #private | N/A — encryption prevents reading | Cannot read if encrypted |
| **DoS: Flood with sync packets** | Attacker sends 100k syncs/sec | Rate limit per actor, per-namespace queue | Rate limit triggers | Drop, quarantine |
| **Sybil: Create 1000 fake devices** | Attacker creates fake devices to overwhelm central | Device registration requires invitation / certificate | Registration fails | Reject |
| **Cross-namespace leak via cache** | Phone cache returns Work note when searching Personal | Per-namespace cache, per-namespace search | Cache miss, or test | Fix cache, audit |
| **Rollback attack** | Attacker replays old version as new | Version vector check, signature includes version | Version is ancestor, reject | Reject |

**Check:** If any cell is blank, you don't have a defense for that attack. That's a vulnerability.

---

### Part 10: The One-Page Summary

**My Trust & Security:**

- **Actors:** [List, with trust level]
- **Authentication:** [Signature / mTLS / Token — Per-message or per-connection?]
- **Authorization:** [RBAC / ABAC / ACL — Enforced at destination, Deny by default]
- **Provenance:** [Origin Only / Full Chain / Version Vector — Relay ≠ Author]
- **Confidentiality:** [None / Transport / At-Rest / E2EE — Who can read? What metadata leaks?]
- **Integrity:** [Hash / Signature — What is signed? When checked?]
- **Availability:** [Rate limit per actor, Quota per namespace, Validate before relay]
- **Compliance:** [Retention, GDPR Delete Wins, Data residency]
- **Guarantee:** [What do we never do? Example: "We never allow a relayer to author. We never allow cross-namespace read. We never store unverified data. We never allow central to read #private notes."]

**Example — Knowledgebase:**
- Actors: Phone (Semi-Trusted, own edits only), Laptop (Semi-Trusted), Central (Curious, relay only, cannot author or read #private)
- Authentication: mTLS per connection + Signature per message
- Authorization: ABAC — Phone can Edit own vaults, Central can Relay but not Read #private, Enforced at destination, Deny by default
- Provenance: Full Chain + Version Vector — Relay preserves origin
- Confidentiality: Hybrid — Work: Transport + At-Rest, #private: E2EE, Metadata (titles) leaks to Central
- Integrity: Sign content + version + ID + namespace, check on receipt
- Availability: Rate limit 100 syncs/min per device, Quota 10GB per vault, Validate before relay
- Compliance: Delete Wins for GDPR, 30 days tombstone, audit log with hash only
- Guarantee: We never allow Central to author. We never allow cross-vault read. We never store unverified edit.

**Example — Network:**
- Actors: Routers (Semi-Trusted, own prefixes only), Peers (Semi-Trusted, own AS only)
- Authentication: TCP-AO per session + RPKI per UPDATE
- Authorization: ACL — Peer can Advertise own prefixes only, Enforced at destination (receiving router), Deny by default
- Provenance: AS-Path — Relay appends, does not replace origin
- Confidentiality: Transport only — Routes are public, payload may be encrypted
- Integrity: RPKI signature, check on receipt
- Availability: Rate limit 1000 UPDATEs/min per peer, Quota 1000 routes per peer, Validate before relay
- Compliance: Log all BGP UPDATEs for audit
- Guarantee: We never accept route without RPKI. We never allow peer to advertise another AS's prefix. We never leak between VRFs.

---

## How To Use This With The Other Templates

- **Lifecycle** = What states can an object be in?
- **Topology** = What does each actor know?
- **Consistency** = What happens on concurrent moves?
- **Decision** = Which candidate do we pick?
- **Execution** = How do we execute that pick fast?
- **Failure** = What happens when things break?
- **Trust** = Who do we believe, what can they do, and how do we prove it?

**Workflow:**
1. For each operation in Lifecycle, go to Trust and ask: "Who can do this operation, on which objects, in which namespace, with what proof?"
2. For each candidate in Decision, go to Trust and ask: "Is this candidate signed by someone authorized to author it? If not, reject it before you even compute cost."
3. For each actor in Topology, go to Trust and ask: "What is this actor's trust level? Can it read? Can it relay? Can it author?"

**Audit:** Take an existing system and ask: "Can Central author a note? Can Tenant A read Tenant B's data? Can a Peer advertise another AS's prefix?" If answer is "It shouldn't, but we don't check," you have a vulnerability. The check must be at destination, with signature, with log.

---
