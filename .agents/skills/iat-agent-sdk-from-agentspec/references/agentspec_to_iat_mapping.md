# Agent Spec to IAT Mapping

Use this guide to convert PyAgentSpec components into IAT `config.yaml` sections.

## Component: LLM

Agent Spec has `LlmConfig` implementations (for example `OciGenAiConfig`, `OpenAiCompatibleConfig`, `VllmConfig`).

```python
from pyagentspec.llms import OciGenAiConfig, LlmGenerationConfig
from iat_agent.interfaces.llms import LLMConfig, LLMKwargs

# AgentSpec to IAT LLM template
yet_another_llm = LLMConfig(
    model_id=OciGenAiConfig().model_id,
    compartment_id=OciGenAiConfig().compartment_id,
    model_kwargs=LLMKwargs(temperature=LlmGenerationConfig().temperature,
                           top_p=LlmGenerationConfig().top_p,
                           max_tokens=LlmGenerationConfig().max_tokens, ),
    provider=OciGenAiConfig().provider
)

# Convert into YAML and add to config.yaml
llms: dict[str, LLMConfig] = {
    "yet_another_llm": yet_another_llm, # give an appropriate name for the llm
    ...
}
```

## IAT's yaml config for llms

Map each LLM entry into `llms.<name>` in IAT config

```yaml
llms:
  yet_another_llm: # give an appropriate name for the llm
    model_id: ...
    compartment_id: ...
    auth_type: ...
    auth_profile: ...
    provider: ...
    model_kwargs: ...
```

Guidance:
- Keep one stable label per LLM and reference that label from agents.
- Preserve provider/auth details exactly when available.
 
## Component: Prompt

Map each Prompt entry into `prompts.<name>` in IAT config

```python
from iat_agent.interfaces.prompts import PromptConfig, PromptTypes, RoleType

yet_another_role_prompt = PromptConfig(
    prompt_type=PromptTypes.ROLE_PROMPT,
    prompt_order=[RoleType.SYSTEM, RoleType.PLACEHOLDER],
    prompt_snippets={
        RoleType.SYSTEM.value: "Agentspec prompt",
        RoleType.PLACEHOLDER.value: "{messages}",
    }
)

yet_another_pipeline_prompt = PromptConfig(
    prompt_type=PromptTypes.PIPELINE_PROMPT,
    prompt_order=[RoleType.SYSTEM, RoleType.PLACEHOLDER],
    prompt_snippets={
        RoleType.SYSTEM.value: "Agentspec prompt",
        RoleType.PLACEHOLDER.value: "{messages}"
    }
)

# Convert into YAML and add to config.yaml
prompts: dict[str, PromptConfig] = {
    "yet_another_role_prompt": yet_another_role_prompt, # give an appropriate name for the prompt
    "yet_another_pipeline_prompt": yet_another_pipeline_prompt, # give an appropriate name for the prompt
}

```

## IAT's yaml config for prompts
```yaml
prompts:
  yet_another_role_prompt: # give an appropriate name for the prompt
    prompt_type: ...
    prompt_order: ...
    prompt_snippets: ...

  yet_another_pipeline_prompt: # give an appropriate name for the prompt
    prompt_type: ...
    prompt_order: ...
    prompt_snippets: ...

```

Guidance:
- Use `ROLE_PROMPT` for conversational agent/system instructions.
- Use `PIPELINE_PROMPT` for deterministic pipeline transform steps.


## Component: Tools

Map each Tool / Lambda entry into `lambdas.<name>` in IAT config

* Tools and steps in AgentSpec can be represented as `LambdaFunction` in IAT
* Classes implementing `LambdaFunction` are callable classes that serve dual purpose of a UDF / step in a pipeline and a tool.
* The implementation gets linked in config that represent `LambdaConfig`
* For branching `is_conditional` is set to true and `conditional_mapping` needs to be mapped to appropriate nodes.

## Example 1:

```yaml
class LambdaFunctionImplementation1(LambdaFunction):
  def __call__(state: TypedDict):
    # return updated variables                        
```

```yaml
lambdas:
  lambda_name_1:
    name: "NameOfLambda"
    description: "Clear description of what this Lambda does"
    lambda_schema:
      members_annotations:
        state: "typing.TypedDict"
    lambda_class: package.path.module.LambdaFunctionImplementation1
```

## Example 2:

```python
class LambdaFunctionImplementation2(LambdaFunction):
  def __call__(a: int, b: int):
    # return updated variables                        
```

```yaml
lambdas:
  lambda_name_1:
    name: "NameOfLambda"
    description: "Clear description of what this Lambda does"
    lambda_schema:
      members_annotations:
        a: int
        b: int
    lambda_class: package.path.module.LambdaFunctionImplementation2
```

## Example 3:

