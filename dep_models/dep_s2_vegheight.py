from datetime import datetime, timezone

from pystac import Link

from dep_models.utils import (
    DEP_PROVIDER_PROCESSOR_HOST,
    GEONEON_PROVIDER,
    PACIFIC_BBOX,
    PACIFIC_GEOMETRY,
    build_model_item,
    model_asset,
    patch_input,
    regression_output,
)

RGB_BANDS = [
    {"name": "red", "common_name": "red"},
    {"name": "green", "common_name": "green"},
    {"name": "blue", "common_name": "blue"},
]

dep_s2_vegheight_2025_12_16 = build_model_item(
    id="dep_s2_vegheight_2025-12-16",
    title="DEP Vegetation Height Model (v2)",
    description=(
        "Traced PyTorch ConvNeXt V2 Large canopy height regression package "
        "(dep-veg-model-v2.zip: model_height10m.pth, reference standardization stats "
        "traindata_hist_quantile_mean_std.pkl, and Pacific GADM/OSM land masks) used by "
        "dep-veg to estimate quarterly 10 m vegetation height across the Pacific.\n\n"
        "License:\n"
        "Geoneon AI Licence Agreement (FINAL_Geoneon-SPC-AI-Licence-Agreement_20250831.pdf):\n"
        "Geoneon Pty Ltd retains full ownership and Intellectual Property Rights over the "
        "AI Software (model architecture, code, and trained weights). Licensed for "
        "non-commercial use only to The Pacific Community (SPC) and its authorised "
        "personnel for use within Digital Earth Pacific. The AI Software may not be "
        "modified, redistributed, sublicensed, disclosed to third parties, or used for "
        "commercial purposes without Geoneon's prior written consent. AI Outputs generated "
        "using the software may be released under CC BY 4.0 with appropriate attribution "
        "to Geoneon (enquiries: legal@geoneon.com)."
    ),
    item_datetime=datetime(2025, 12, 16, 13, 36, 18, tzinfo=timezone.utc),
    geometry=PACIFIC_GEOMETRY,
    bbox=PACIFIC_BBOX,
    product="dep_s2_vegheight",
    version="v2",
    license="other",
    license_link=Link(
        rel="license",
        target="https://www.geoneon.com",
        title=(
            "Geoneon AI Licence Agreement "
            "(embedded FINAL_Geoneon-SPC-AI-Licence-Agreement_20250831.pdf; legal@geoneon.com)"
        ),
    ),
    keywords=["vegetation height", "canopy height", "PyTorch", "ConvNeXt V2", "Sentinel-2"],
    providers=[GEONEON_PROVIDER, DEP_PROVIDER_PROCESSOR_HOST],
    mlm={
        "mlm:name": "Geoneon AI Vegetation Model Canopy Height v2",
        "mlm:architecture": "ConvNeXt V2 Large (convnextv2_large.fcmae_ft_in22k_in1k_384)",
        "mlm:tasks": ["regression"],
        "mlm:framework": "PyTorch",
        "mlm:framework_version": "2.8.0",
        "mlm:pretrained": True,
        "mlm:accelerator": "cuda",
        "mlm:accelerator_constrained": True,
        "mlm:accelerator_summary": "NVIDIA GPU with CUDA required",
        "mlm:input": [
            patch_input(
                "Sentinel-2 Global Mosaic RGB patch",
                ["red", "green", "blue"],
                512,
                "Copernicus sentinel-2-global-mosaics B04/B03/B02 masked to Pacific land, "
                "quantile-clipped [0.001, 0.99] to uint8, standardized to training reference "
                "mean/std, then ToTensor and ImageNet-normalized.",
            )
        ],
        "mlm:output": [
            regression_output(
                "Canopy height",
                "Normalized 10 m vegetation canopy height in metres; post-processed as "
                "clamp(out * 60, min=1) - 1.",
                spatial_size=512,
            )
        ],
    },
    processing_software={"dep-veg": "1.0.2-alpha", "PyTorch": "2.8.0"},
    processing_lineage=(
        "Geoneon AI Vegetation Model TorchScript weights packaged as dep-veg-model-v2.zip "
        "with training standardization statistics and combined GADM/OSM Pacific land "
        "polygons for dep-veg."
    ),
    asset=model_asset(
        "dep_s2_vegheight/models/dep-veg-model-v2.zip",
        title="Model archive (model_height10m.pth, standardization stats, Pacific land masks, licence PDF)",
        artifact_type="torch.jit.save",
        size=1796342467,
        checksum="1220aa782b7b188801cea564e503f166e657480e9d11f3e523c2d6197ebbb87e0677",
        bands=RGB_BANDS,
    ),
    repo_url="https://github.com/digitalearthpacific/dep-veg",
    output_collection_id="dep_s2_vegheight",
    external_derived_from=[
        (
            "https://stac.dataspace.copernicus.eu/v1/collections/sentinel-2-global-mosaics",
            "Input STAC collection (sentinel-2-global-mosaics)",
        )
    ],
)
