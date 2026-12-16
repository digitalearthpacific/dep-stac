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

dep_s2_agc_2024_12_31 = build_model_item(
    id="dep_s2_agc_2024-12-31",
    title="Geoneon Vegetation Height Model (24123113h21)",
    description=(
        "Proprietary ConvNeXt V2 Large vegetation height regression model "
        "independently developed and trained by Geoneon Pty Ltd. "
        "The dep-agc workflow applies this model to annual Sentinel-2 GeoMAD "
        "RGB composites to estimate vegetation height at 10 m spatial resolution "
        "across the Pacific. Vegetation height estimates are subsequently converted "
        "to living aboveground carbon density (t C/ha) by the dep-agc workflow.\n\n"
        "License:\n"
        "Geoneon AI Vegetation Model — version 24123113h21\n"
        "Geoneon Pty Ltd retains ownership of the model and trained weights. This package is "
        "provided for the Digital Earth Pacific above-ground carbon project. Use, modification "
        "and redistribution are governed by the applicable signed agreements. All other "
        "rights are reserved. Licensing enquiries: legal@geoneon.com."
    ),
    item_datetime=datetime(2024, 12, 31, 13, 21, 0, tzinfo=timezone.utc),
    geometry=PACIFIC_GEOMETRY,
    bbox=PACIFIC_BBOX,
    product="dep_s2_agc",
    version="24123113h21",
    license="other",
    license_link=Link(
        rel="license",
        target="https://www.geoneon.com",
        title="Geoneon Pty Ltd proprietary licence (embedded LICENSE.txt; legal@geoneon.com)",
    ),
    keywords=["aboveground carbon", "canopy height", "PyTorch", "ConvNeXt V2", "Sentinel-2"],
    providers=[GEONEON_PROVIDER, DEP_PROVIDER_PROCESSOR_HOST],
    mlm={
        "mlm:name": "Geoneon Vegetation Height Model 24123113h21",
        "mlm:architecture": "ConvNeXt V2 Large (convnextv2_large.fcmae_ft_in22k_in1k_384)",
        "mlm:tasks": ["regression"],
        "mlm:framework": "PyTorch",
        "mlm:framework_version": "2.7.1",
        "mlm:pretrained": True,
        "mlm:accelerator": "cuda",
        "mlm:accelerator_constrained": True,
        "mlm:accelerator_summary": "NVIDIA GPU with CUDA 12.8 required",
        "mlm:input": [
            patch_input(
                "Sentinel-2 GeoMAD RGB patch",
                ["red", "green", "blue"],
                512,
                "Annual dep_s2_geomad uint16 reflectance scaled by 0.0001, encoded to uint8 "
                "[1, 255] over [0, 0.25] reflectance (0 for nodata), then ToTensor and "
                "ImageNet-normalized (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]).",
            )
        ],
        "mlm:output": [
            regression_output(
                "Vegetation height",
                "Normalized vegetation height prediction at 10 m spatial resolution, "
                "post-processed as clamp(out * 60, min=1) - 1 to yield height in metres. "
                "Carbon density estimation is performed separately by dep-agc.",
                spatial_size=512,
            )
        ],
    },
    processing_software={"PyTorch": "2.7.1"},
    processing_lineage=(
        "Proprietary ConvNeXt V2 Large vegetation height regression model "
        "independently developed and trained by Geoneon Pty Ltd "
        "(revision 24123113h21) prior to its integration into "
        "the Digital Earth Pacific aboveground carbon workflow."
    ),
    asset=model_asset(
        "dep_s2_agc/models/dep-agc-model-24123113h21.zip",
        title="Model archive (Delta1_model_traced.pth, training_config.cfg, LICENSE.txt)",
        artifact_type="torch.jit.save",
        size=955734924,
        checksum="1220978815819297940b7589484a7112b75ab10216b25b8d4eb8eae2bac9e6c4953d",
        bands=RGB_BANDS,
    ),
    repo_url="https://github.com/digitalearthpacific/dep-agc",
    output_collection_id="dep_s2_agc",
    derived_from_collections=["dep_s2_geomad"],
)
