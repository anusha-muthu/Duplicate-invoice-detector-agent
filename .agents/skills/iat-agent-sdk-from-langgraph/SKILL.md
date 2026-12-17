---
name: iat-agent-sdk-from-langgraph
description: Transform native Python LangGraph implementations into IAT pipeline configuration and supporting Python wiring. Use when the source contains StateGraph, CompiledStateGraph, START or END edges, conditional edges, Command, Send, ToolNode, prebuilt agents, subgraphs, checkpointers, stores, interrupts, or other LangGraph runtime behavior and the output must be an IAT-ready YAML config (`chain_type`, `llms`, `prompts`, `lambdas`, `agents`, `memory`, `checkpointers`, `stores`, `graphs`, `graph_states`) plus any required LambdaFunction/tool classes.
---

# LangGraph to IAT

Convert LangGraph implementations into reviewable IAT artifacts without silently losing runtime behavior.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive IAT schemas or runtime behavior, use `iat-toolkitdocs-setup` and fetch current IAT documentation through `toolkitdocs` before generating YAML. Prefer the target project's installed IAT SDK models and source when they differ from historical examples.

Read [references/langgraph_to_iat_mapping.md](references/langgraph_to_iat_mapping.md) before translating a graph. Use its internal compatibility guidance to account for every source construct.

## Migration workflow

1. Discover the source LangGraph and LangChain versions from dependency manifests, lockfiles, installed metadata, and imports. Check the official documentation for the detected source version. Ask for the version only if it cannot be established from the project.
2. Locate graph builders, state schemas, node callables, tools, model and prompt construction, compile calls, invocation entrypoints, and behavioral tests.
3. Build an internal neutral source inventory before generating IAT. Record:
   - graph names, entrypoints, nodes, static and conditional edges, loops, joins, and subgraphs
   - state fields, input/output schemas, reducers, defaults, and validation
   - sync/async callables, tools, agents, prompts, models, and side effects
   - `Command`, `Send`, interrupts, runtime context, streaming, retry, cache, and deferred behavior
   - checkpointers, stores, thread identifiers, compile options, and invocation options
4. Assign every construct an internal disposition of `direct`, `built-in-extension`, `custom-lambda`, `escape-hatch`, or `unresolved`. Do not emit these values as IAT YAML fields or omit unsupported behavior.
5. Generate the IAT YAML and supporting Python using the mapping reference. Prefer `chain_type: LANG_GRAPH`; preserve `LANG_GRAPH_V2` only when an existing target constraint requires it.
6. Use the focused IAT skills for implementation details:
   - `$iat-agent-sdk-config-authoring` for `ConfigCrate` YAML
   - `$iat-agent-sdk-graph-topology-design` for adjacency, loops, joins, and subgraphs
   - `$iat-agent-sdk-graph-state-modeling` for state and reducers
   - `$iat-agent-sdk-conditional-routing` for branch routers
   - `$iat-agent-sdk-checkpoints-and-context` for persistence and runtime continuity
   - `$iat-agent-sdk-config-debug-and-review` for final validation and minimal repair
7. Validate behavior against source tests or captured source scenarios. Do not claim parity from successful YAML parsing alone.

## Generate the standard migration outputs

Produce the same default artifacts as the AgentSpec and Wayflow converters:

1. IAT YAML containing only supported `ConfigCrate` sections.
2. Python `LambdaFunction` implementations and a thin `IATAgentPipeline` runner where required.

Keep the source inventory and disposition decisions internal unless the user asks for them. Add concise compatibility notes only when the migration includes custom mappings, escape hatches, unresolved behavior, normalized labels, or assumptions.

## Translation rules

- Preserve behavior rather than source syntax.
- Prefer stable source names that already satisfy `^[A-Za-z_][A-Za-z0-9_]*$`; record every normalization in compatibility notes.
- Keep topology, state, persistence, and reusable labels in YAML. Keep deterministic business logic in `LambdaFunction` classes.
- Always emit explicit `graph_states` for graph execution, including fields consumed or produced across nodes.
- Preserve sync/async behavior, exception behavior, external side effects, and thread continuity unless compatibility notes explicitly document a change.
- Convert standard ReAct or supervisor patterns to IAT agents only when the source semantics match. Do not flatten a custom agent loop into `REACT` merely because it contains a model and tools.
- Use IAT's `FanOutLambda`, graph-as-tool, memory/checkpointer/store, runtime-context, and HITL patterns when they preserve the source contract.
- For behavior without a direct mapping, first materialize it as a custom `LambdaFunction`, wire it explicitly in `graphs`, and add a short `# TODO:` comment at the affected YAML boundary. Use an IAT escape hatch only when a custom lambda cannot preserve the production behavior.
- Keep unresolved items that have no YAML location in compatibility notes. Never hide them behind a successful schema validation.
- Keep credentials and environment-specific endpoints as environment or vault references; never copy resolved secrets into generated artifacts.

## Validation gates

Before reporting completion:

1. Construct `ConfigCrate` from the generated YAML.
2. Instantiate or compile graphs without production credentials where feasible.
3. Compare source and target topology, state fields and reducers, routing destinations, persistence policy, and invocation inputs.
4. Exercise linear flow, every conditional branch, loops, joins, fan-out, subgraphs, resume paths, and failure paths that exist in the source.
5. Verify `input_mapping`, `output_mapping`, lambda signatures, import paths, and graph labels.
6. Record anything that could not be executed as unresolved in compatibility notes.

Successful validation means behavioral evidence supports the migration. It does not mean unsupported source features were silently accepted.
