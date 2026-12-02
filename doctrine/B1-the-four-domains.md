# B1 · The four domains

Every Deployment is an integration of four Domains. They are layers of a stack, and nothing reaches a person's screen without passing through the three beneath it. We name them from the bottom up: Networks, Data, Intelligence, Interfaces. Three concerns cut across all four and are treated in B3. What each Domain owes the others is stated once, at the Seams, in B2.

<!-- diagram: stack -->

For each Domain this section states its responsibility and how it fails gracefully. Technologies are named in B6, and B6 changes.

## Networks

**Responsibility.** Moving information between the places it is held, the places it is reasoned over, and the places people touch it. Two broad kinds exist, and most Deployments above T1 have both: the public internet, and an organizational network that keeps working when the internet stops, whether a wired office LAN, a campus wireless mesh, long-range low-bandwidth radio across an estate, or all three joined under one address space.

**Graceful failure.** Loss of the internet reduces bandwidth and reach and leaves the Deployment working. Loss of the organizational network falls back to the internet where it exists. Loss of both leaves each device working on its own local copy until a Path returns.

## Data

**Responsibility.** Holding the Organization's information in a form that is findable, durable, and usable by both people and models. Three questions are answered separately for every body of data: **custody** (who holds it, where, under what law), **structure** (records, documents, conversations, streams, or knowledge that so far lives only in people's heads), and **consistency** (what happens when two copies disagree).

**Graceful failure.** A Deployment keeps working when cut off from its shared store. The stance is therefore local-first: each device keeps a working copy, writes locally, and merges when a Path returns, and the Deployment accepts that copies will briefly disagree. A short, named list of records (payments, legal sign-offs, stock reservations) is instead pinned to a single authority and queued while that authority is unreachable.

## Intelligence

**Responsibility.** Reasoning over the Organization's data and acting on its behalf within the limits the Organization has set: answering, classifying, extracting, drafting, summarising, planning, triggering. Intelligence may be a frontier model in a provider's data centre, a smaller model on a machine in the Organization's office, or a set of plain rules. Usually it is all three, with a declared split of which tasks go where.

**Graceful failure.** Loss of the cloud model degrades to the local model for the tasks it can carry; loss of the local model degrades to the cloud; loss of both degrades to rules and to the people. At T0 and T1 the honest fallback is often the last of these, and the Conformance Statement says so.

## Interfaces

**Responsibility.** The surfaces where a person meets the Deployment. We recognise seven kinds: conversational messaging; email; web and application screens, including screens generated on demand; voice and telephony; the Organization's existing systems of record (an ERP, an accounting package, a case-management tool) treated as a surface in their own right; offline and mesh clients that work when everything else is down; and the physical layer of sensors, printers, kiosks, and plain SMS.

**Graceful failure.** Each Interface has a fallback that reaches the same functions by a humbler route: a messaging app falls back to a mesh client or SMS, a web dashboard to a generated plain-text digest, a voice line to a person.