```python
class LambdaFunctionImplementationConditional(LambdaFunction):
  def __call__(v: int):
      if v % 2 == 0:
        return "even"
      else:
        return "odd"
```

```yaml
lambdas:
  lambda_name_1:
    name: "NameOfLambda"
    description: "Clear description of what this Lambda does"
    lambda_schema:
      members_annotations:
        v: int
    lambda_class: package.path.module.LambdaFunctionImplementationConditional
    is_conditional: True
    conditional_mapping:
      even: next_node_label_1
      odd: next_node_label_2
```

Guidance:
- Ensure `lambda_class` points to a concrete callable implementation.
- Set `is_conditional: true` and `conditional_mapping` when a tool/lambda returns route labels.


## Component: Agent

Map each Agent entry into `agents.<name>` in IAT config

```python
from pyagentspec.agent import Agent
from iat_agent.interfaces.agents import AgentConfig, AgentType

AgentConfig(
    agent_type=AgentType.SUPERVISOR | AgentType.REACT,
    llm="agent_llm" | Agent().llm, # We get this from llms key 
    prompt="agent_prompt_label" | Agent().custom_instruction # We get this from prompts key
    tools=["lambda_name_1", "lambda_name_2"] | Agent().tools  # We get this from lambdas key
    agents=["agent_1", "agent_2"] | Agent().agents # We get this from agents key when agent_type is SUPERVISOR
    ...
)

```

```yaml
agents:
  hr_agent:
    agent_type: REACT
    llm: agent_llm
    prompt: hr_prompt
    tools: [search_hr_database]
```

Supervisor pattern:

```yaml
agents:
  customer_service_manager:
    agent_type: SUPERVISOR
    llm: manager_llm
    prompt: manager_prompt
    agents: [refund_specialist, satisfaction_surveyor]
```

Guidance:
- Use `REACT` for tool-using conversational agents.
- Use `SUPERVISOR` for manager/worker orchestration.
- Keep tool and child-agent references aligned with declared keys.

## Component: Flow/Edges to Graphs

From previously added components build the graph as follows to be added to the config.

Guidance:
* Always define a `primary` subgraph entry point.
* Aggregate all outgoing edges from the same source into one destination list.
* Use `end` for terminal nodes.

```yaml
graphs:
  graph_name:
    sub_graph_name_1:
      start: [node1]
    primary:
      start: [node_name_1, node_name_2]
      node_name_1: [sub_graph_name_1]
      sub_graph_name_1: [node_name_3]
      node_name_2: [node_name_3]
      node_name_3: [end]
```

## AgentSpec to IAT: Component: ControlFlowEdge
* `ControlFlowEdge` represents an edge with source to destination mapping of variables defined
* To map it to IAT, all destinations of a source need to be aggregated into a list as shown in example below

```python
from pyagentspec.flows.edges import ControlFlowEdge
control_flow_edges = [
    ControlFlowEdge(source_step=StartStep(), destination_step=step_1),
    ControlFlowEdge(source_step=step_1, destination_step=step_2),
    ControlFlowEdge(source_step=step_1, destination_step=step_3),
    ControlFlowEdge(source_step=step_2, destination_step=step_4),
    ControlFlowEdge(source_step=step_3, destination_step=step_4),
    ControlFlowEdge(source_step=step_4, destination_step=CompleteStep(name="final_step")),
]
```

```yaml
graphs:
  graph_name:
    primary:
      start: [step_1]
      step1: [step_2, step_3]
      step_2: [step_4]
      step_3: [step_4]
      step_4: [end]
```

## Component: Data Mapping to Graph States

* `DataFlowEdge` represents the flow of data thru the flow or graph, in case of IAT they are represented by GraphState.
* `DataFlowEdge` maps `source_output` to `destination_input` – it's a variable name change, and we can keep one thru the flow as long as we're consistent.
* `DataFlowEdge` will also inform all variables in state that are needed.

```yaml
graph_states:
  graph_name:
    sub_graph_name_1:
      var1: "str | int | bool ..."
    primary:
      var1: "str | int | bool ..."
      var2: "str | int | bool ..."
```

## Mapping property to types:

* IAT gets mapped to basic python types or pre-defined type classes

```yaml
from pyagentspec.property import *

  {
    BooleanProperty: "bool",
    FloatProperty: "float",
    MessageProperty: "typing.Annotated[list[langchain_core.messages.AnyMessage], langgraph.graph.message.add_messages]",
    IntegerProperty: "int",
    StringProperty: "str",
    AnyProperty: "typing.Any",
    ListProperty: "list",
    DictProperty: "dict",
    ObjectProperty: "package.path.module.class",
    UnionProperty: "typing.Union",
  }

```

Guidance:
* Include all variables required across nodes/agents.
* Keep names consistent even if source edges rename variables.
* Prefer explicit state members for non-message data dependencies.

