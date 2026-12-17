"""Starter IAT Agent SDK entrypoint.

This template follows the documented Agent SDK pattern:

- load declarative YAML from `resources/agent-config.yaml`
- construct `ConfigCrate`
- instantiate `IATAgentPipeline`
- build an `InputCrate`
- execute the configured graph through `lowcode_pipeline_async`

Customize the runtime graph label, pipeline placeholders, and any project
lambda/tool implementations as your agent workflow evolves.
"""

import asyncio
from pathlib import Path

from yaml import safe_load

from iat_agent.interfaces.interfaces import ConfigCrate, InputCrate
from iat_agent.pipelines.pipeline import IATAgentPipeline


CONFIG_PATH = Path(__file__).resolve().parents[1] / "resources" / "agent-config.yaml"
DEFAULT_GRAPH_LABEL = "example_graph"


def load_config(path: Path) -> ConfigCrate:
    """Load the declarative Agent SDK configuration from YAML."""

    with path.open("r", encoding="utf-8") as config_file:
        config_data = safe_load(config_file) or {}
    return ConfigCrate(**config_data)


def build_input_crate(
    user_message: str,
) -> InputCrate:
    """Build the minimal pipeline input expected by common graph-based examples."""

    return InputCrate(
        **{
            "pipeline_placeholders": {
                "messages": [("user", user_message)],
            }
        }
    )


async def build_pipeline(config_path: Path) -> IATAgentPipeline:
    """Instantiate the configured IAT agent pipeline."""

    config_crate = load_config(config_path)
    return await IATAgentPipeline.instantiate(config_crate)


async def run_agent(
    pipeline: IATAgentPipeline,
    input_args,
):
    """Run the configured IAT agent pipeline."""

    runtime_graph_label = input_args.get("runtime_graph_label", DEFAULT_GRAPH_LABEL)
    user_message = input_args.get(
        "user_message",
        "Hello from the IAT agent scaffold",
    )
    input_crate = build_input_crate(user_message=user_message)

    return await pipeline.lowcode_pipeline_async(
        **{
            "pipeline_input": input_crate,
            "predefined_runtime_graph_label": runtime_graph_label,
        }
    )


if __name__ == "__main__":
    # Note: Global variables are used here for simplicity, but consider dependency injection for more complex projects
    pipeline = asyncio.run(build_pipeline(config_path=CONFIG_PATH))
    result = asyncio.run(run_agent(pipeline, {}))
    print(result.output)
