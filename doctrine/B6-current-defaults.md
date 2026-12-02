# B6 · Current reference defaults

What we reach for first, as of the date below. Any default may be replaced in an Engagement when the Conformance Statement records what replaced it and why.

| Concern | Current default | Why, in one line |
|---|---|---|
| Offline and organizational transport | Reticulum: a cryptographic mesh stack that runs over LAN, point-to-point wireless, long-range radio, and the internet alike, under one encrypted address space | It joins radio and IP into one network. A LoRa-only mesh project with a larger community is the right choice for simple off-grid group text |
| Long-range low-rate radio | LoRa nodes attached to Reticulum, carrying text, alerts, and telemetry | Bandwidth runs from hundreds of bits to tens of kilobits per second: enough for messages and sensor readings, never for web pages or model sessions |
| Consistency | Local-first; eventual consistency; conflict-free merge where the data allows; a short pinned list of single-authority records | Partitions are the normal case for the Organizations we serve, so availability wins by default |
| Knowledge store | A folder of interlinked Markdown files, compiled and kept current by a model, with the raw sources kept immutable beside it and a schema file describing its conventions | Both people and models read it; it compounds instead of being re-derived; it survives any vendor |
| Model-to-tool glue | The Model Context Protocol (MCP) | It has become the common way to connect models to tools and data across vendors. A channel adapter is still written per messaging surface |
| Intelligence split | A frontier cloud model for reasoning, drafting, and planning; a small local model on an office machine for classification, extraction, summarisation, and search over local files; rules for the rest | A machine with 24 GB of unified memory runs models in the 14 to 30 billion parameter class usefully; frontier reasoning stays in the cloud below T3 |
| Cloud model provider | Whichever the Organization already pays for | Residency and retention terms differ sharply by provider and plan and are checked per Engagement; playbook KP-C-003 keeps the current position |
| Messaging channel | The channel the Organization already uses, through its official business API; where there is a choice, the platform with the most open bot interface first | Terms differ by platform and change; KP-C-003 keeps the current position |
| Generated screens | Plain HTML with a utility stylesheet, generated on demand, served locally or from the organizational network | Works offline, needs no build pipeline, is legible to the next engineer |
| Canonical text of this protocol | Markdown in a git repository, with the web page, PDF, and poster generated from it | Amendments become diffs; versions become tags; opening it later is a visibility change |

Last reviewed: 20 October 2026.
