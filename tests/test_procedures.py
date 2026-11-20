import json

import pytest
from ichatbio.types import Artifact

from conftest import resource
from plot import LabeledGeoPoint, render_points_as_geojson
from procedures import extract_json_schema, extract_map_data_from_json

@pytest.fixture
def artifact():
    return Artifact(
        local_id="#beef",
        description="Point data",
        mimetype="application/json",
        uris=["https://artifact.test"],
        metadata={},
    )

@pytest.mark.asyncio
async def test_extract_points(process, artifact):
    content = json.loads(resource("buried_list_of_lat_lons.json"))
    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Extract point data", content, schema, artifact, process)

    assert map_data == [
        LabeledGeoPoint(latitude=53.1, longitude=10.7, value=None),
        LabeledGeoPoint(latitude=3.3, longitude=5.5, value=None),
        LabeledGeoPoint(latitude=59.5, longitude=70.0, value=None)
    ]

@pytest.mark.asyncio
async def test_read_complicated_path(process, artifact):
    content = {
        "items": [
            {"indexTerms": {"geopoint": {"lat": 40.09325, "lon": -122.22687}}},
            {"indexTerms": {"geopoint": {"lat": 0.9166666667, "lon": 19.1}}},
        ]
    }

    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Extract point data", content, schema, artifact, process)

    assert map_data == [
        LabeledGeoPoint(latitude=40.09325, longitude=-122.22687, value=None),
        LabeledGeoPoint(latitude=0.9166666667, longitude=19.1, value=None)
    ]


@pytest.mark.asyncio
async def test_read_complicated_path_with_string_values(process, artifact):
    content = {
        "items": [
            {
                "data": {
                    "dwc:decimalLatitude": "23.075",
                    "dwc:decimalLongitude": "-99.225",
                }
            },
            {
                "data": {
                    "dwc:decimalLatitude": "23.1083333",
                    "dwc:decimalLongitude": "-99.2416667",
                }
            },
        ]
    }

    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Extract point data", content, schema, artifact, process)

    assert map_data == [
        LabeledGeoPoint(latitude=23.075, longitude=-99.225, value=None),
        LabeledGeoPoint(latitude=23.1083333, longitude=-99.2416667, value=None)
    ]


@pytest.mark.asyncio
async def test_read_path_from_list_as_root(process, artifact):
    content = [
        {"dwc:decimalLatitude": "23.075", "dwc:decimalLongitude": "-99.225"},
        {"dwc:decimalLatitude": "23.1083333", "dwc:decimalLongitude": "-99.2416667"},
    ]

    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Extract point data", content, schema, artifact, process)

    assert map_data == [
        LabeledGeoPoint(latitude=23.075, longitude=-99.225, value=None),
        LabeledGeoPoint(latitude=23.1083333, longitude=-99.2416667, value=None)
    ]


@pytest.mark.asyncio
async def test_missing_properties(process, artifact):
    content = {
        "items": [
            {
                "data": {
                    "dwc:decimalLatitude": "23.075",
                    "dwc:decimalLongitude": "-99.225",
                }
            },
            {"data": {}},
        ]
    }

    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Extract point data", content, schema, artifact, process)

    assert map_data == [
        LabeledGeoPoint(latitude=23.075, longitude=-99.225, value=None)
    ]

@pytest.mark.parametrize("file_path", [
    "buried_list_of_lat_lons.json",
    "list_of_buried_lat_lons.json",
    "list_of_lat_lon_strings.json",
    "list_of_lat_lons.json",
])
@pytest.mark.asyncio
async def test_example_data(process, artifact, file_path):
    content = json.loads(resource(file_path))
    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Extract point data", content, schema, artifact, process)

    assert map_data

@pytest.mark.asyncio
async def test_example_data(process, artifact):
    content = json.loads(resource("nasa.json"))
    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Color by temperature", content, schema, artifact, process)

    assert len(map_data) == 16
    assert map_data[-3:] == [
        LabeledGeoPoint(latitude=-19.33152, longitude=47.26593, value=17.3800048828125),
        LabeledGeoPoint(latitude=51.2166666667, longitude=4.4166666667, value=5.82000732421875),
        LabeledGeoPoint(latitude=40.32251, longitude=-122.1783, value=19.6300048828125)
    ]


@pytest.mark.asyncio
async def test_example_data(process, artifact):
    content = json.loads(resource("inaturalist_rattus_rattus.json"))
    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Color by month of observation", content, schema, artifact, process)

    assert map_data == [
        LabeledGeoPoint(latitude=55.8412032202, longitude=37.610068256, value=3),
        LabeledGeoPoint(latitude=55.8381801362, longitude=37.610570426, value=3)
    ]

@pytest.mark.asyncio
async def test_gbif_data(process, artifact):
    content = json.loads(resource("gbif_bears.json"))
    schema = extract_json_schema(content)
    map_data = await extract_map_data_from_json("Extract point data", content, schema, artifact, process)

    assert map_data == [
        LabeledGeoPoint(latitude=46.76289, longitude=10.08991, value=None),
        LabeledGeoPoint(latitude=52.87748, longitude=-118.183382, value=None),
        LabeledGeoPoint(latitude=42.57, longitude=1.23, value=None)
    ]