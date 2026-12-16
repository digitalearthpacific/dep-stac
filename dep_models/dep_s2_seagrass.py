from datetime import datetime, timezone

from pystac import Asset

from dep_models.utils import (
    DEP_PROVIDER_PRODUCER_HOST,
    ODP_BUCKET_URL,
    PACIFIC_BBOX,
    PACIFIC_GEOMETRY,
    create_model_item,
)

SEAGRASS_FEATURES = sorted(
    [
        "coastal",
        "rededge2",
        "green",
        "nir08",
        "rededge3",
        "swir22",
        "swir16",
        "blue",
        "red",
        "nir",
        "rededge1",
        "nir09",
        "smad",
        "emad",
        "bcmad",
        "mndwi",
        "ndti",
        "cai",
        "ndvi",
        "evi",
        "savi",
        "ndwi",
        "b_g",
        "b_r",
        "mci",
        "ndci",
        "ln_bg",
        "contrast",
        "homogeneity",
        "energy",
        "ASM",
        "correlation",
        "mean",
        "entropy",
    ]
)

dep_s2_seagrass_2025_09_11 = create_model_item(
    id="dep_s2_seagrass_2025-09-11",
    title="DEP Seagrass Extent Random Forest (2025-09-11)",
    description=(
        "scikit-learn RandomForestClassifier model (20250911-nickalex.model) used by "
        "dep-seagrass to classify 10 coastal benthic and land-cover classes (with class 4 "
        "representing seagrass) at 10 m resolution across the Pacific from annual "
        "Sentinel-2 GeoMAD bands, MAD bands, spectral indices, and 7x7 GLCM blue-band "
        "texture features."
    ),
    item_datetime=datetime(2025, 9, 11, 11, 49, 52, tzinfo=timezone.utc),
    geometry=PACIFIC_GEOMETRY,
    bbox=PACIFIC_BBOX,
    product="dep_s2_seagrass",
    version="2025-09-11",
    license="CC-BY-4.0",
    keywords=["seagrass", "marine habitat", "Random Forest", "scikit-learn", "Sentinel-2"],
    providers=[DEP_PROVIDER_PRODUCER_HOST],
    bands=[{"name": name} for name in SEAGRASS_FEATURES],
    mlm_name="DEP Seagrass Extent Random Forest",
    mlm_architecture="RandomForestClassifier",
    mlm_tasks=["semantic-segmentation"],
    mlm_framework="scikit-learn",
    mlm_framework_version="1.7.0",
    mlm_pretrained=False,
    mlm_accelerator="amd64",
    mlm_accelerator_constrained=False,
    mlm_accelerator_summary="CPU inference (scikit-learn RandomForestClassifier)",
    mlm_input=[
        {
            "name": "Sentinel-2 GeoMAD bands, indices, and GLCM texture",
            "bands": SEAGRASS_FEATURES,
            "input": {
                "shape": [-1, len(SEAGRASS_FEATURES)],
                "dim_order": ["batch", "bands"],
                "data_type": "float32",
            },
            "description": (
                "Per-pixel annual dep_s2_geomad bands (scaled by 0.0001 and clipped to "
                "[0, 1], except unscaled smad/emad/bcmad), 12 spectral indices, and 7 "
                "GLCM texture features on the blue band, sorted alphabetically."
            ),
        }
    ],
    mlm_output=[
        {
            "name": "Coastal habitat classification",
            "tasks": ["semantic-segmentation"],
            "result": {
                "shape": [-1],
                "dim_order": ["batch"],
                "data_type": "uint8",
            },
            "classification:classes": [
                {"value": 1, "name": "sediment", "description": "Sediment"},
                {"value": 2, "name": "sand", "description": "Sand"},
                {"value": 3, "name": "rubble", "description": "Coral rubble"},
                {"value": 4, "name": "seagrass", "description": "Seagrass"},
                {"value": 5, "name": "algae", "description": "Algae / macroalgae"},
                {"value": 6, "name": "coral", "description": "Coral"},
                {"value": 7, "name": "rock", "description": "Rock / hard substrate"},
                {"value": 8, "name": "deeps", "description": "Deep water"},
                {"value": 9, "name": "mangrove", "description": "Mangrove"},
                {"value": 10, "name": "land", "description": "Land"},
            ],
        }
    ],
    processing_software={"dep-seagrass": "0.2.0", "scikit-learn": "1.7.0"},
    processing_lineage=(
        "Trained with scikit-learn RandomForestClassifier (500 trees, seagrass class "
        "weight 3x) in dep-seagrass on Pacific coastal habitat field points sampled from "
        "annual dep_s2_geomad imagery."
    ),
    model_asset=Asset(
        href=f"{ODP_BUCKET_URL}/dep_s2_seagrass/models/20250911-nickalex.model.zip",
        title="Model archive (20250911-nickalex.model)",
        media_type="application/zip",
        roles=["mlm:model"],
        extra_fields={
            "mlm:artifact_type": "joblib.dump",
            "file:size": 34136330,
            "file:checksum": "1220307bc3ba617e1b6ccf82b11bda9d319a067c94ab62121bb14e0087943799be78",
        },
    ),
    repo_url="https://github.com/digitalearthpacific/dep-seagrass",
    output_collection_id="dep_s2_seagrass",
    derived_from_collections=["dep_s2_geomad"],
)
