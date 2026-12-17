# Requirement Coverage

Live LLM proof: required

| Source and scope | Tasks and checks |
| --- | --- |
| Requirements file, proposal goals and inputs, Local Invoice Review spec, Design Data And State | task_001 covers versioned fixture, full scan, lookups by record, invoice or supplier identifiers, normalization and raw fields, repeated IDs including cross-supplier conflict, possible matches, recurring charges, missing evidence, confidence, exact tolerance, linked records, decimal exposures by currency, eligibility, legitimate baseline and overlap. |
| Proposal management impact and acceptance, Evidence, exposure, and disposition spec, Design Data And State | task_002 covers stable case keys, snapshot, Finance Management, pending state, all reviewer dispositions, notes, UTC audit history, stale writes, atomic persistence and repeat scans. task_005 checks browser and queue integration. |
| Proposal scope and constraints, Local Qwen and Live Proof spec, Design graph/architecture/tooling | task_003 verifies the existing locked SDK and client dependency set. task_004 covers reviewed graph and configuration, graph state, single typed read-only tool, local model binding and result events. task_005 connects the real surface and rejects missing tool evidence and ungrounded results. |
| Requirements file frontend, proposal acceptance criteria, Design Architecture, Clarification and Error Handling | task_005 covers loopback UI and API, request-local clarification, explicit comparison, loading/empty/not-found/error states and accessible labels, evidence and case details, queue reads during model outage, review writes and escaped text. task_006 covers the browser path including review and repeat scans. |
| Proposal success metrics and acceptance, Local Qwen and Live Proof spec, Design Validation Strategy | task_006 documents local-only startup, inactive fallback and WSL probe; requires actual browser scan, invoice lookup, supplier lookup, clarification, grounded results and trace evidence. Failure diagnostics preserve pending status. The evaluation plan maps representative golden cases to required review and artifact checks. |

## Planning constraints and pending checks

- No unassigned approved requirements. Build tasks do not run during planning.
- The approved compatibility endpoint uses the existing locked client. The historical Artifactory DNS failure affected the superseded native provider installation.
- WSL loopback reachability and the installed model's advertised tool support are confirmed. Live browser proof stays pending until all four required cases pass through the approved local compatibility endpoint. Cloud and deterministic query modes remain inactive.
- IAT skills are available. Fresh toolkitdocs BYO LLM retrieval failed with DNS error, `[Errno -2] Name or service not known`. Planning relies on the prior versioned Ollama configuration guide, installed Agent SDK 3.1.0 checks from Design, and local skills. Build must validate configuration and consult current toolkitdocs Known Issues before choosing SDK repairs.
