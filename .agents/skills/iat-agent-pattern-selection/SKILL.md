---
name: iat-agent-pattern-selection
description: Choose the smallest IAT Agent SDK design pattern before implementation. Use during an agent application's interview, proposal, or design phase when deciding between a single agent, multi-agent design, explicit LangGraph workflow, or the IAT Agent SDK LangChain Deep Agent option; route to only the relevant current IAT documentation section before selecting a pattern.
---

# IAT Agent Pattern Selection

Use this skill before authoring an Agent SDK design. It records a design-time
choice; it does not implement the chosen pattern or bypass approval gates.

## Source of truth and targeted reading

Start with [Agent SDK Design Guidelines](https://iip.oraclecorp.com/docs/iat/latest/best_practices/agent_sdk_design_guidelines/). Read only the page needed for the pending decision:

- Runtime choice: [Runtime Selection](https://iip.oraclecorp.com/docs/iat/latest/best_practices/agent_sdk_design_guidelines/runtime-selection/).
- Fixed product flow versus dynamic reasoning: [Workflow vs Agent](https://iip.oraclecorp.com/docs/iat/latest/best_practices/agent_sdk_design_guidelines/workflow-vs-agent/).
- IAT agent type and orchestration shape: [Agent Patterns by Runtime](https://iip.oraclecorp.com/docs/iat/latest/best_practices/agent_sdk_design_guidelines/agent-types/).
- Multi-agent implementation after it is selected: [Create Multi-agent Flow](https://iip.oraclecorp.com/docs/iat/latest/libraries/agent-sdk/how-to/multi-agent-flow/).
- Explicit graph implementation after it is selected: [Use LangGraph Runtime](https://iip.oraclecorp.com/docs/iat/latest/libraries/agent-sdk/runtime/langgraph/).
- LangChain Deep Agent option: [Customer Support Deep Agent Example](https://iip.oraclecorp.com/docs/iat/latest/getting_started/quick_start_examples/customer_support_deepagent_example/).

For broader Agent SDK configuration conventions, read [Building Agents and Pipelines with IAT](https://iip.oraclecorp.com/docs/iat/latest/best_practices/building-agents-and-pipelines-with-iat/). Do not load implementation how-to pages before the pattern decision requires them.

## Selection workflow

1. Gather the user goal, fixed versus dynamic decisions, ownership boundaries, state and routing needs, tool surface, context-window risk, and operational constraints.
2. Read `Workflow vs Agent`; read `Runtime Selection` when the runtime is not already fixed.
3. Select exactly one pattern below. Prefer `single_agent` unless a concrete requirement disproves it.
4. Record the selected pattern, concise rationale, rejected simpler alternative, and documentation page consulted in the proposal or design artifact.
5. Hand off only to the matching implementation skill after approval.

## Patterns and handoffs

- `single_agent`: One bounded goal, one coherent tool surface, and no independent specialist ownership. Use a simple IAT Agent SDK design; then use `iat-agent-sdk-config-authoring` if configuration is needed.
- `multi_agent`: Independent specialists or explicit delegation have distinct inputs, outputs, or ownership boundaries. Read `Agent Patterns by Runtime`, then `Create Multi-agent Flow`; use `iat-agent-sdk-graph-topology-design` only when the topology must be designed.
- `workflow_langgraph`: Product-owned control flow needs explicit branches, joins, state, retries, or checkpointing. Read `Runtime Selection`, `Workflow vs Agent`, and `Use LangGraph Runtime`; then use graph-topology, state-modeling, routing, or checkpoint skills only for the capabilities actually selected.
- `deep_agent_placeholder`: Select the IAT Agent SDK LangChain `DEEPAGENT` option when the approved design needs long-horizon planning, delegation, tools, skills, or memory beyond a bounded single-agent flow. Read `Agent Patterns by Runtime` and the deep-agent example. The `placeholder` label records the design choice; implement it only after design approval through the matching Agent SDK configuration work.

## Selection boundaries

- Do not use a multi-agent pattern solely to split ordinary sequential work.
- Do not select LangGraph merely because a flow has several steps; select it when explicit product-owned graph behavior is required.
- Do not implement `deep_agent_placeholder` before design approval or use it to avoid defining the bounded behavior, tools, and state required by the design.
- Keep IAT documentation authoritative. Do not copy SDK-specific configuration rules into this skill.
