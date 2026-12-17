---
name: iat-agent-sdk-from-wayflow
description: Transform Wayflow agent/workflow implementations into IAT pipeline configuration and supporting Python wiring. Use when the input is Wayflow code or specs and the output must be an IAT-ready YAML config (`chain_type`, `llms`, `prompts`, `lambdas`, `agents`, `graphs`, `graph_states`) plus any required lambda/tool classes.
---

# Wayflow to IAT

Convert Wayflow-oriented implementations into IAT configs in a deterministic, reviewable way.

If you need broader IAT workflow guidance or need to confirm which IAT skill family to use, read `~/.agents/skills/iat-agent-service-project-init/references/iat-skill-family-workflow.md` first.

For version-sensitive SDK behavior, schema or config changes, generated YAML, or MCP/tool setup, use `iat-toolkitdocs-setup` and fetch current IAT docs through toolkitdocs before relying on historical skill text.

## Default workflow

1. Ask for wayflow version from the user and make sure the version is between 25.4.1 >= and <= 26.1.2
2. Parse the source implementation and extract a neutral manifest.
3. Map components to IAT sections using [references/mapping.md](references/mapping.md).
4. Generate a draft IAT YAML by refering to the skill `$iat-agent-sdk-graph-topology-design`
5. Add or fix runtime Python classes for every mapped lambda/tool.
6. Validate graph wiring and state annotations against the intended behavior.

## Build the neutral manifest first

Represent the Wayflow implementation as a compact JSON or YAML manifest before generating IAT. Use this shape:

```json
{
  "chain_type": "LANG_GRAPH",
  "llms": {
    "agent_llm": {
      "model_id": "openai.gpt-4o",
      "service_endpoint": "https://...",
      "auth_type": "SECURITY_TOKEN",
      "auth_profile": "DEFAULT"
    }
  },
  "prompts": {
    "main_prompt": {
      "prompt_type": "ROLE_PROMPT",
      "prompt_order": ["SYSTEM", "PLACEHOLDER"],
      "prompt_snippets": {
        "SYSTEM": "You are a helpful assistant",
        "PLACEHOLDER": "{messages}"
      }
    }
  },
  "lambdas": {
    "my_tool": {
      "name": "MyTool",
      "description": "Fetch weather",
      "members_annotations": {"query": "str"},
      "lambda_class": "my_pkg.tools.MyTool"
    }
  },
  "agents": {
    "research_agent": {
      "agent_type": "REACT",
      "llm": "agent_llm",
      "prompt": "main_prompt",
      "tools": ["my_tool"],
      "state": {
        "name": "CustomState",
        "members_annotations": {
          "messages": "typing.Annotated[list[langchain_core.messages.AnyMessage], langgraph.graph.message.add_messages]"
        }
      }
    }
  },
  "graphs": {
    "research_graph": {
      "primary": {
        "start": ["research_agent"]
      }
    }
  },
  "graph_states": {
    "research_graph": {
      "primary": {
        "name": "CustomState",
        "members_annotations": {
          "messages": "typing.Annotated[list[langchain_core.messages.AnyMessage], langgraph.graph.message.add_messages]"
        }
      }
    }
  }
}
```

## Fill gaps after generation of IAT Config

1. Ensure every `lambda_class` points to a real Python class.
2. Verify each `agents.<name>.tools` entry exists under `lambdas`.
3. Verify each graph edge points to a declared node.
4. Add conditional routing only when the source behavior requires branching.
5. Keep names stable to simplify runtime and troubleshooting.

## Handling ambiguous mappings

If the Wayflow construct has no direct IAT equivalent:
- Preserve behavior, not syntax.
- Materialize the construct as a custom lambda and wire it explicitly in `graphs`.
- Leave a short `TODO` in the YAML next to the generated section.

## References

- Wayflow API: https://oracle.github.io/wayflow/{wayflow_version}/core/api/index.html
- IAT documentation MCP Tool: `toolkitdocs`
- Mapping guide: [wayflow_to_iat_mapping.md](references/wayflow_to_iat_mapping.md)
