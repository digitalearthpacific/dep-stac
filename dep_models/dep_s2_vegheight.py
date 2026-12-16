from datetime import datetime, timezone

from pystac import Asset

from dep_models.utils import (
    DEP_PROVIDER_PROCESSOR_HOST,
    GEONEON_PROVIDER,
    ODP_BUCKET_URL,
    PACIFIC_BBOX,
    PACIFIC_GEOMETRY,
    create_model_item,
)

dep_s2_vegheight_2025_12_16 = create_model_item(
    id="dep_s2_vegheight_2025-12-16",
    title="DEP Vegetation Height Model (v2)",
    description=(
        "Traced PyTorch ConvNeXt V2 Large canopy height regression package "
        "(dep-veg-model-v2.zip: model_height10m.pth, reference standardization stats "
        "traindata_hist_quantile_mean_std.pkl, and Pacific GADM/OSM land masks) used by "
        "dep-veg to estimate quarterly 10 m vegetation height across the Pacific.\n\n"
        "License terms (embedded FINAL_Geoneon-SPC-AI-Licence-Agreement_20250831.pdf): "
        "Geoneon Pty Ltd retains full ownership and IP rights over the model architecture, "
        "code, and trained weights. Licensed for non-commercial use only to SPC within "
        "Digital Earth Pacific; may not be modified, redistributed, sublicensed, or used "
        "for commercial purposes without Geoneon's prior written consent (derived raster "
        "outputs may be released under CC-BY-4.0 with attribution to Geoneon)."
    ),
    item_datetime=datetime(2025, 12, 16, 13, 36, 18, tzinfo=timezone.utc),
    geometry=PACIFIC_GEOMETRY,
    bbox=PACIFIC_BBOX,
    product="dep_s2_vegheight",
    version="v2",
    license="proprietary",
    keywords=["vegetation height", "canopy height", "PyTorch", "ConvNeXt V2", "Sentinel-2"],
    providers=[GEONEON_PROVIDER, DEP_PROVIDER_PROCESSOR_HOST],
    bands=[
        {"name": "red", "common_name": "red"},
        {"name": "green", "common_name": "green"},
        {"name": "blue", "common_name": "blue"},
    ],
    mlm_name="Geoneon AI Vegetation Model Canopy Height v2",
    mlm_architecture="ConvNeXt V2 Large (convnextv2_large.fcmae_ft_in22k_in1k_384)",
    mlm_tasks=["regression"],
    mlm_framework="PyTorch",
    mlm_framework_version="2.8.0",
    mlm_pretrained=True,
    mlm_accelerator="cuda",
    mlm_accelerator_constrained=True,
    mlm_accelerator_summary="NVIDIA GPU with CUDA required",
    mlm_input=[
        {
            "name": "Sentinel-2 Global Mosaic RGB patch",
            "bands": ["red", "green", "blue"],
            "input": {
                "shape": [-1, 3, 512, 512],
                "dim_order": ["batch", "bands", "height", "width"],
                "data_type": "float32",
            },
            "description": (
                "Copernicus sentinel-2-global-mosaics B04/B03/B02 masked to Pacific land, "
                "quantile-clipped [0.001, 0.99] to uint8, standardized to training reference "
                "mean/std, then ToTensor and ImageNet-normalized."
            ),
        }
    ],
    mlm_output=[
        {
            "name": "Canopy height",
            "tasks": ["regression"],
            "result": {
                "shape": [-1, 1, 512, 512],
                "dim_order": ["batch", "channel", "height", "width"],
                "data_type": "float32",
            },
            "description": (
                "Normalized 10 m vegetation canopy height in metres; post-processed as "
                "clamp(out * 60, min=1) - 1."
            ),
        }
    ],
    processing_software={"dep-veg": "1.0.2-alpha", "PyTorch": "2.8.0"},
    processing_lineage=(
        "Geoneon AI Vegetation Model TorchScript weights packaged as dep-veg-model-v2.zip "
        "with training standardization statistics and combined GADM/OSM Pacific land "
        "polygons for dep-veg."
    ),
    model_asset=Asset(
        href=f"{ODP_BUCKET_URL}/dep_s2_vegheight/models/dep-veg-model-v2.zip",
        title="Model archive (model_height10m.pth, standardization stats, Pacific land masks, licence PDF)",
        media_type="application/zip",
        roles=["mlm:model"],
        extra_fields={
            "mlm:artifact_type": "torch.jit.save",
            "file:size": 1796342467,
            "file:checksum": "1220aa782b7b188801cea564e503f166e657480e9d11f3e523c2d6197ebbb87e0677",
        },
    ),
    repo_url="https://github.com/digitalearthpacific/dep-veg",
    output_collection_id="dep_s2_vegheight",
    external_derived_from_urls=[
        (
            "https://stac.dataspace.copernicus.eu/v1/collections/sentinel-2-global-mosaics",
            "Input STAC collection (sentinel-2-global-mosaics)",
        )
    ],
)
