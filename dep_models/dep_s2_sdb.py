from datetime import datetime, timezone

from pystac import Asset

from dep_models.utils import (
    DEP_PROVIDER_PRODUCER_HOST,
    ODP_BUCKET_URL,
    PACIFIC_BBOX,
    PACIFIC_GEOMETRY,
    create_model_item,
)

SDB_FEATURES = [
    "nir",
    "red",
    "blue",
    "green",
    "swir16",
    "swir22",
    "coastal",
    "ndwi",
    "mndwi",
    "ndti",
    "stumpf",
    "bg",
    "ln_bg",
]

dep_s2_sdb_2025_06_13 = create_model_item(
    id="dep_s2_sdb_2025-06-13",
    title="DEP Satellite-Derived Bathymetry Random Forest (2025-06-13)",
    description=(
        "scikit-learn RandomForestRegressor model (2025_06_13_rf.joblib) used by dep-sdb "
        "to estimate optically shallow seabed depth/elevation (down to -30 m) across the "
        "Pacific region from cloud-masked Sentinel-2 L2A bands and spectral indices "
        "(test split R² = 0.941, MSE = 4.798, MAE = 1.466 m)."
    ),
    item_datetime=datetime(2025, 6, 13, 11, 36, 17, tzinfo=timezone.utc),
    geometry=PACIFIC_GEOMETRY,
    bbox=PACIFIC_BBOX,
    product="dep_s2_sdb",
    version="2025-06-13",
    license="CC-BY-4.0",
    keywords=["bathymetry", "shallow water", "Random Forest", "scikit-learn", "Sentinel-2"],
    providers=[DEP_PROVIDER_PRODUCER_HOST],
    bands=[{"name": name} for name in SDB_FEATURES],
    mlm_name="DEP Satellite-Derived Bathymetry Random Forest",
    mlm_architecture="RandomForestRegressor",
    mlm_tasks=["regression"],
    mlm_framework="scikit-learn",
    mlm_framework_version="1.7.0",
    mlm_pretrained=False,
    mlm_accelerator="amd64",
    mlm_accelerator_constrained=False,
    mlm_accelerator_summary="CPU inference (scikit-learn RandomForestRegressor)",
    mlm_input=[
        {
            "name": "Sentinel-2 L2A spectral bands and indices",
            "bands": SDB_FEATURES,
            "input": {
                "shape": [-1, len(SDB_FEATURES)],
                "dim_order": ["batch", "bands"],
                "data_type": "float32",
            },
            "description": (
                "Per-pixel Sentinel-2 L2A reflectance bands (unscaled uint16) and spectral "
                "indices derived from 0.0001-scaled reflectance clipped to [0, 1], masked "
                "for clouds, land, and deep water."
            ),
        }
    ],
    mlm_output=[
        {
            "name": "Seabed elevation",
            "tasks": ["regression"],
            "result": {
                "shape": [-1],
                "dim_order": ["batch"],
                "data_type": "float32",
            },
            "description": (
                "Predicted shallow-water seabed elevation in metres (trained to -30 m "
                "limit), subsequently tide-corrected with FES2022 and aggregated across "
                "observations."
            ),
        }
    ],
    processing_software={"dep-sdb": "0.1.0", "scikit-learn": "1.7.0"},
    processing_lineage=(
        "Trained with scikit-learn RandomForestRegressor in dep-sdb on Pacific "
        "shallow-water bathymetry training points (depth limit -30 m, land masked, "
        "residual outlier filter < 3 m; held-out R2=0.941, MSE=4.798, MAE=1.466 m)."
    ),
    model_asset=Asset(
        href=f"{ODP_BUCKET_URL}/dep_s2_sdb/models/2025_06_13_rf.zip",
        title="Model archive (models/2025_06_13_rf.joblib and metrics summary)",
        media_type="application/zip",
        roles=["mlm:model"],
        extra_fields={
            "mlm:artifact_type": "joblib.dump",
            "file:size": 664423178,
            "file:checksum": "1220a367b602aec70378748ccb2675c1628720ea8c16355fa338d262abb46c9f3cb6",
        },
    ),
    repo_url="https://github.com/digitalearthpacific/dep-sdb",
    output_collection_id="dep_s2_sdb",
    external_derived_from_urls=[
        (
            "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a",
            "Input STAC collection (sentinel-2-l2a)",
        )
    ],
)
