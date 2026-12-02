# B4 · Scale tiers

Tiers make P2 checkable. Every requirement in B5 is satisfiable at T0; a proposed requirement that fails that test stays a proposal.

<!-- diagram: tier-ladder -->

| Tier | Shape | Typical Organization | Networks | Data | Intelligence | Interfaces |
|---|---|---|---|---|---|---|
| **T0** | One device, one person or a handful | A sole practitioner, a small shop, one farmer | Internet primary; the device itself is the fallback | A local plain-text store on the device, synced to one chosen cloud location when online | One cloud model via a subscription the Organization already pays for; fallback to rules and the person | The messaging app and email the person already uses |
| **T1** | A small office, a shared store | A twelve-person law firm, a school office, a cooperative | Internet primary; office LAN or a single mesh node as fallback for local functions | A shared store on one office machine or chosen cloud, with device-local copies | Cloud model primary; a small local model on one office machine for extraction and search when offline | Existing messaging and email, plus one generated dashboard |
| **T2** | A multi-site organization | A tea estate with three gardens, a company with branches, a district office | Internet plus an organizational network joining the sites (wired, point-to-point wireless, long-range radio for low-rate traffic) | A store of record at the main site with replicas at each site | Cloud and on-premises inference with a declared task split | All of the above plus offline mesh clients and the Organization's systems of record as surfaces |
| **T3** | Federated across organizations or a territory | A cluster of panchayats, a university campus, a group of firms sharing infrastructure | Multiple organizational networks interconnected, with the internet as one uplink among several | Federated stores with declared custody per member; cross-member sharing by recorded decision | Shared on-premises inference where members agree; per-member cloud where they prefer | Per-member interfaces, plus shared surfaces where agreed |

Movement between Tiers is a roadmap item. A Deployment designed at T0 under this protocol grows to T1 by adding, never by rebuilding.
