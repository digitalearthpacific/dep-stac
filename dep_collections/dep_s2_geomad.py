from datetime import datetime, timezone

from pystac import (
    Collection,
    Extent,
    Link,
    MediaType,
    Provider,
    SpatialExtent,
    Summaries,
    TemporalExtent,
)
from dep_collections.utils import WMS_URL

EO_EXTENSION = "https://stac-extensions.github.io/eo/v1.1.0/schema.json"
RASTER_EXTENSION = "https://stac-extensions.github.io/raster/v1.1.0/schema.json"
ITEM_ASSETS_EXTENSION = "https://stac-extensions.github.io/item-assets/v1.0.0/schema.json"
RENDER_EXTENSION = "https://stac-extensions.github.io/render/v2.0.0/schema.json"
PROCESSING_EXTENSION = "https://stac-extensions.github.io/processing/v1.3.0/schema.json"
FILE_EXTENSION = "https://stac-extensions.github.io/file/v2.1.0/schema.json"

dep_s2_geomad_extent = Extent(
    SpatialExtent([[-180, -90, 180, 90]]),
    TemporalExtent([[datetime(2017, 1, 1, 0, 0, 0, 0, timezone.utc), None]]),
)

# Sentinel-2 L2A spectral bands matching dep-geomad/src/stac_metadata.py
S2_SPECTRAL_BANDS = [
    ("coastal", "Coastal aerosol (B01)", "B01", "coastal", 0.443, 0.027),
    ("blue", "Blue (B02)", "B02", "blue", 0.490, 0.098),
    ("green", "Green (B03)", "B03", "green", 0.560, 0.045),
    ("red", "Red (B04)", "B04", "red", 0.665, 0.038),
    ("rededge1", "Red edge 1 (B05)", "B05", "rededge", 0.704, 0.019),
    ("rededge2", "Red edge 2 (B06)", "B06", "rededge", 0.740, 0.018),
    ("rededge3", "Red edge 3 (B07)", "B07", "rededge", 0.783, 0.028),
    ("nir", "NIR (B08)", "B08", "nir", 0.842, 0.145),
    ("nir08", "Narrow NIR (B8A)", "B8A", "nir08", 0.865, 0.033),
    ("nir09", "Water vapour (B09)", "B09", "nir09", 0.945, 0.026),
    ("swir16", "SWIR 1.6 µm (B11)", "B11", "swir16", 1.610, 0.143),
    ("swir22", "SWIR 2.2 µm (B12)", "B12", "swir22", 2.190, 0.242),
]

MAD_BANDS = [
    ("emad", "Euclidean median absolute deviation (EMAD)"),
    ("smad", "Spectral median absolute deviation (SMAD)"),
    ("bcmad", "Bray-Curtis median absolute deviation (BCMAD)"),
]

ITEM_ASSETS = {
    **{
        asset_key: {
            "type": MediaType.COG,
            "roles": ["data"],
            "title": title,
            "eo:bands": [
                {
                    "name": esa_name,
                    "common_name": common_name,
                    "center_wavelength": wavelength,
                    "full_width_half_max": fwhm,
                }
            ],
            "raster:bands": [
                {
                    "data_type": "uint16",
                    "nodata": 0,
                    "scale": 0.0001,
                    "offset": 0.0,
                    "spatial_resolution": 10,
                }
            ],
        }
        for asset_key, title, esa_name, common_name, wavelength, fwhm in S2_SPECTRAL_BANDS
    },
    **{
        asset_key: {
            "type": MediaType.COG,
            "roles": ["data"],
            "title": title,
            "raster:bands": [
                {
                    "data_type": "uint16",
                    "nodata": 65535,
                    "scale": 0.0001,
                    "offset": 0.0,
                    "spatial_resolution": 10,
                }
            ],
        }
        for asset_key, title in MAD_BANDS
    },
    "count": {
        "type": MediaType.COG,
        "roles": ["data"],
        "title": "Clear observation count",
        "raster:bands": [
            {
                "data_type": "uint16",
                "nodata": 65535,
                "scale": 1.0,
                "offset": 0.0,
                "spatial_resolution": 10,
            }
        ],
    },
    "clear_fraction": {
        "type": MediaType.COG,
        "roles": ["data"],
        "title": "Clear observation fraction",
        "raster:bands": [
            {
                "data_type": "uint16",
                "nodata": 65535,
                "scale": 0.0001,
                "offset": 0.0,
                "spatial_resolution": 10,
            }
        ],
    },
    "visual": {
        "type": MediaType.COG,
        "roles": ["visual"],
        "title": "True colour image",
        "raster:bands": [
            {"data_type": "uint8", "spatial_resolution": 10},
            {"data_type": "uint8", "spatial_resolution": 10},
            {"data_type": "uint8", "spatial_resolution": 10},
            {"data_type": "uint8", "spatial_resolution": 10},
        ],
    },
    "thumbnail": {
        "type": MediaType.PNG,
        "roles": ["thumbnail"],
        "title": "Thumbnail",
    },
    "source-items": {
        "type": "application/vnd.apache.parquet",
        "roles": ["metadata"],
        "title": "Input STAC Items",
    },
}

