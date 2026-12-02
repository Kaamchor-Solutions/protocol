# KP-C-003 · Technology notes

Serves B6. Facts checked 20 October 2026. Re-check before quoting to an Organization; this page goes stale fastest of anything we write.

## Offline and organizational transport
- **Reticulum** is our default mesh stack: cryptographic identities as addresses, transport-agnostic, works at very low bandwidth and high latency. Interfaces in the current manual: AutoInterface (zero-config LAN), TCP, UDP, I2P, RNode (LoRa), Serial, KISS/AX.25. Several open clients exist. LXMF is the messaging protocol that runs beneath them.
- **LoRa vs LoRaWAN.** Reticulum uses raw LoRa through RNode hardware. LoRaWAN is a different thing: a star-of-stars with gateways and a network server, no device-to-device traffic. It is right for battery sensors reporting to a gateway and wrong as a mesh component. Keep the two in separate sentences.
- **Bluetooth.** Today: a BLE link from a phone to an RNode. A native BLE mesh interface was announced in December 2025 and is not yet in the stable manual. Call it emerging.
- **NFC** is a 4 to 10 cm tap. Use it for pairing and identity exchange, never describe it as a network.
- **Realistic T2 campus or estate network:** Ethernet or fibre where it can be laid; 5 GHz point-to-point Wi-Fi for bandwidth between buildings or gardens; LoRa RNodes for long-range text, alerts, and telemetry at hundreds of bps to tens of kbps; Reticulum to join them; cellular or satellite as uplink.
- **The main alternative** is a LoRa-only mesh project with flood routing, a bigger community, and simpler deployment. It is right for quick off-grid group text. It is a single-transport stack.

## Data consistency
- During a network partition a distributed system keeps either consistency or availability, never both. For us partitions are normal, so we keep availability: local-first, eventual consistency, conflict-free data types or operation logs, merge on reconnect, with payments and sign-offs pinned to one authority and queued.

## Knowledge store
- The pattern: a model compiles raw sources into a persistent, interlinked Markdown wiki and keeps it current, instead of re-deriving answers from raw documents on each question. Three parts: immutable raw sources, the model-maintained wiki, and a schema file that states the wiki's conventions. Any Markdown editor serves as the viewer.

## Local inference
- Rule of thumb: about 0.5 to 0.6 GB of memory per billion parameters at 4-bit, plus context. 24 GB: roughly 14B dense or 20 to 30B mixture-of-experts. 48 to 64 GB: 30 to 35B MoE at good speed, 70B dense slowly.
- Tools: open local model runtimes, either a desktop app or a command-line runner, using the machine's own acceleration where it has it.
- Good locally: classification, extraction, summarisation, drafting, search over local files. Not locally: frontier-level reasoning. Say which tasks go where in the Conformance Statement.
- Check the current hardware lineup and current open-weight model names before quoting either.

## Cloud model residency and retention (check per Engagement)
- Providers differ sharply. As of this date, at least one leading provider's own API runs inference globally or in the US, stores data in the US only, and offers no India residency. Its models can be reached in other regions through the large cloud platforms. That provider offers zero data retention for its API by agreement, and its team and enterprise chat interfaces are excluded.
- Another leading provider offers India data-at-rest residency for its enterprise and education plans and its API. Inference residency is a separate setting.
- Record the provider, plan, inference region, storage region and retention terms in the Conformance Statement.
- "Intelligence localization" is our phrase. The nearest industry term is **inference residency**. Define ours once and map it to that.

## Messaging channels
- **The dominant consumer messaging app in India:** use its official business platform only. Since 15 January 2026 the platform prohibits general-purpose AI assistants. Business-specific assistants (support, bookings, FAQs) remain allowed, at the platform's discretion. Unofficial automation of the consumer app violates the terms and gets numbers banned. Bright line 4 applies.
- **Messaging apps with an open bot platform:** at least one major app offers a free, open bot interface. Bots cannot start conversations, and a business mode lets a bot answer for a business account. This is the easiest kind of channel to build on.
- **Workplace chat platforms:** use their official APIs.
- **MCP** (Model Context Protocol): placed under an open foundation's governance in December 2025, and adopted across the major model providers and editors. It connects models to tools and data. A channel adapter per messaging surface is still needed.

## Indian data protection, status as of this date
- The Digital Personal Data Protection Act 2023 is in force through the DPDP Rules notified in November 2025, phased: Board rules immediately; consent managers about November 2026; most substantive obligations, including cross-border transfer rules, about May 2027.
- DPDP imposes **no general data-localization requirement**. The only hook is Rule 13(4), which lets the government require notified Significant Data Fiduciaries to keep specified data in India. Sectoral rules (for example RBI payment data) apply separately.
- Localization is our design default under P4. The Act currently imposes none in general, so we present it to an Organization as our choice.

## Taxonomies we use
- **Interfaces (seven):** conversational messaging; email; web and app screens; voice and telephony; systems of record; offline and mesh clients; physical and IoT.
- **Where data lives, two axes:** Custody (user devices / Organization-controlled servers / third-party SaaS / AI-provider clouds) and Structure (records / documents / conversations / streams / tacit knowledge in people). Custody drives the legal questions; Structure drives the engineering.
