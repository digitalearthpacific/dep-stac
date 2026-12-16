"""Readable helpers and shared geometry/constants for DEP ML model STAC Items."""

from datetime import datetime
import importlib
import inspect
import pkgutil
from typing import Any

from pystac import Asset, Item, Link

from dep_collections.utils import (
    EO_EXTENSION,
    FILE_EXTENSION,
    MLM_EXTENSION,
    PROCESSING_EXTENSION,
    VERSION_EXTENSION,
)

ODP_BUCKET_URL = "https://dep-public-data.s3.us-west-2.amazonaws.com"
MODEL_COLLECTION_ID = "dep_ml_models"
PRODUCTION_COLLECTIONS_URL = "https://stac.digitalearthpacific.org/collections"
CC_BY_4_0_URL = "https://creativecommons.org/licenses/by/4.0/"

BASE_MODEL_EXTENSIONS = [
    EO_EXTENSION,
    MLM_EXTENSION,
    FILE_EXTENSION,
    PROCESSING_EXTENSION,
    VERSION_EXTENSION,
]

# Antimeridian-safe MultiPolygon geometries for PostGIS / pgstac ingestion.
PACIFIC_BBOX = [100.0, -30.0, -100.0, 30.0]
PACIFIC_GEOMETRY: dict[str, Any] = {
    "type": "MultiPolygon",
    "coordinates": [
        [[[100.0, -30.0], [180.0, -30.0], [180.0, 30.0], [100.0, 30.0], [100.0, -30.0]]],
        [[[-180.0, -30.0], [-100.0, -30.0], [-100.0, 30.0], [-180.0, 30.0], [-180.0, -30.0]]],
    ],
}

FIJI_BBOX = [176.52, -21.74, -177.45, -11.78]
FIJI_GEOMETRY: dict[str, Any] = {
    "type": "MultiPolygon",
    "coordinates": [
        [[[176.52, -21.74], [180.0, -21.74], [180.0, -11.78], [176.52, -11.78], [176.52, -21.74]]],
        [[[-180.0, -21.74], [-177.45, -21.74], [-177.45, -11.78], [-180.0, -11.78], [-180.0, -21.74]]],
    ],
}

DEP_PROVIDER_PRODUCER_HOST: dict[str, Any] = {
    "name": "Digital Earth Pacific",
    "roles": ["producer", "processor", "host"],
    "url": "https://digitalearthpacific.org",
}

DEP_PROVIDER_PROCESSOR_HOST: dict[str, Any] = {
    "name": "Digital Earth Pacific",
    "roles": ["processor", "host"],
    "url": "https://digitalearthpacific.org",
}

GEONEON_PROVIDER: dict[str, Any] = {
    "name": "Geoneon Pty Ltd",
    "roles": ["producer", "licensor"],
    "url": "https://www.geoneon.com",
}


def discover_models() -> list[tuple[str, Item]]:
    """Auto-discover all pystac.Item definitions under ``dep_models``."""
    import dep_models

    models: list[tuple[str, Item]] = []
    for _, modname, _ in pkgutil.iter_modules(
        dep_models.__path__, dep_models.__name__ + "."
    ):
        mod = importlib.import_module(modname)
        for name, obj in inspect.getmembers(mod):
            if isinstance(obj, Item):
                models.append((f"{modname}.{name}", obj))
    return sorted(models, key=lambda entry: entry[1].id)


def model_asset(
    s3_key: str,
    *,
    title: str,
    artifact_type: str,
    size: int,
    checksum: str,
    bands: list[dict[str, Any]],
    media_type: str = "application/zip",
) -> Asset:
    """Create the primary ``mlm:model`` asset with file metadata and ``eo:bands``."""
    return Asset(
        href=f"{ODP_BUCKET_URL}/{s3_key}",
        title=title,
        media_type=media_type,
        roles=["mlm:model"],
        extra_fields={
            "mlm:artifact_type": artifact_type,
            "file:size": size,
            "file:checksum": checksum,
            "eo:bands": bands,
        },
    )


