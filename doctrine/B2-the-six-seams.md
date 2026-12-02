# B2 · The six seams

Four Domains meet along six Seams. A silo is what remains when a Seam is left unaddressed: the data the model cannot see, the alert the network carries but no interface shows, the dashboard that works only while the cloud is up. The work of an Engagement is mostly work on Seams, and each one can be named and checked. For each, this section says what crosses it and what stays on its own side.

## Networks ↔ Data

**Crosses.** Replication between copies of the same data, with enough metadata to merge. Awareness of which copies are reachable right now.
**Stays.** Unencrypted data, on any Path the Organization does not physically control.

## Networks ↔ Intelligence

**Crosses.** Requests to and answers from models, with the identity and location of the model recorded. Status, so that Intelligence knows which models are reachable and degrades accordingly.
**Stays.** Any of the Organization's data beyond what the task needs. Any data whose Custody declaration keeps it off that model.

## Networks ↔ Interfaces

**Crosses.** Whatever the person needs, by the richest Path available and the humblest Path necessary. An honest indication to the person of which Path they are on.
**Stays.** A dependency on any one channel for a function the Organization has classed as essential.

## Data ↔ Intelligence

**Crosses.** A current, plain, model-readable view of what the Organization knows, maintained as a first-class artefact rather than rebuilt from raw sources on every question. The Organization's own instructions and context for the model. The model's outputs, back into the store, labelled as such.
**Stays.** Writes by a model that the Organization cannot see, review, or undo. A private cache that diverges from the store of record.

## Data ↔ Interfaces

**Crosses.** Reads and writes through one route, wherever the data physically rests. Enough of the Custody declaration that an Interface can decline to display or export what it should not.
**Stays.** Data held in an Interface (a chat history, an email thread, a spreadsheet on one laptop) that the Data Domain cannot reach.

## Intelligence ↔ Interfaces

**Crosses.** Questions and answers, in the person's own channel and language. Enough provenance that the person can tell what was generated, by what, from which sources.
**Stays.** Actions on a person's behalf that the Organization's instructions did not permit. Output presented as fact without a route back to its source.

A Deployment's Conformance Statement names, for each Seam, how it is addressed, or records that it is deliberately left open and why.
