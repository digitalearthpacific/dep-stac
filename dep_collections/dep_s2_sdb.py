from pystac import (
    Link,
    Collection,
    Extent,
    SpatialExtent,
    TemporalExtent,
    Provider,
    Summaries,
)
from datetime import datetime, timezone
from dep_collections.utils import WMS_URL, model_item_link

extent = Extent(
    SpatialExtent([[100, -30, 260, 30]]),
    TemporalExtent([[datetime(2012, 1, 1, 0, 0, 0, 0, timezone.utc), None]]),
)

# Create a Collection
dep_s2_sdb = Collection(
    id="dep_s2_sdb",
    description="This dataset provides bathymetric estimates for optically shallow, clear coastal waters across the Pacific region using satellite imagery. It enables mapping of seabed depth in shallow coastal areas (typically down to depths where the seafloor remains optically visible - up to 30 m depth) where traditional survey data may be limited. The dataset supports marine spatial planning, coastal management, and environmental monitoring.\n\nLineage:\nDerived from multispectral satellite imagery using bathymetric inversion methods to estimate shallow water depth.\n\nProcessing level:\nModelled\n\nDataset type:\nModelled surface",
    title="Satellite-Derived Bathymetry (Sentinel-2, 10 m)",
    extent=extent,
    license="CC-BY-4.0",
    keywords=["bathymetry", "shallow water", "marine"],
    providers=[
        Provider(
            name="Digital Earth Pacific",
            roles=["processor", "host"],
            url="https://digitalearthpacific.org",
        ),
        Provider(
            name="ESA",
            roles=["producer", "licensor"],
            url="https://sentinel.esa.int/web/sentinel/missions/sentinel-2",
        ),
    ],
    summaries=Summaries(
        {
            "gsd": [10],
            "eo:bands": [
                {
                    "name": "depth",
                    "common_name": "depth",
                    "description": "Mean of the estimated depth of water, masked by a count of the number of times it was estimated",
                    "min": 0,
                    "max": 2,
                    "nodata": -32767,
                },
                {
                    "name": "mean",
                    "common_name": "mean",
                    "description": "Mean of the depth of water estimated",
                    "min": 0,
                    "max": 2,
                    "nodata": -32767,
                },
                {
                    "name": "stdev",
                    "common_name": "stdev",
                    "description": "Standard deviation of the depth of water",
                    "min": 0,
                    "max": 2,
                    "nodata": -32767,
                },
                {
                    "name": "count",
                    "common_name": "count",
                    "description": "Count of the number of times the depth was estimated",
                    "min": 0,
                    "max": 2,
                    "nodata": -32767,
                },
            ],
            "platform": ["Sentinel-2A", "Sentinel-2B", "Sentinel-2C"],
        }
    ),
)


dep_s2_sdb.add_link(
    Link(
        rel="wms",
        target=WMS_URL,
        media_type="application/vnd.ogc.wms_xml",
        title="WMS Service for this Collection",
        extra_fields={
            "wms:layers": ["sdb"],
            "wms:styles": ["blues_depth"],
            "wms:dimensions": {},
        },
    )
)

dep_s2_sdb.add_link(
    model_item_link(
        "dep_s2_sdb_2025-06-13",
        "ML Model: DEP Satellite-Derived Bathymetry Random Forest (2025-06-13)",
    )
)
