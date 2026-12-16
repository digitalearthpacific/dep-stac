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

dep_s2_agc_2024_12_31 = create_model_item(
    id="dep_s2_agc_2024-12-31",
    title="DEP Aboveground Carbon Height Model (24123113h21)",
    description=(
        "Traced PyTorch ConvNeXt V2 Large canopy height regression model "
        "(Delta1_model_traced.pth and training_config.cfg) used by dep-agc to estimate "
        "10 m vegetation height from annual Sentinel-2 GeoMAD RGB imagery across the Pacific "
        "before conversion to living aboveground carbon density (t C/ha).\n\n"
        "License terms (embedded LICENSE.txt): Geoneon Pty Ltd retains ownership of the model "
        "and trained weights. Provided for the Digital Earth Pacific aboveground carbon project; "
        "use, modification, and redistribution are governed by the signed agreements "
        "(enquiries: legal@geoneon.com)."
    ),
    item_datetime=datetime(2024, 12, 31, 13, 21, 0, tzinfo=timezone.utc),
    geometry=PACIFIC_GEOMETRY,
    bbox=PACIFIC_BBOX,
    product="dep_s2_agc",
    version="24123113h21",
    license="proprietary",
    keywords=["aboveground carbon", "canopy height", "PyTorch", "ConvNeXt V2", "Sentinel-2"],
    providers=[GEONEON_PROVIDER, DEP_PROVIDER_PROCESSOR_HOST],
    bands=[
        {"name": "red", "common_name": "red"},
        {"name": "green", "common_name": "green"},
        {"name": "blue", "common_name": "blue"},
    ],
    mlm_name="Geoneon AI Vegetation Model AGC Height",
    mlm_architecture="ConvNeXt V2 Large (convnextv2_large.fcmae_ft_in22k_in1k_384)",
    mlm_tasks=["regression"],
    mlm_framework="PyTorch",
    mlm_framework_version="2.7.1",
    mlm_pretrained=True,
    mlm_accelerator="cuda",
    mlm_accelerator_constrained=True,
    mlm_accelerator_summary="NVIDIA GPU with CUDA 12.8 required",
    mlm_input=[
        {
            "name": "Sentinel-2 GeoMAD RGB patch",
            "bands": ["red", "green", "blue"],
            "input": {
                "shape": [-1, 3, 512, 512],
                "dim_order": ["batch", "bands", "height", "width"],
                "data_type": "float32",
            },
            "description": (
                "Annual dep_s2_geomad uint16 reflectance scaled by 0.0001, encoded to uint8 "
                "[1, 255] over [0, 0.25] reflectance (0 for nodata), then ToTensor and "
                "ImageNet-normalized (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])."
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
                "Normalized 10 m vegetation height prediction; post-processed as "
                "clamp(out * 60, min=1) - 1 to yield height in metres, then converted "
                "to aboveground carbon density (t C/ha) in dep-agc."
            ),
        }
    ],
    processing_software={"dep-agc": "0.1.0", "PyTorch": "2.7.1"},
    processing_lineage=(
        "ConvNeXt V2 Large TorchScript model fine-tuned on 10 m canopy height patches "
        "(512x512) by Geoneon Pty Ltd (revision 24123113h21) for Digital Earth Pacific "
        "aboveground carbon production."
    ),
    model_asset=Asset(
        href=f"{ODP_BUCKET_URL}/dep_s2_agc/models/dep-agc-model-24123113h21.zip",
        title="Model archive (Delta1_model_traced.pth, training_config.cfg, LICENSE.txt)",
        media_type="application/zip",
        roles=["mlm:model"],
        extra_fields={
            "mlm:artifact_type": "torch.jit.save",
            "file:size": 955734924,
            "file:checksum": "1220978815819297940b7589484a7112b75ab10216b25b8d4eb8eae2bac9e6c4953d",
        },
    ),
    repo_url="https://github.com/digitalearthpacific/dep-agc",
    output_collection_id="dep_s2_agc",
    derived_from_collections=["dep_s2_geomad"],
)
