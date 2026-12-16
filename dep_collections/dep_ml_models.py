from datetime import datetime, timezone

from pystac import (
    Collection,
    Extent,
    Link,
    Provider,
    SpatialExtent,
    Summaries,
    TemporalExtent,
)

from dep_collections.utils import (
    FILE_EXTENSION,
    MLM_EXTENSION,
    PROCESSING_EXTENSION,
    VERSION_EXTENSION,
)

extent = Extent(
    SpatialExtent([[100, -30, -100, 30]]),
    TemporalExtent([[datetime(2024, 12, 31, tzinfo=timezone.utc), None]]),
)

dep_ml_models = Collection(
    id="dep_ml_models",
    title="Digital Earth Pacific Machine Learning Models",
    description=(
        "Catalog of trained machine learning models used to generate Digital Earth Pacific "
        "geospatial products across the Pacific region, including PyTorch deep learning models "
        "and scikit-learn random forest models.\n\n"
        "Licensing varies by model item: Digital Earth Pacific-trained models (Bathymetry, "
        "Seagrass Extent, Fiji MRD Land Cover) are licensed under CC-BY-4.0, whereas "
        "Geoneon-provided vegetation height and aboveground carbon models are licensed under "
        "custom Geoneon-SPC agreements (see each Item's description and license link; derived "
        "raster outputs are released under CC-BY-4.0 with attribution to Geoneon)."
    ),
    extent=extent,
    license="other",
    keywords=["machine learning", "models", "Sentinel-2", "Sentinel-1", "Pacific"],
    providers=[
        Provider(
            name="Digital Earth Pacific",
            roles=["processor", "host"],
            url="https://digitalearthpacific.org",
        ),
        Provider(
            name="Geoneon Pty Ltd",
            roles=["producer", "licensor"],
            url="https://www.geoneon.com",
        ),
    ],
    stac_extensions=[
        MLM_EXTENSION,
        FILE_EXTENSION,
        PROCESSING_EXTENSION,
        VERSION_EXTENSION,
    ],
    summaries=Summaries(
        {
            "mlm:tasks": {
                "type": "string",
                "enum": ["regression", "semantic-segmentation"],
            },
            "mlm:framework": {
                "type": "string",
                "enum": ["PyTorch", "scikit-learn"],
            },
            "mlm:accelerator": {
                "type": "string",
                "enum": ["cuda", "amd64"],
            },
            "dep:product": {
                "type": "string",
                "enum": [
                    "dep_s2_agc",
                    "dep_s2_sdb",
                    "dep_s2_seagrass",
                    "dep_s2_vegheight",
                    "dep_s2s1_mrd",
                ],
            },
        }
    ),
)

dep_ml_models.add_link(
    Link(
        rel="license",
        target="https://creativecommons.org/licenses/by/4.0/",
        media_type="text/html",
        title="CC-BY-4.0 (Digital Earth Pacific-trained models)",
    )
)
