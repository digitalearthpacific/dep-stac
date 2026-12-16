#!/usr/bin/env python3

import copy
from pathlib import Path

import typer

from dep_collections.dep_ls_fc import dep_ls_fc
from dep_collections.dep_ls_fc_summary_annual import dep_ls_fc_summary_annual
from dep_collections.dep_ls_coastlines import dep_ls_coastlines
from dep_collections.dep_ls_geomad import dep_ls_geomad
from dep_collections.dep_ls_wofl import dep_ls_wofl
from dep_collections.dep_ls_wofs_summary_alltime import dep_ls_wofs_summary_alltime
from dep_collections.dep_ls_wofs_summary_annual import dep_ls_wofs_summary_annual
from dep_collections.dep_ml_models import dep_ml_models
from dep_collections.dep_s1_geomad import dep_s1_geomad
from dep_collections.dep_s2_agc import dep_s2_agc
from dep_collections.dep_s2_ammi import dep_s2_ammi
from dep_collections.dep_s2_geomad import dep_s2_geomad
from dep_collections.dep_s2_mangroves import dep_s2_mangroves
from dep_collections.dep_s2_ocm import dep_s2_ocm
from dep_collections.dep_s2_sdb import dep_s2_sdb
from dep_collections.dep_s2_seagrass import dep_s2_seagrass
from dep_collections.dep_s2_vegheight import dep_s2_vegheight
from dep_collections.dep_s2ls_intertidal import dep_s2ls_intertidal
from dep_collections.dep_s2s1_mrd import dep_s2s1_mrd

STAGING_URL = "https://stac.staging.digitalearthpacific.io"
PRODUCTION_URL = "https://stac.digitalearthpacific.org"
PROD_FOLDER = "collections/production"
STAGING_FOLDER = "collections/staging"

PRODUCTION_COLLECTIONS = (
    dep_ls_wofs_summary_annual,
    dep_ls_wofs_summary_alltime,
    dep_ls_wofl,
    dep_ls_geomad,
    dep_ls_fc,
    dep_ls_fc_summary_annual,
    dep_s1_geomad,
    dep_s2_agc,
    dep_s2_ammi,
    dep_s2_geomad,
    dep_s2_mangroves,
    dep_s2_seagrass,
    dep_s2_sdb,
    dep_s2_vegheight,
    dep_s2s1_mrd,
    dep_s2ls_intertidal,
    dep_ls_coastlines,
    dep_ml_models,
)

STAGING_COLLECTIONS = (
    dep_ls_wofs_summary_annual,
    dep_ls_wofs_summary_alltime,
    dep_ls_wofl,
    dep_ls_geomad,
    dep_ls_fc,
    dep_ls_fc_summary_annual,
    dep_s1_geomad,
    dep_s2_agc,
    dep_s2_ammi,
    dep_s2_geomad,
    dep_s2_mangroves,
    dep_s2_seagrass,
    dep_s2_sdb,
    dep_s2_vegheight,
    dep_s2s1_mrd,
    dep_s2ls_intertidal,
    dep_s2_ocm,
    dep_ls_coastlines,
    dep_ml_models,
)


app = typer.Typer()


@app.command()
def render_collections(
    env: str = typer.Option(
        "staging", help="Environment to use: staging or production"
    ),
):
    """Renders the STAC collection JSON files (from Pystac Collections) for the specified environment (staging or production) and saves them to the appropriate local environment folder."""
    is_prod = env == "production"

    if is_prod:
        base_url = PRODUCTION_URL
        all_collections = PRODUCTION_COLLECTIONS
    elif env == "staging":
        base_url = STAGING_URL
        all_collections = STAGING_COLLECTIONS
    else:
        raise ValueError("Invalid environment. Choose 'staging' or 'production'.")

    out_dir = Path(PROD_FOLDER) if is_prod else Path(STAGING_FOLDER)

    for collection in all_collections:
        collection = copy.deepcopy(collection)
        if not is_prod:
            prod_prefix = f"{PRODUCTION_URL}/collections/"
            staging_prefix = f"{STAGING_URL}/collections/"
            for link in collection.links:
                if isinstance(link.target, str) and link.target.startswith(prod_prefix):
                    link.target = link.target.replace(prod_prefix, staging_prefix, 1)
        if is_prod:
            # Drop staging-only collection assets (e.g. dep-public-staging GeoParquet mirrors)
            for key in [
                k
                for k, asset in collection.assets.items()
                if "dep-public-staging" in (asset.href or "")
            ]:
                collection.assets.pop(key)
        collection_url = f"{base_url}/collections/{collection.id}"
        collection.validate()
        collection.set_self_href(collection_url)

        print(f"Writing {collection.id} to {out_dir}")
        _ = collection.save_object(dest_href=out_dir / f"{collection.id}.json")


if __name__ == "__main__":
    app()
