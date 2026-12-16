from datetime import datetime, timezone

from pystac import Asset, Collection, Extent, MediaType, Provider, SpatialExtent, Summaries, TemporalExtent

from dep_collections.utils import ITEM_ASSETS_EXTENSION, RASTER_EXTENSION, model_item_link


dep_s2_agc = Collection(
    id="dep_s2_agc",
    title="Aboveground Carbon (Sentinel-2, 10 m)",
    description=(
        "Annual estimates of living aboveground vegetation carbon density for the Pacific "
        "region at 10 m resolution, in tonnes of carbon per hectare.\n\n"
        "Lineage:\n"
        "A deep learning model estimates vegetation height from Sentinel-2 annual GeoMAD. "
        "The Asner et al. (2016) height-to-carbon equation converts height to carbon density. "
        "ESA WorldCover 2021 identifies eligible land, and land with NDVI below 0.3 is assigned "
        "zero. The status raster distinguishes modelled estimates, assigned zeros, water, "
        "unavailable inputs, and unknown land cover.\n\n"
        "Processing level:\nModelled\n\nDataset type:\nModelled surface"
    ),
    extent=Extent(
        SpatialExtent([[100, -30, -100, 30]]),
        TemporalExtent([[datetime(2017, 1, 1, tzinfo=timezone.utc), None]]),
    ),
    license="CC-BY-4.0",
    keywords=["aboveground carbon", "carbon density", "vegetation", "sentinel-2"],
    providers=[
        Provider(
            name="Digital Earth Pacific",
            roles=["producer", "processor", "host"],
            url="https://digitalearthpacific.org",
        ),
    ],
    summaries=Summaries({"gsd": [10], "constellation": ["sentinel-2"]}),
    stac_extensions=[
        ITEM_ASSETS_EXTENSION,
        RASTER_EXTENSION,
        "https://stac-extensions.github.io/classification/v1.0.0/schema.json",
    ],
    extra_fields={
        "item_assets": {
            "carbon": {
                "title": "Aboveground carbon density",
                "type": MediaType.COG,
                "roles": ["data"],
                "raster:bands": [{"data_type": "float32", "nodata": "nan", "unit": "t C/ha"}],
            },
            "status": {
                "title": "Carbon estimate status",
                "type": MediaType.COG,
                "roles": ["data"],
                "raster:bands": [{"data_type": "uint8", "nodata": 255, "unit": "1"}],
                "classification:classes": [
                    {"value": 0, "description": "excluded water"},
                    {"value": 1, "description": "unavailable inputs"},
                    {"value": 4, "description": "modelled (including genuine zero)"},
                    {"value": 5, "description": "unknown classification"},
                    {"value": 7, "description": "NDVI-assumed zero"},
                ],
            },
            "source-items": {
                "title": "Input STAC Items",
                "type": "application/vnd.apache.parquet",
                "roles": ["metadata"],
            },
        },
    },
)

dep_s2_agc.add_asset(
    "geoparquet-items",
    Asset(
        href="https://dep-public-data.s3.us-west-2.amazonaws.com/dep_s2_agc/0-1-5/dep_s2_agc_0-1-5_items.parquet",
        title="STAC items (0-1-5) as GeoParquet",
        media_type="application/vnd.apache.parquet",
        roles=["collection-mirror"],
    ),
)

dep_s2_agc.add_link(
    model_item_link(
        "dep_s2_agc_2024-12-31",
        "ML Model: DEP Aboveground Carbon Height Model (24123113h21)",
    )
)
