import pytest

from plot import LabeledGeoPoint, render_points_as_geojson


@pytest.mark.asyncio
async def test_render_points_as_geojson(process, artifact):
    geo = render_points_as_geojson([
        LabeledGeoPoint(latitude=53.1, longitude=10.7, value=0.1),
        LabeledGeoPoint(latitude=3.3, longitude=5.5, value=0.2),
        LabeledGeoPoint(latitude=59.5, longitude=70.0, value=0.3)
    ])

    assert geo == {
        "features": [
            {
                "geometry": {"coordinates": [10.7, 53.1], "type": "Point"},
                "id": 0,
                "properties": {"value": 0.1},
                "type": "Feature",
            },
            {
                "geometry": {"coordinates": [5.5, 3.3], "type": "Point"},
                "id": 1,
                "properties": {"value": 0.2},
                "type": "Feature",
            },
            {
                "geometry": {"coordinates": [70.0, 59.5], "type": "Point"},
                "id": 2,
                "properties": {"value": 0.3},
                "type": "Feature",
            },
        ],
        "type": "FeatureCollection",
    }
