# LangGraph to IAT Mapping

Use this reference after inventorying the source implementation. It maps native Python LangGraph concepts to the current IAT Agent SDK `ConfigCrate` model and identifies cases that require retained Python or an escape hatch.

## Contents

- [Target contract and version handling](#target-contract-and-version-handling)
- [Internal source inventory](#internal-source-inventory)
- [Target-shaped manifest](#target-shaped-manifest)
- [Internal mapping disposition](#internal-mapping-disposition)
- [Graph topology](#graph-topology)
- [State and reducers](#state-and-reducers)
- [Nodes, tools, and agents](#nodes-tools-and-agents)
- [Conditional and dynamic control flow](#conditional-and-dynamic-control-flow)
- [Subgraphs and reusable graphs](#subgraphs-and-reusable-graphs)
- [Persistence, stores, and runtime context](#persistence-stores-and-runtime-context)
- [Interrupts and human-in-the-loop](#interrupts-and-human-in-the-loop)
- [Invocation, streaming, and observability](#invocation-streaming-and-observability)
- [Unsupported and escape-hatch cases](#unsupported-and-escape-hatch-cases)
- [End-to-end examples](#end-to-end-examples)
- [Validation and compatibility notes](#validation-and-compatibility-notes)
- [Authoritative sources](#authoritative-sources)

## Target contract and version handling

Determine both sides of the migration before mapping code:

1. Read source `pyproject.toml`, requirements files, lockfiles, environment metadata, and imports for `langgraph`, `langgraph-prebuilt`, `langchain`, checkpoint packages, and supervisor packages.
2. Read the target project's IAT dependency and current `toolkitdocs` Agent SDK pages.
3. Prefer the installed IAT `ConfigCrate`, interface models, compiler, and tests when examples conflict with code.
4. Record exact resolved versions in the internal source inventory. Do not infer a source version only from syntax when project metadata is available.

For new IAT output, use:

```yaml
chain_type: LANG_GRAPH
```

`LANG_GRAPH_V2` currently follows the same graph runtime, but new guidance prefers `LANG_GRAPH`. Preserve `LANG_GRAPH_V2` only for a target compatibility requirement and document why.

Common source-version differences:

| Source form | Migration treatment |
| --- | --- |
| LangGraph graph API before 1.0 | Inventory normally; core `StateGraph`, nodes, edges, reducers, persistence, and interrupts remain recognizable. |
| `langgraph.prebuilt.create_react_agent` | Treat as the older prebuilt ReAct form. Map only compatible behavior to an IAT `REACT` agent. |
| LangChain 1.x `langchain.agents.create_agent` | Inspect model, prompt, tools, middleware, context, and response format; do not assume it is equivalent to an older prebuilt agent. |
| LangGraph 1.x graph API | Map stable graph primitives normally and inspect newer node/compile policies separately. |

Do not impose a hard source-version range. Inspect the actual APIs used and treat unknown third-party extensions as unresolved until their contracts are available.

## Internal source inventory

Build this internal inventory before writing target files. Keep source names and locations so each mapping decision remains traceable, but do not emit this schema as IAT YAML or as a separate user artifact unless requested.

```yaml
source:
  langgraph_version: "1.x"
  langchain_version: "1.x"
  entrypoint: "app.graph:graph"

graphs:
  support_graph:
    state_schema: "app.state:SupportState"
    input_schema: null
    output_schema: null
    nodes:
      classify:
        callable: "app.nodes:classify"
        execution: sync
      answer:
        callable: "app.nodes:answer"
        execution: async
    edges:
      - {from: START, to: classify, kind: static}
      - {from: classify, to: route, kind: conditional}
      - {from: answer, to: END, kind: static}
    compile:
      checkpointer: "app.persistence:checkpointer"
      store: null
      interrupt_before: []
      interrupt_after: []

state:
  fields:
    messages:
      annotation: "list[AnyMessage]"
      reducer: "langgraph.graph.message.add_messages"
    category:
      annotation: str
      reducer: null

constructs:
  - source: "app.nodes:classify"
    target: "lambdas.classify"
    disposition: custom-lambda
    notes: "Preserve exception behavior"
```

Include compiled graph exports, graph factories, dynamically registered nodes, configuration-dependent edges, and test-only graph variants when they are production-relevant.

## Target-shaped manifest

Translate the internal inventory into the same target-oriented shape used by the AgentSpec and Wayflow converters. Keep sections in this order and omit empty optional sections from the final YAML:

```yaml
chain_type: LANG_GRAPH

llms:
  agent_llm:
    model_id: "$MODEL_ID"
    service_endpoint: "$SERVICE_ENDPOINT"
    compartment_id: "$COMPARTMENT_ID"
    auth_type: SECURITY_TOKEN
    auth_profile: DEFAULT

prompts:
  main_prompt:
    prompt_type: ROLE_PROMPT
    prompt_order: [SYSTEM, PLACEHOLDER]
    prompt_snippets:
      SYSTEM: "You are a helpful assistant."
      PLACEHOLDER: "{messages}"

lambdas:
  normalize_request:
    name: NormalizeRequest
    description: "Normalize the incoming request."
    lambda_schema:
      members_annotations:
        request: str
    lambda_class: app.nodes.NormalizeRequest

agents:
  support_agent:
    agent_type: REACT
    llm: agent_llm
    prompt: main_prompt
    tools: [normalize_request]

memory: {}
checkpointers: {}
stores: {}

graphs:
  support_graph:
    primary:
      start: [support_agent]
      support_agent: [end]

graph_states:
  support_graph:
    primary:
      name: SupportState
      members_annotations:
        messages: "typing.Annotated[list[langchain_core.messages.AnyMessage], langgraph.graph.message.add_messages]"
        request: str
```

Only supported `ConfigCrate` fields belong in emitted YAML. Keep source paths, dispositions, validation evidence, and assumptions out of the config.

## Internal mapping disposition

Assign exactly one primary internal disposition to every source construct while planning the conversion:

| Disposition | Meaning |
| --- | --- |
| `direct` | IAT YAML expresses the behavior without retained framework-specific code. |
| `built-in-extension` | A documented IAT extension such as `FanOutLambda` or graph-as-tool preserves it. |
| `custom-lambda` | IAT owns topology and state while a `LambdaFunction` preserves source business logic. |
| `escape-hatch` | Standard IAT configuration cannot preserve the behavior; retain a bounded native/adaptor path. |
| `unresolved` | Required behavior or dependency is missing, ambiguous, or unverified. |

Use the least powerful disposition that preserves behavior. Do not serialize these values into target YAML or present the complete inventory unless the user asks for it. A successful YAML parse must not downgrade an escape-hatch or unresolved feature to direct.

## Graph topology

Map a native `StateGraph` to one top-level IAT graph label with a `primary` adjacency list.

| LangGraph source | IAT target | Notes |
| --- | --- | --- |
| `StateGraph(State)` | `graphs.<graph>.primary` plus `graph_states.<graph>.primary` | Always define explicit state for graph execution. |
| `add_node("name", callable)` | A component label used as a graph node | Usually a lambda or agent; prompts and LLMs can also be nodes when their standalone semantics match. |
| `add_edge(START, "a")` | `primary.start: [a]` | Use lowercase reserved label `start`. |
| `add_edge("a", END)` | `primary.a: [end]` | Use lowercase reserved label `end`. |
| `add_edge("a", "b")` | `primary.a: [b]` | Aggregate all outgoing static destinations under the same parent. |
| `add_edge(["a", "b"], "join")` | `a: [join]` and `b: [join]` | Preserve reducers needed for concurrent updates. |
| multiple edges from one node | one destination list | Verify whether the source intends parallel superstep execution. |
| `add_sequence([a, b, c])` | explicit `start`, `a`, and `b` adjacency | Preserve explicit source node names. |
| `set_entry_point("a")` | `start: [a]` | Treat as a START edge. |
| `set_finish_point("a")` | `a: [end]` | Treat as an END edge. |
| cycle such as `a -> b -> a` | the same adjacency cycle | Preserve the source termination condition and recursion-limit expectations. |
| conditional START edge | `start: [router_lambda]` where the lambda is conditional | The IAT compiler attaches conditional edges from START. |

IAT node and subgraph labels must match `^[A-Za-z_][A-Za-z0-9_]*$`; `start` and `end` are reserved. Top-level graph IDs may use other valid configuration keys. Normalize labels deterministically, for example `retrieve-docs` to `retrieve_docs`, and list changed labels in compatibility notes. Fail on normalization collisions instead of suffixing silently.

Do not add implicit terminal edges. Reproduce explicit END edges where they affect visualization, interrupts, or tests; otherwise verify the no-outgoing-edge behavior against the source.

## State and reducers

Represent graph state with `StateSpec.members_annotations` strings that the target environment can import.

```yaml
graph_states:
  support_graph:
    primary:
      name: SupportState
      members_annotations:
        messages: "typing.Annotated[list[langchain_core.messages.AnyMessage], langgraph.graph.message.add_messages]"
        category: str
        answer: str
```

| LangGraph state feature | IAT treatment |
| --- | --- |
| `TypedDict` fields | Copy each required field and a resolvable annotation into `members_annotations`. |
| `MessagesState` | Declare `messages` with `add_messages`; do not copy framework-internal fields that current agents no longer require. |
| `Annotated[T, reducer]` | Use a fully qualified importable reducer string. Test parallel updates and empty initial values. |
| custom reducer | Retain the reducer in target Python and reference its fully qualified path. Preserve associativity/order assumptions. |
| dataclass defaults/default factories | Add an explicit initializer lambda unless callers always provide the field. `StateSpec` does not preserve default factories. |
| Pydantic state validators/computed fields | Move required validation or derivation to explicit lambdas, or use an escape hatch if validation timing is contractual. |
| separate `input_schema` and `output_schema` | Use entry and exit adapter lambdas around one explicit graph state. Use an escape hatch if schema isolation itself is required. |
| private/internal state channels | Keep them in the relevant subgraph state; do not expose them in public input/output adapters. |
| managed values or framework-only channels | Verify a current IAT equivalent; otherwise treat as escape-hatch or unresolved. |

Trace state use, not just declarations. Every value read after another node writes it must appear in graph state, and agent state must remain compatible with its containing graph.

For fan-out/fan-in, reducers are part of topology correctness. A list written by concurrent branches normally needs a list reducer rather than last-value semantics.

Treat reducers at subgraph boundaries as a separate compatibility check. An embedded subgraph can return its fully accumulated value to the parent; if the parent applies the same append-style reducer again, existing entries can be duplicated. Use private child fields plus an explicit exit adapter, return only a delta where the runtime contract permits it, or retain an escape hatch. Always test the exact parent/subgraph state transition with non-empty initial state.

## Nodes, tools, and agents

### Plain nodes

Wrap deterministic source node logic in `LambdaFunction` and keep import paths concrete.

```python
from iat_agent.lambdas.lambda_type import LambdaFunction


class NormalizeRequest(LambdaFunction):
    def __call__(self, request: str) -> dict[str, str]:
        return {"normalized_request": request.strip()}
```

```yaml
lambdas:
  normalize_request:
    name: NormalizeRequest
    description: "Normalize the incoming request."
    lambda_schema:
      members_annotations:
        request: str
    lambda_class: app.nodes.NormalizeRequest
```

Preserve async nodes with `async def __call__`. Preserve raised exception types or intentionally translate them and document the change. Do not catch failures only to make validation pass.

Use `input_mapping` when state field names differ from callable parameters and `output_mapping` when returned dictionary keys differ from state fields:

```yaml
input_mapping:
  raw_request: request
output_mapping:
  normalized: normalized_request
```

The left side is the incoming/returned key; the right side is the lambda parameter/target state key. Validate mappings against the callable signature and a dict-compatible return annotation.

### Runnables, prompts, and models

| Source node | IAT treatment |
| --- | --- |
| `RunnableLambda` around local logic | `LambdaFunction` unless runnable configuration materially changes behavior. |
| prompt template node | `prompts.<label>` when IAT prompt ordering and snippets preserve rendering. |
| chat model node | `llms.<label>` with target auth, endpoint, provider, and generation settings. |
| LCEL composition inside one graph node | Split into IAT labels only if intermediate state/checkpoint semantics remain equivalent; otherwise retain a custom lambda or escape hatch. |
| structured output | Map supported LLM structured output/state specs and validate the same schema and failure behavior. |

Never copy resolved credentials. Use environment or vault references and list required variables in compatibility notes when they are not already documented by the generated project.

### Tools and `ToolNode`

- Convert a narrow local `@tool` or `StructuredTool` to a `LambdaFunction` and attach its label through `agents.<agent>.tools` when its schema and injected arguments are preserved.
- Configure remote shared tool surfaces as IAT `mcps` when they are MCP services; do not model an MCP server as a graph node.
- Map a standard `ToolNode` that belongs to a normal ReAct loop by attaching tools to an IAT `REACT` agent only after confirming message, error, interrupt, and tool-return semantics.
- Keep a custom `ToolNode` wrapper, fallback handler, dynamic tool set, or tool-driven `Command` as a custom/escape-hatch boundary when an IAT agent would change behavior.

### Prebuilt and multi-agent flows

| Source pattern | Candidate IAT target | Required checks |
| --- | --- | --- |
| `langgraph.prebuilt.create_react_agent` | `agents.<label>.agent_type: REACT` | Prompt, model, tools, state, middleware/hooks, response format, tool errors, and checkpointer behavior. |
| LangChain 1.x `create_agent` | `REACT` only if equivalent | Middleware, runtime context, structured output, dynamic model/tool selection, and node naming may differ. |
| `langgraph-supervisor` manager/worker | `SUPERVISOR` with child `agents` | Handoff tools, output mode, history, forwarding, and checkpoint behavior. |
| custom multi-agent graph | explicit IAT graph and agents | Preserve deterministic routing in graph lambdas instead of replacing it with supervisor reasoning. |

Do not treat an agent conversion as direct merely because both implementations call tools. Capture source behavioral tests for the full agent loop.

## Conditional and dynamic control flow

### Conditional edges

Convert a source routing function into a conditional lambda that returns a stable string key.

```yaml
lambdas:
  route_request:
    name: RouteRequest
    description: "Choose the support branch."
    lambda_schema:
      members_annotations:
        state: dict
    lambda_class: app.routing.RouteRequest
    is_conditional: true
    conditional_mapping:
      billing: billing_flow
      technical: technical_flow
      default: default_flow

graphs:
  support_graph:
    billing_flow:
      start: [handle_billing]
    technical_flow:
      start: [handle_technical]
    default_flow:
      start: [handle_default]
    primary:
      start: [route_request]
      billing_flow: [finalize]
      technical_flow: [finalize]
      default_flow: [finalize]
      finalize: [end]
```

Normalize non-string native path results such as booleans or enums to explicit string keys. Every possible key must exist in `conditional_mapping`, and every destination must resolve to a node, subgraph, or `end`.

### `Command`

| Source use | IAT treatment |
| --- | --- |
| `Command(update=...)` without routing | Return the equivalent state-update dictionary from a lambda when command identity is not observed. |
| `Command(goto=...)` without atomic update needs | Convert to a conditional router and explicit destinations. |
| combined `Command(update=..., goto=...)` | Split update and route only if the added superstep/checkpoint is acceptable; otherwise retain native `Command` behind a tested custom/escape hatch. |
| `Command(resume=...)` | Pass the command through `InputCrate.pipeline_placeholders` for an interrupt resume and preserve `thread_id`. |
| `Command.PARENT` | No general declarative equivalent; use a bounded escape hatch and test parent/subgraph state reducers. |
| tool-returned `Command` | Verify the IAT agent/tool runtime forwards state update and routing; otherwise retain the native tool loop. |

Native `Command` routing is additive to static edges. Do not leave a static IAT edge in place when the source relied exclusively on dynamic routing.

### `Send` and map/reduce

Use `iat_agent.extensions.langgraph.FanOutLambda` for the supported one-target map pattern:

```yaml
lambdas:
  fan_out_questions:
    name: FanOutQuestions
    description: "Send each question to question_flow."
    lambda_schema:
      members_annotations:
        state: dict
    lambda_class: iat_agent.extensions.langgraph.FanOutLambda
    config:
      to_node: question_flow
      fan_out_from_field: questions
      fan_out_to_field: question
      default_node: no_questions
    is_conditional: true
    conditional_mapping:
      question_flow: question_flow
      no_questions: no_questions
```

Add an importable reducer for results written by concurrent branches. If native `Send` selects multiple target node types, constructs different state shapes, or relies on dynamic parent navigation, implement a specialized lambda or escape hatch and test ordering and merge semantics.

## Subgraphs and reusable graphs

Map an inline native subgraph to a named IAT subgraph when it is part of one top-level workflow:

```yaml
graphs:
  order_graph:
    fraud_review:
      start: [score_fraud]
      score_fraud: [record_review]
    primary:
      start: [validate_order]
      validate_order: [fraud_review]
      fraud_review: [finalize_order]
      finalize_order: [end]

graph_states:
  order_graph:
    primary:
      name: OrderState
      members_annotations:
        order_id: str
        risk_score: float
        result: str
    fraud_review:
      name: FraudReviewState
      members_annotations:
        order_id: str
        risk_score: float
```

Use `iat_agent.extensions.generic.GraphAsToolLambda` when a separately configured graph is invoked as a reusable node or agent tool. Set the required `graph_label` and `config_path`. Add `input_mapping`, `output_field`, or `runtime_config` only when the source invocation contract requires them.

Use an entry/exit adapter or escape hatch when native parent and child schemas require transformation, a subgraph navigates to its parent via `Command.PARENT`, per-invocation subgraph construction is dynamic, or checkpoint inheritance cannot be represented safely.

Do not assume a shared reducer field is safe merely because parent and child annotations match. Verify that the child does not return a full accumulated list that the parent appends a second time.

## Persistence, stores, and runtime context

### Checkpointers

| LangGraph source | IAT target | Disposition |
| --- | --- | --- |
| `MemorySaver` / `InMemorySaver` | `memory.<label>.type: memory` plus `checkpointers` | direct |
| Redis checkpointer | `type: redis` or `oci_cache` with supported connection config | direct after compatibility testing |
| PostgreSQL checkpointer/saver | No current standard checkpointer mapping | escape-hatch; do not replace with a store |
| custom `BaseCheckpointSaver` | Custom adaptor/runtime boundary | escape-hatch |
| subgraph inheritance | `null`/omitted to inherit; `false` to disable | direct when source policy matches |

```yaml
memory:
  workflow_checkpoint:
    type: memory

checkpointers:
  support_graph:
    primary: workflow_checkpoint
```

IAT checkpointer references accept a memory label, `null`, or `false`; boolean `true` is invalid. Preserve a stable thread with:

```python
result = await pipeline.lowcode_pipeline_async(
    pipeline_input=input_crate,
    predefined_runtime_graph_label="support_graph",
    runtime_config={"thread_id": thread_id},
)
```

### Stores

Map a supported PostgreSQL LangGraph Store to a `memory` entry with `type: postgres`, then reference it from `stores.<graph>`. A store is long-term application memory, not a checkpointer. Preserve namespaces, keys, TTL, user isolation, and runtime context used to derive them.

### Runtime context and configurable values

- Pass request-scoped LangGraph context through `runtime_context`.
- Pass checkpointer and other configurable values through `runtime_config`; IAT nests them under LangGraph's `configurable` key.
- Pass framework configuration through `framework_config` only when the current IAT invocation contract supports the field.
- Use `execution_kwargs` for supported invocation keyword arguments and validate them against the target LangGraph version.
- Update node/tool code to read context through supported `Runtime`, `ToolRuntime`, or `get_runtime()` patterns. Do not move request-scoped values into globals or persistent graph state merely to simplify migration.

## Interrupts and human-in-the-loop

IAT can preserve node-level `interrupt()` by retaining it in a custom `LambdaFunction`, configuring a checkpointer, and resuming with the same thread.

```python
from langgraph.types import interrupt
from iat_agent.lambdas.lambda_type import LambdaFunction


class ApprovalGate(LambdaFunction):
    def __call__(self, state: dict) -> dict:
        decision = interrupt({"question": "Approve?", "request": state["request"]})
        return {"decision": decision}
```

Resume by passing `Command(resume=value)` as `pipeline_placeholders` and the original `runtime_config.thread_id`.

Verify:

- the interrupt payload and surfaced result
- checkpoint persistence and thread isolation
- code re-executed before `interrupt()` on resume
- side effects before and after the interrupt
- rejection, cancellation, timeout, and repeated-resume behavior

Compile-time `interrupt_before` or `interrupt_after` lists are not exposed by the standard IAT YAML compiler. Convert them to explicit interrupt nodes only when checkpoint timing remains equivalent; otherwise use an escape hatch.

## Invocation, streaming, and observability

Map native `invoke`/`ainvoke` calls to a thin IAT runner:

```python
from iat_agent.interfaces.interfaces import ConfigCrate, InputCrate
from iat_agent.pipelines.pipeline import IATAgentPipeline

config = ConfigCrate(**loaded_yaml)
pipeline = await IATAgentPipeline.instantiate(config)
result = await pipeline.lowcode_pipeline_async(
    pipeline_input=InputCrate(pipeline_placeholders=source_input),
    predefined_runtime_graph_label="support_graph",
    runtime_config={"thread_id": thread_id},
    runtime_context=request_context,
)
```

Use `lowcode_pipeline_async_stream` for streaming. Compare event shape, stream mode, node names, ordering, partial-state visibility, callback metadata, cancellation, and error propagation with the source. Output equivalence alone is insufficient when clients consume events.

Map supported tracing to `trace_config` and invocation metadata. Retain custom callbacks or lifecycle hooks behind an escape hatch when IAT tracing does not expose the same contract. Never drop audit or compliance logging as an incidental migration difference.

## Unsupported and escape-hatch cases

The following require explicit review rather than optimistic YAML translation:

| Native behavior | Default disposition |
| --- | --- |
| node `RetryPolicy`, `CachePolicy`, `defer`, or task-level policies | Escape hatch unless an equivalent current IAT component or middleware preserves node-level semantics. |
| compile-time cache, custom checkpointer, custom store, `interrupt_before`, or `interrupt_after` | Escape hatch or explicit replacement nodes with proven equivalence. |
| separate graph input/output schemas with validation boundaries | Adapter lambdas if sufficient; otherwise escape hatch. |
| `Command.PARENT` and cross-graph dynamic navigation | Escape hatch. |
| dynamically generated node names or edges | Materialize only if the production set is finite and stable; otherwise escape hatch. |
| functional API tasks/entrypoints | Reconstruct as a graph only with behavioral tests; otherwise retain behind an adaptor. |
| custom Pregel/channels/managed values | Escape hatch or unresolved. |
| graph transforms, remote graphs, or deployment-platform APIs | Treat as integration boundaries; do not claim an IAT runtime mapping without target support. |
| custom serialization or encrypted persistence | Preserve through a reviewed adaptor; never downgrade storage security. |

Use the documented IAT escape-hatch order:

1. standard config
2. custom `LambdaFunction`
3. a single custom component adaptor while retaining the IAT graph
4. a custom graph/runtime adaptor and invocation boundary

For behavior without a direct mapping, first implement a custom `LambdaFunction`, wire it explicitly in `graphs`, and place a short `# TODO:` comment at the affected YAML boundary. Escalate to an adaptor only when a lambda cannot preserve behavior. Put unresolved items without a YAML boundary in concise compatibility notes.

Keep retained native code narrow. Document ownership, test coverage, dependency constraints, and why a simpler disposition was unsafe.

## End-to-end examples

### Linear graph

Source:

```python
builder = StateGraph(RequestState)
builder.add_node("normalize", normalize)
builder.add_node("respond", respond)
builder.add_edge(START, "normalize")
builder.add_edge("normalize", "respond")
builder.add_edge("respond", END)
graph = builder.compile()
```

Target:

```yaml
chain_type: LANG_GRAPH

lambdas:
  normalize:
    name: Normalize
    description: "Normalize the request."
    lambda_schema:
      members_annotations:
        state: dict
    lambda_class: app.nodes.Normalize
  respond:
    name: Respond
    description: "Build the response."
    lambda_schema:
      members_annotations:
        state: dict
    lambda_class: app.nodes.Respond

graphs:
  request_graph:
    primary:
      start: [normalize]
      normalize: [respond]
      respond: [end]

graph_states:
  request_graph:
    primary:
      name: RequestState
      members_annotations:
        request: str
        normalized_request: str
        response: str
```

### Conditional loop

Source behavior `work -> route -> work | END` becomes an IAT conditional child of `work`:

```yaml
lambdas:
  route_after_work:
    name: RouteAfterWork
    description: "Continue or finish."
    lambda_schema:
      members_annotations:
        state: dict
    lambda_class: app.routing.RouteAfterWork
    is_conditional: true
    conditional_mapping:
      continue: work
      done: end

graphs:
  loop_graph:
    primary:
      start: [work]
      work: [route_after_work]
```

Validate the same termination counter, maximum recursion behavior, checkpoint sequence, and failure path.

### Unsupported compile policy

If the source registers `RetryPolicy` on one side-effecting node, mark the affected YAML boundary rather than omitting it:

```yaml
graphs:
  billing_graph:
    primary:
      start: [charge]
      # TODO: Retain the source RetryPolicy in a custom graph adaptor;
      # standard IAT YAML does not expose node-level retry policy.
      charge: [end]
```

Also note that the adaptor must preserve the source retry and idempotency tests.

## Validation and compatibility notes

Validate in layers:

1. **Static source inventory:** every production graph, node, edge, state field, compile option, and invocation option appears in the manifest.
2. **IAT schema:** YAML loads and constructs the current `ConfigCrate`; all imports and cross-references resolve.
3. **Compiled topology:** expected nodes, edges, conditional destinations, cycles, and subgraphs appear in the compiled graph.
4. **Component contracts:** lambda signatures and mappings, tool schemas, prompt rendering, model settings, reducers, and persistence configuration match their source contracts.
5. **Behavioral equivalence:** port source tests or create paired scenarios for outputs, state transitions, branches, concurrency, resume, streaming, exceptions, and side effects.
6. **Operational review:** secrets, logging, tracing, resource cleanup, timeouts, retries, security controls, and deployment dependencies are accounted for.

Do not produce a formal report by default. When the migration has custom mappings, escape hatches, unresolved behavior, normalized labels, or assumptions, append only the applicable entries from this compact structure:

```markdown
## Compatibility notes
- Custom mappings and YAML TODOs:
- Escape hatches and retained code:
- Unresolved behavior:
- Normalized labels:
- Assumptions or required environment:
```

Omit the section entirely when none of these conditions applies. Mark the migration complete only when no required item remains silently absent. An unresolved item may block production parity even when the remaining graph runs successfully.

## Authoritative sources

Re-check version-sensitive details instead of treating this reference as a frozen SDK contract:

- IAT ToolkitDocs source: `https://iip.oraclecorp.com/docs/iat/latest/llms.txt`
- [IAT Agent SDK configuration](https://iip.oraclecorp.com/docs/iat/v26.6.0/libraries/agent-sdk/configuration/)
- [IAT LangGraph runtime](https://iip.oraclecorp.com/docs/iat/v26.6.0/libraries/agent-sdk/runtime/langgraph/)
- [IAT conditional routing](https://iip.oraclecorp.com/docs/iat/v26.6.0/libraries/agent-sdk/how-to/build-conditional-routing/)
- [IAT short-term memory](https://iip.oraclecorp.com/docs/iat/v26.6.0/libraries/agent-sdk/how-to/short-term-memory/)
- [IAT interrupts](https://iip.oraclecorp.com/docs/iat/v26.6.0/libraries/agent-sdk/how-to/interrupt/)
- [IAT escape hatches](https://iip.oraclecorp.com/docs/iat/v26.6.0/libraries/agent-sdk/how-to/escape-hatches/)
- [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [LangGraph v1 release notes](https://docs.langchain.com/oss/python/releases/langgraph-v1)
