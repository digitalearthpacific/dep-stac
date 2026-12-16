from datetime import datetime, timezone

from pystac import Link

from dep_models.utils import (
    CC_BY_4_0_URL,
    DEP_PROVIDER_PRODUCER_HOST,
    PACIFIC_BBOX,
    PACIFIC_GEOMETRY,
    build_model_item,
    classification_output,
    model_asset,
    tabular_input,
)

SEAGRASS_FEATURES = sorted([
    "coastal", "rededge2", "green", "nir08", "rededge3", "swir22",
    "swir16", "blue", "red", "nir", "rededge1", "nir09",
    "smad", "emad", "bcmad",
    "mndwi", "ndti", "cai", "ndvi", "evi", "savi", "ndwi", "b_g", "b_r", "mci", "ndci", "ln_bg",
    "contrast", "homogeneity", "energy", "ASM", "correlation", "mean", "entropy",
])

SEAGRASS_CLASSES = [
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
]

dep_s2_seagrass_2025_09_11 = build_model_item(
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
    license_link=Link(
        rel="license",
        target=CC_BY_4_0_URL,
        media_type="text/html",
        title="Creative Commons Attribution 4.0 International",
    ),
    keywords=["seagrass", "marine habitat", "Random Forest", "scikit-learn", "Sentinel-2"],
    providers=[DEP_PROVIDER_PRODUCER_HOST],
    mlm={
        "mlm:name": "DEP Seagrass Extent Random Forest",
        "mlm:architecture": "RandomForestClassifier",
        "mlm:tasks": ["semantic-segmentation"],
        "mlm:framework": "scikit-learn",
        "mlm:framework_version": "1.7.0",
        "mlm:pretrained": False,
        "mlm:accelerator": "amd64",
        "mlm:accelerator_constrained": False,
        "mlm:accelerator_summary": "CPU inference (scikit-learn RandomForestClassifier)",
        "mlm:input": [
            tabular_input(
                "Sentinel-2 GeoMAD bands, indices, and GLCM texture",
                SEAGRASS_FEATURES,
                "Per-pixel annual dep_s2_geomad bands (scaled by 0.0001 and clipped to "
                "[0, 1], except unscaled smad/emad/bcmad), 12 spectral indices, and 7 "
                "GLCM texture features on the blue band, sorted alphabetically.",
            )
        ],
        "mlm:output": [
            classification_output("Coastal habitat classification", SEAGRASS_CLASSES)
        ],
    },
    processing_software={"dep-seagrass": "0.2.0", "scikit-learn": "1.7.0"},
    processing_lineage=(
        "Trained with scikit-learn RandomForestClassifier (500 trees, seagrass class "
        "weight 3x) in dep-seagrass on Pacific coastal habitat field points sampled from "
        "annual dep_s2_geomad imagery."
    ),
    asset=model_asset(
        "dep_s2_seagrass/models/20250911-nickalex.model.zip",
        title="Model archive (20250911-nickalex.model)",
        artifact_type="joblib.dump",
        size=34136330,
        checksum="1220307bc3ba617e1b6ccf82b11bda9d319a067c94ab62121bb14e0087943799be78",
        bands=[{"name": name} for name in SEAGRASS_FEATURES],
    ),
    repo_url="https://github.com/digitalearthpacific/dep-seagrass",
    output_collection_id="dep_s2_seagrass",
    derived_from_collections=["dep_s2_geomad"],
)