RENDERS = {
    "visual": {
        "title": "True colour (pre-rendered)",
        "assets": ["visual"],
    },
    "true_color": {
        "title": "True colour (RGB)",
        "assets": ["red", "green", "blue"],
        "rescale": [[0, 3000], [0, 3000], [0, 3000]],
    },
    "false_color": {
        "title": "False colour (NIR, Red, Green)",
        "assets": ["nir", "red", "green"],
        "rescale": [[0, 4000], [0, 3000], [0, 3000]],
    },
    "swir": {
        "title": "SWIR false colour (SWIR22, NIR, Red)",
        "assets": ["swir22", "nir", "red"],
        "rescale": [[0, 3000], [0, 4000], [0, 3000]],
    },
    "ndvi": {
        "title": "NDVI",
        "assets": ["nir", "red"],
        "expression": "(b1-b2)/(b1+b2)",
        "rescale": [[-0.2, 0.9]],
        "colormap_name": "rdylgn",
    },
    "tmad": {
        "title": "Triple MAD (SMAD, EMAD, BCMAD)",
        "assets": ["smad", "emad", "bcmad"],
        "rescale": [[0, 1000], [0, 3000], [0, 4000]],
    },
    "clear_fraction": {
        "title": "Clear observation fraction",
        "assets": ["clear_fraction"],
        "rescale": [[0, 10000]],
        "colormap_name": "viridis",
    },
    "count": {
        "title": "Clear observation count",
        "assets": ["count"],
        "rescale": [[0, 60]],
        "colormap_name": "viridis",
    },
}

# Create a Collection
dep_s2_geomad = Collection(
    id="dep_s2_geomad",
    description=(
        "This dataset provides annual cloud-free surface reflectance composite imagery "
        "derived from Sentinel-2 Level-2A observations using geometric median and median "
        "absolute deviation (GeoMAD) methods. It represents stable surface conditions "
        "across 12 spectral bands alongside Euclidean, Spectral, and Bray-Curtis MAD "
        "variability metrics, clear observation count, and clear observation fraction. "
        "The dataset supports monitoring of vegetation, land cover, and coastal environments.\n\n"
        "Lineage:\n"
        "Generated from multi-temporal Sentinel-2 Level-2A imagery (Element 84 Earth Search) "
        "using geometric median compositing and median absolute deviation variability metrics. "
        "Pixels flagged by the scene classification (SCL) as saturated/defective or medium/high "
        "probability cloud (cleaned with morphological opening, closing, and dilation) are masked "
        "prior to compositing. Output COGs are ZSTD-compressed with uint16 scaling (scale=0.0001, "
        "offset=0.0) for reflectance, MAD, and clear_fraction bands.\n\n"
        "Processing level:\nComposite\n\nDataset type:\nAnnual composite"
    ),
    title="Annual Surface Reflectance Composite (Sentinel-2, GeoMAD, 10 m)",
    extent=dep_s2_geomad_extent,
    license="CC-BY-4.0",
    keywords=[
        "geometric median",
        "geomad",
        "composite",
        "sentinel-2",
        "surface reflectance",
        "satellite imagery",
    ],
    stac_extensions=[
        EO_EXTENSION,
        RASTER_EXTENSION,
        ITEM_ASSETS_EXTENSION,
        RENDER_EXTENSION,
        PROCESSING_EXTENSION,
        FILE_EXTENSION,
    ],
    providers=[
        Provider(
            name="Digital Earth Pacific",
            roles=["producer", "processor", "host"],
            url="https://digitalearthpacific.org",
        ),
        Provider(
            name="Element 84",
            roles=["host", "processor"],
            url="https://earth-search.aws.element84.com/v1/",
        ),
        Provider(
            name="ESA",
            roles=["producer", "licensor"],
            url="https://sentinel.esa.int/web/sentinel/missions/sentinel-2",
        ),
    ],
    summaries=Summaries(
        {
            "gsd": [10],
            "constellation": ["sentinel-2"],
            "instruments": ["msi"],
            "platform": ["sentinel-2a", "sentinel-2b", "sentinel-2c"],
            "eo:bands": [
                {
                    "name": esa_name,
                    "common_name": common_name,
                    "description": title,
                    "center_wavelength": wavelength,
                    "full_width_half_max": fwhm,
                }
                for _, title, esa_name, common_name, wavelength, fwhm in S2_SPECTRAL_BANDS
            ],
        },
    ),
    extra_fields={
        "item_assets": ITEM_ASSETS,
        "renders": RENDERS,
    },
)


dep_s2_geomad.add_link(
    Link(
        rel="wms",
        target=WMS_URL,
        media_type="application/vnd.ogc.wms_xml",
        title="WMS Service for this Collection",
        extra_fields={
            "wms:layers": ["dep_s2_geomad"],
            "wms:styles": [
                "simple_rgb",
                "infrared_green",
                "tmad_rgb_std",
                "tmad_rgb_sens",
                "ndvi",
                "ndwi",
                "ndbi",
                "ndmi",
                "mndwi",
                "ndci",
                "blue",
                "green",
                "red",
                "red_edge_1",
                "red_edge_2",
                "red_edge_3",
                "nir",
                "narrow_nir",
                "swir_1",
                "swir_2",
                "arcsec_sdev",
                "log_edev",
                "log_bcdev",
                "count",
            ],
            "wms:dimensions": {},
        },
    )
)
