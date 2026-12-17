# Config Patterns

Minimal current graph-oriented config pattern:

```yaml
chain_type: LANG_GRAPH_V2

llms:
  summary_llm:
    model_id: $MY_MODEL_ID
    service_endpoint: "https://inference.generativeai.us-chicago-1.oci.oraclecloud.com"
    compartment_id: "ocid1.compartment.oc1..example"
    auth_type: "SECURITY_TOKEN"
    auth_profile: "DEFAULT"
    model_kwargs: {}

prompts:
  summary_prompt:
    prompt_type: PIPELINE_PROMPT
    prompt_order: [input]
    prompt_snippets:
      input: "{input}"

graphs:
  summary_graph:
    primary:
      start: [summary_prompt]
      summary_prompt: [summary_llm]

graph_states:
  summary_graph:
    primary:
      name: SummaryState
      members_annotations:
        input: str
        output: str
        prompt: str
```

Checkpointer pattern:

```yaml
memory:
  memory_cp:
    type: "memory"

checkpointers:
  summary_graph:
    primary: memory_cp
```

Current pipeline config and older graph-builder config are different systems. Do not mix these shapes unless the task explicitly migrates between them.