def patch_input(name: str, bands: list[str], size: int, description: str) -> dict[str, Any]:
    """Build an ``mlm:input`` entry for 2D image patch models."""
    return {
        "name": name,
        "bands": bands,
        "input": {
            "shape": [-1, len(bands), size, size],
            "dim_order": ["batch", "bands", "height", "width"],
            "data_type": "float32",
        },
        "description": description,
    }


def tabular_input(name: str, features: list[str], description: str) -> dict[str, Any]:
    """Build an ``mlm:input`` entry for per-pixel tabular feature models."""
    return {
        "name": name,
        "bands": features,
        "input": {
            "shape": [-1, len(features)],
            "dim_order": ["batch", "bands"],
            "data_type": "float32",
        },
        "description": description,
    }


def regression_output(
    name: str,
    description: str,
    *,
    spatial_size: int | None = None,
) -> dict[str, Any]:
    """Build an ``mlm:output`` entry for regression models."""
    if spatial_size is not None:
        result = {
            "shape": [-1, 1, spatial_size, spatial_size],
            "dim_order": ["batch", "channel", "height", "width"],
            "data_type": "float32",
        }
    else:
        result = {
            "shape": [-1],
            "dim_order": ["batch"],
            "data_type": "float32",
        }
    return {
        "name": name,
        "tasks": ["regression"],
        "result": result,
        "description": description,
    }


def classification_output(name: str, classes: list[dict[str, Any]]) -> dict[str, Any]:
    """Build an ``mlm:output`` entry for semantic-segmentation class predictions."""
    return {
        "name": name,
        "tasks": ["semantic-segmentation"],
        "result": {
            "shape": [-1],
            "dim_order": ["batch"],
            "data_type": "uint8",
        },
        "classification:classes": classes,
    }


def build_model_item(
    *,
    id: str,
    title: str,
    description: str,
    item_datetime: datetime,
    geometry: dict[str, Any],
    bbox: list[float],
    product: str,
    version: str,
    license: str,
    license_link: Link,
    keywords: list[str],
    providers: list[dict[str, Any]],
    mlm: dict[str, Any],
    processing_software: dict[str, str],
    processing_lineage: str,
    asset: Asset,
    repo_url: str,
    output_collection_id: str,
    derived_from_collections: list[str] | None = None,
    external_derived_from: list[tuple[str, str]] | None = None,
    extra_assets: dict[str, Asset] | None = None,
    deprecated: bool = False,
) -> Item:
    """Create a validated STAC ML Model Item belonging to ``dep_ml_models``."""
    properties: dict[str, Any] = {
        "title": title,
        "description": description,
        "license": license,
        "keywords": keywords,
        "providers": providers,
        "dep:product": product,
        "version": version,
        "deprecated": deprecated,
        **mlm,
        "processing:software": processing_software,
        "processing:lineage": processing_lineage,
    }

    item = Item(
        id=id,
        geometry=geometry,
        bbox=bbox,
        datetime=item_datetime,
        properties=properties,
        collection=MODEL_COLLECTION_ID,
        stac_extensions=list(BASE_MODEL_EXTENSIONS),
    )

    item.add_asset("model", asset)
    for key, extra_asset in (extra_assets or {}).items():
        item.add_asset(key, extra_asset)

    item.add_link(
        Link(
            rel="collection",
            target=f"{PRODUCTION_COLLECTIONS_URL}/{MODEL_COLLECTION_ID}",
            media_type="application/json",
        )
    )
    item.add_link(license_link)
    item.add_link(Link(rel="about", target=repo_url, title="Model inference repository"))
    item.add_link(
        Link(
            rel="related",
            target=f"{PRODUCTION_COLLECTIONS_URL}/{output_collection_id}",
            media_type="application/json",
            title=f"Output STAC collection ({output_collection_id})",
        )
    )
    for col_id in derived_from_collections or []:
        item.add_link(
            Link(
                rel="derived_from",
                target=f"{PRODUCTION_COLLECTIONS_URL}/{col_id}",
                media_type="application/json",
                title=f"Input STAC collection ({col_id})",
            )
        )
    for url, link_title in external_derived_from or []:
        item.add_link(
            Link(
                rel="derived_from",
                target=url,
                media_type="application/json",
                title=link_title,
            )
        )

    return item
