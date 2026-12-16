"""Shared helpers and constants for Digital Earth Pacific ML model STAC Items."""

from datetime import datetime
from typing import Any

from pystac import Asset, Item, Link

from dep_collections.utils import (
    FILE_EXTENSION,
    MLM_EXTENSION,
    PROCESSING_EXTENSION,
    VERSION_EXTENSION,
)

ODP_BUCKET_URL = "https://dep-public-data.s3.us-west-2.amazonaws.com"
MODEL_COLLECTION_ID = "dep_ml_models"
PRODUCTION_COLLECTIONS_URL = "https://stac.digitalearthpacific.org/collections"

BASE_MODEL_EXTENSIONS = [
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


def create_model_item(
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
    keywords: list[str],
    providers: list[dict[str, Any]],
    bands: list[dict[str, Any]],
    mlm_name: str,
    mlm_architecture: str,
    mlm_tasks: list[str],
    mlm_framework: str,
    mlm_pretrained: bool,
    mlm_accelerator: str | None,
    mlm_accelerator_constrained: bool,
    mlm_accelerator_summary: str,
    mlm_input: list[dict[str, Any]],
    mlm_output: list[dict[str, Any]],
    processing_software: dict[str, str],
    processing_lineage: str,
    model_asset: Asset,
    repo_url: str,
    output_collection_id: str,
    mlm_framework_version: str | None = None,
    derived_from_collections: list[str] | None = None,
    external_derived_from_urls: list[tuple[str, str]] | None = None,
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
        "bands": bands,
        "mlm:name": mlm_name,
        "mlm:architecture": mlm_architecture,
        "mlm:tasks": mlm_tasks,
        "mlm:framework": mlm_framework,
        "mlm:pretrained": mlm_pretrained,
        "mlm:accelerator": mlm_accelerator,
        "mlm:accelerator_constrained": mlm_accelerator_constrained,
        "mlm:accelerator_summary": mlm_accelerator_summary,
        "mlm:input": mlm_input,
        "mlm:output": mlm_output,
        "processing:software": processing_software,
        "processing:lineage": processing_lineage,
    }
    if mlm_framework_version is not None:
        properties["mlm:framework_version"] = mlm_framework_version

    item = Item(
        id=id,
        geometry=geometry,
        bbox=bbox,
        datetime=item_datetime,
        properties=properties,
        collection=MODEL_COLLECTION_ID,
        stac_extensions=list(BASE_MODEL_EXTENSIONS),
    )

    if bands:
        model_asset.extra_fields.setdefault("bands", bands)

    item.add_asset("model", model_asset)
    if extra_assets:
        for key, asset in extra_assets.items():
            item.add_asset(key, asset)

    item.add_link(
        Link(
            rel="collection",
            target=f"{PRODUCTION_COLLECTIONS_URL}/{MODEL_COLLECTION_ID}",
            media_type="application/json",
        )
    )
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
    for url, link_title in external_derived_from_urls or []:
        item.add_link(
            Link(
                rel="derived_from",
                target=url,
                media_type="application/json",
                title=link_title,
            )
        )

    return item
