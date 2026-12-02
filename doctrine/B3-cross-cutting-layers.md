# B3 · Cross-cutting layers

Three concerns touch every Domain and every Seam. They are properties the whole Deployment either has or lacks.

<!-- diagram: two-paths -->

## Security and privacy

Identity: who a person or device is, and how the Deployment knows. Residency: where data rests and where inference over it runs, decided and recorded as two separate questions, because a provider may offer one without the other. Encryption on every Path the Organization does not physically control. Least data: each Seam carries what the task needs and no more. Regulatory posture: where the Organization is subject to a data-protection regime, the Engagement records which one, what it requires today, and when that changes.

## Resilience and degradation

"Degrade" is specific. For each essential function, the Conformance Statement names what a person can still do with the internet gone, with the cloud model gone, with the shared store unreachable, and with all three gone.

## Governance and operations

Who, at the Organization, operates the Deployment day to day. Who holds the credentials, where the runbooks are, how a fault is reported and to whom. How the Organization sets and changes its own instructions, context, and permitted actions for the Intelligence. How the sustaining phase is scheduled: when the Forward Deployed Engineer returns, what is reviewed on each return, and how new objectives enter the roadmap. The decision record: every material design choice, with its reason, in one place the Organization can read.
