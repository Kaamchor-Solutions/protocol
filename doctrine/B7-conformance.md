# B7 · Conformance

A Deployment conforms to this protocol when it has a current Conformance Statement, written against a named version, in which no bright line is crossed, every MUST in B5 is met, and every departure from a SHOULD carries its reason. Conformance is a property of a Deployment.

## The Conformance Statement

A short document, kept with the Deployment and readable by the Organization. It contains, in this order:

1. **Identity.** Organization, Deployment name, protocol version, date, Forward Deployed Engineer, Domain Lead.
2. **Tier**, with one sentence on why.
3. **Paths.** For each of the four Domains: primary Path, fallback Path, degradation order, and why that Path is primary.
4. **Custody declarations.** For every body of data: holder, jurisdiction, structure, how it leaves, and where inference over it runs.
5. **Seams.** For each of the six: how it is addressed, or that it is deliberately left open and why.
6. **Scorecard.** For each principle P1 to P8: met, partly met, or unmet, with the litmus-test result and date.
7. **Bright lines.** A statement that none is crossed, signed by the FDE and the Domain Lead.
8. **Departures.** Every SHOULD departed from, with the reason.
9. **Drills.** Date and result of the last unplug drill and continuity drill.
10. **Open items.** What is on the roadmap to improve conformance.

The template is playbook KP-C-002.

## Review

Conformance is self-declared by the Engagement and reviewed by one Steward who is off that Engagement, at handover and at each yearly drill. The reviewing Steward may require changes to the Statement. A MUST or a bright line is beyond any reviewer's power to waive.
