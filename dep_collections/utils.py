from pystac import Link

PRODUCTION_STAC_URL = "https://stac.digitalearthpacific.org"
WMS_URL = "https://ows.prod.digitalearthpacific.io/wms"

# Shared STAC extension schema URLs
CLASSIFICATION_EXTENSION = "https://stac-extensions.github.io/classification/v1.1.0/schema.json"
EO_EXTENSION = "https://stac-extensions.github.io/eo/v1.1.0/schema.json"
FILE_EXTENSION = "https://stac-extensions.github.io/file/v2.1.0/schema.json"
ITEM_ASSETS_EXTENSION = "https://stac-extensions.github.io/item-assets/v1.0.0/schema.json"
MLM_EXTENSION = "https://stac-extensions.github.io/mlm/v1.5.1/schema.json"
PROCESSING_EXTENSION = "https://stac-extensions.github.io/processing/v1.3.0/schema.json"
PROJECTION_EXTENSION = "https://stac-extensions.github.io/projection/v1.1.0/schema.json"
RASTER_EXTENSION = "https://stac-extensions.github.io/raster/v1.1.0/schema.json"
RENDER_EXTENSION = "https://stac-extensions.github.io/render/v2.0.0/schema.json"
VERSION_EXTENSION = "https://stac-extensions.github.io/version/v1.2.0/schema.json"


def model_item_link(model_id: str, title: str) -> Link:
    """Create a STAC MLM ``derived_from`` link to an item in ``dep_ml_models``."""
    return Link(
        rel="derived_from",
        target=f"{PRODUCTION_STAC_URL}/collections/dep_ml_models/items/{model_id}",
        media_type="application/geo+json",
        title=title,
    )
