import json

import ichatbio.types
import pytest
from ichatbio.agent_response import (
    ArtifactResponse,
    ProcessBeginResponse,
    ProcessLogResponse,
    ResponseMessage,
)

import agent
from conftest import resource
from src.agent import MapAgent


@pytest.mark.httpx_mock(
    should_mock=lambda request: request.url == "https://artifact.test"
)
@pytest.mark.asyncio
async def test_make_geojson(context, messages, httpx_mock):
    content = resource("buried_list_of_lat_lons.json")
    httpx_mock.add_response(url="https://artifact.test", text=content)

    await MapAgent().run(
        context,
        "Get points colored by size",
        "plot",
        agent.Parameters(
            artifact=ichatbio.types.Artifact(
                local_id="#0000",
                description="na",
                mimetype="na",
                uris=["https://artifact.test"],
                metadata={},
            )
        ),
    )

    # Message objects are restricted to the following types:
    messages: list[ResponseMessage]

    # We can test all the agent's responses at once
    match messages:
        case [
            ProcessBeginResponse(summary="Creating map data"),
            ProcessLogResponse(text="Retrieving artifact #0000 content from https://artifact.test"),
            ProcessLogResponse(text="Generating JQ query string"),
            ProcessLogResponse(text=plan),
            ProcessLogResponse(text="Generated JQ query", data={"query_string": query_string}),
            ProcessLogResponse(text="JQ query extracted 3 geographic points"),
            ArtifactResponse(
                mimetype="application/json",
                description="GeoJSON points extracted from artifact #0000",
                uris=None,
                content=raw_content,
                metadata={"format": "geojson"},
            )
        ]:
            assert plan.startswith("*Plan to extract map data: ") and len(plan) > len("*Plan to extract map data: ")
            assert query_string.startswith(".points[]")

            content = json.loads(raw_content.decode("utf-8"))
            assert content == {
                "type": "FeatureCollection",
                "features": [
                    {
                        "id": 0,
                        "geometry": {"coordinates": [10.7, 53.1], "type": "Point"},
                        "properties": {'value': 1},
                        "type": 'Feature'
                    },
                    {
                        "id": 1,
                        "geometry": {"coordinates": [5.5, 3.3], "type": "Point"},
                        "properties": {"value": 2},
                        "type": "Feature"
                    },
                    {
                        "id": 2,
                        "geometry": {"coordinates": [70.0, 59.5], "type": "Point"},
                        "properties": {"value": 3},
                        "type": 'Feature'
                    }
                ]
            }
        case _:
            pytest.fail()
