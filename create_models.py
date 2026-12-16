#!/usr/bin/env python3

from pathlib import Path

from pystac import Link
import typer

from create_collections import PRODUCTION_URL, STAGING_URL
from dep_models.dep_s2_agc import dep_s2_agc_2024_12_31
from dep_models.dep_s2_sdb import dep_s2_sdb_2025_06_13
from dep_models.dep_s2_seagrass import dep_s2_seagrass_2025_09_11
from dep_models.dep_s2_vegheight import dep_s2_vegheight_2025_12_16
from dep_models.dep_s2s1_mrd import dep_s2s1_mrd_2026_11_11
from dep_models.utils import MODEL_COLLECTION_ID, PRODUCTION_COLLECTIONS_URL

PROD_FOLDER = "models/production"
STAGING_FOLDER = "models/staging"

ALL_MODELS = (
    dep_s2_agc_2024_12_31,
    dep_s2_sdb_2025_06_13,
    dep_s2_seagrass_2025_09_11,
    dep_s2_vegheight_2025_12_16,
    dep_s2s1_mrd_2026_11_11,
)

PRODUCTION_MODELS = ALL_MODELS
STAGING_MODELS = ALL_MODELS

app = typer.Typer()


@app.command()
def render_models(
    env: str = typer.Option(
        "staging", help="Environment to use: staging or production"
    ),
):
    """Render STAC ML Model Item JSON files for staging or production."""
    if env == "production":
        base_url = PRODUCTION_URL
        all_models = PRODUCTION_MODELS
        out_dir = Path(PROD_FOLDER)
    elif env == "staging":
        base_url = STAGING_URL
        all_models = STAGING_MODELS
        out_dir = Path(STAGING_FOLDER)
    else:
        raise ValueError("Invalid environment. Choose 'staging' or 'production'.")

    out_dir.mkdir(parents=True, exist_ok=True)
    collection_url = f"{base_url}/collections/{MODEL_COLLECTION_ID}"

    for model_item in all_models:
        item = model_item.clone()
        item.collection_id = MODEL_COLLECTION_ID

        if env == "staging":
            target_prefix = f"{base_url}/collections"
            for link in item.links:
                if isinstance(link.target, str) and link.target.startswith(
                    PRODUCTION_COLLECTIONS_URL
                ):
                    link.target = link.target.replace(
                        PRODUCTION_COLLECTIONS_URL, target_prefix, 1
                    )

        item.remove_links("collection")
        item.remove_links("parent")
        item.remove_links("root")
        item.add_link(
            Link(
                rel="collection",
                target=collection_url,
                media_type="application/json",
            )
        )
        item.add_link(
            Link(
                rel="parent",
                target=collection_url,
                media_type="application/json",
            )
        )
        item.add_link(
            Link(
                rel="root",
                target=base_url,
                media_type="application/json",
            )
        )

        item.set_self_href(f"{collection_url}/items/{item.id}")
        item.validate()

        print(f"Writing {item.id} to {out_dir}")
        item.save_object(dest_href=out_dir / f"{item.id}.json")


if __name__ == "__main__":
    app()
