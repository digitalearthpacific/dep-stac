from datetime import datetime, timezone

from pystac import Asset

from dep_models.utils import (
    DEP_PROVIDER_PRODUCER_HOST,
    FIJI_BBOX,
    FIJI_GEOMETRY,
    ODP_BUCKET_URL,
    create_model_item,
)

MRD_FEATURES = [
    "blue",
    "green",
    "red",
    "rededge1",
    "rededge2",
    "rededge3",
    "nir",
    "swir16",
    "swir22",
    "emad",
    "bcmad",
    "smad",
    "ndvi",
    "ndwi",
    "mndwi",
    "bsi",
    "evi",
    "savi",
    "ndmi",
    "ndre",
    "ndre21",
    "mean_vv",
    "mean_vh",
    "mean_vv_vh",
    "elevation",
    "slope",
    "northness",
    "eastness",
]

dep_s2s1_mrd_2026_11_11 = create_model_item(
    id="dep_s2s1_mrd_2026-11-11",
    title="DEP Fiji Mineral Resource Detection Land Cover Random Forest (0.0.2)",
    description=(
        "scikit-learn RandomForestClassifier model (0-0-2/model.joblib) used by "
        "dep-ml-products to classify annual 10 m land cover across Fiji into 8 classes "
        "(including quarries) from Sentinel-2 GeoMAD, Sentinel-1 GeoMAD, spectral "
        "indices, and Copernicus DEM GLO-30 terrain features (OOB score = 0.764)."
    ),
    item_datetime=datetime(2026, 11, 11, 5, 6, 47, tzinfo=timezone.utc),
    geometry=FIJI_GEOMETRY,
    bbox=FIJI_BBOX,
    product="dep_s2s1_mrd",
    version="0.0.2",
    license="CC-BY-4.0",
    keywords=[
        "land cover",
        "mineral resources",
        "Fiji",
        "Random Forest",
        "scikit-learn",
        "Sentinel-2",
        "Sentinel-1",
    ],
    providers=[DEP_PROVIDER_PRODUCER_HOST],
    bands=[{"name": name} for name in MRD_FEATURES],
    mlm_name="DEP Fiji Mineral Resource Detection Land Cover Random Forest",
    mlm_architecture="RandomForestClassifier",
    mlm_tasks=["semantic-segmentation"],
    mlm_framework="scikit-learn",
    mlm_framework_version="1.9.1",
    mlm_pretrained=False,
    mlm_accelerator="amd64",
    mlm_accelerator_constrained=False,
    mlm_accelerator_summary="CPU inference (scikit-learn RandomForestClassifier, pinned to scikit-learn 1.9.1)",
    mlm_input=[
        {
            "name": "S2/S1 GeoMAD bands, spectral indices, and Copernicus DEM terrain",
            "bands": MRD_FEATURES,
            "input": {
                "shape": [-1, len(MRD_FEATURES)],
                "dim_order": ["batch", "bands"],
                "data_type": "float32",
            },
            "description": (
                "Per-pixel features from dep_s2_geomad (9 reflectance bands scaled by "
                "0.0001 and clipped to [0, 1], plus unscaled emad/bcmad/smad and 9 "
                "spectral indices), dep_s1_geomad (mean_vv, mean_vh, mean_vv_vh), and "
                "Copernicus DEM GLO-30 terrain (elevation, slope, northness, eastness)."
            ),
        }
    ],
    mlm_output=[
        {
            "name": "Fiji land cover classification",
            "tasks": ["semantic-segmentation"],
            "result": {
                "shape": [-1],
                "dim_order": ["batch"],
                "data_type": "uint8",
            },
            "classification:classes": [
                {"value": 1, "name": "bare_land", "description": "Bare land", "color_hint": "968640"},
                {"value": 2, "name": "forest", "description": "Forest", "color_hint": "064a00"},
                {"value": 3, "name": "crops", "description": "Crops", "color_hint": "ffce33"},
                {"value": 4, "name": "grassland", "description": "Grassland", "color_hint": "d7ffa0"},
                {"value": 5, "name": "settlements", "description": "Settlements", "color_hint": "b3b2ae"},
                {"value": 6, "name": "mangroves", "description": "Mangroves", "color_hint": "07b28d"},
                {"value": 7, "name": "water", "description": "Water", "color_hint": "71a8ff"},
                {"value": 8, "name": "quarry", "description": "Quarry", "color_hint": "b03a2e"},
            ],
        }
    ],
    processing_software={"dep-ml-products": "0.0.2", "scikit-learn": "1.9.1"},
    processing_lineage=(
        "Trained with scikit-learn RandomForestClassifier (500 trees, balanced class "
        "weights, OOB score 0.764) in dep-ml-products v0.0.2 on Fiji labelled land-cover "
        "points sampled from annual Sentinel-2/Sentinel-1 GeoMADs and Copernicus DEM GLO-30."
    ),
    model_asset=Asset(
        href=f"{ODP_BUCKET_URL}/dep_s2s1_mrd/models/0-0-2/model.joblib",
        title="Trained scikit-learn RandomForestClassifier (joblib)",
        media_type="application/octet-stream",
        roles=["mlm:model"],
        extra_fields={
            "mlm:artifact_type": "joblib.dump",
            "file:size": 5114961,
            "file:checksum": "12200e36e79e6b27826d89b4607ec93d6ca443e70f70e8714c5353445b38c0987493",
        },
    ),
    extra_assets={
        "metrics": Asset(
            href=f"{ODP_BUCKET_URL}/dep_s2s1_mrd/models/0-0-2/metrics.json",
            title="Training evaluation metrics",
            media_type="application/json",
            roles=["metadata"],
            extra_fields={
                "file:size": 37,
                "file:checksum": "1220cd160f16965cc519ec8da6d4da15b182322caddc3a6bf82f94f61d3195989599",
            },
        )
    },
    repo_url="https://github.com/digitalearthpacific/dep-ml-products",
    output_collection_id="dep_s2s1_mrd",
    derived_from_collections=["dep_s2_geomad", "dep_s1_geomad"],
    external_derived_from_urls=[
        (
            "https://planetarycomputer.microsoft.com/api/stac/v1/collections/cop-dem-glo-30",
            "Input STAC collection (cop-dem-glo-30)",
        )
    ],
)
