import json
from typing import override, Any

import dotenv
from ichatbio.agent import IChatBioAgent
from ichatbio.agent_response import ResponseContext, IChatBioAgentProcess
from ichatbio.server import build_agent_app
from ichatbio.types import AgentCard, AgentEntrypoint, Artifact
from pydantic import BaseModel
from starlette.applications import Starlette

from app_config import reload, set_llm_credentials
from plot import render_points_as_geojson
from procedures import extract_map_data_from_json, retrieve_artifact_content, extract_json_schema


class Parameters(BaseModel):
    artifact: Artifact


class MapAgent(IChatBioAgent):
    """
    Transforms JSON artifacts into GEOJSON map data.
    """

    @override
    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="Map Agent",
            description="Visualizes geographic data on interactive maps.",
            icon="https://raw.githubusercontent.com/acislab/ichatbio/refs/heads/main/icon.svg",
            documentation_url="https://github.com/acislab/ichatbio-map-agent",
            url=None,
            entrypoints=[
                AgentEntrypoint(
                    id="plot",
                    description="Generates GeoJSON data from JSON artifacts that contain geographic data.",
                    parameters=Parameters,
                )
            ],
        )

    @override
    async def run(
            self,
            context: ResponseContext,
            request: str,
            entrypoint: str,
            params: BaseModel | None,
            metadata: dict[str, Any] | None = None
    ):
        params: Parameters
        set_llm_credentials(metadata)

        # Start a process to log the agent's actions
        async with context.begin_process(summary="Creating map data") as process:
            process: IChatBioAgentProcess

            source_artifact = params.artifact
            source_content = await retrieve_artifact_content(source_artifact, process)
            schema = extract_json_schema(source_content)

            map_data = await extract_map_data_from_json(request, source_content, schema, source_artifact, process)
            if map_data is None:
                return

            geojson_data = render_points_as_geojson(map_data)
            await process.create_artifact(
                mimetype="application/json",
                description=f"GeoJSON points extracted from artifact {params.artifact.local_id}",
                content=json.dumps(geojson_data).encode("utf-8"),
                metadata={"format": "geojson"},
            )

            await context.reply(
                "Notice 1: If you want to make any changes or variations on this map, do NOT try to modify the GEOJSON"
                " artifact I just provided. Any direct modifications will corrupt the artifact metadata and prevent the"
                " map from being shown to the user. Similarly, do NOT ask me to modify a GEOJSON artifact such as the"
                " one I just provided. It is missing a lot of context from the original JSON artifact and will likely"
                " yield a bad result."
            )


def create_app() -> Starlette:
    dotenv.load_dotenv()
    reload()
    agent = MapAgent()
    app = build_agent_app(agent)
    return app
