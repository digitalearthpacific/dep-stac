"""Validate all STAC ML Model items defined in dep_models."""

import importlib
import inspect
import pkgutil
import re

import pystac
import pytest

import dep_models
from dep_models.utils import MODEL_COLLECTION_ID, ODP_BUCKET_URL

MODEL_ID_PATTERN = re.compile(r"^dep_[a-z0-9]+_[a-z0-9]+_\d{4}-\d{2}-\d{2}$")
MULTIHASH_SHA256_PATTERN = re.compile(r"^1220[0-9a-f]{64}$")


def discover_models() -> list[tuple[str, pystac.Item]]:
    """Discover all pystac.Item instances in dep_models."""
    models = []
    for _, modname, _ in pkgutil.iter_modules(
        dep_models.__path__, dep_models.__name__ + "."
    ):
        mod = importlib.import_module(modname)
        for name, obj in inspect.getmembers(mod):
            if isinstance(obj, pystac.Item):
                models.append((f"{modname}.{name}", obj))
    return models


MODELS = discover_models()


def _check_longitudes(coords) -> None:
    if isinstance(coords[0], (int, float)):
        lon, lat = coords[0], coords[1]
        assert -180.0 <= lon <= 180.0, f"Longitude out of RFC 7946 bounds: {lon}"
        assert -90.0 <= lat <= 90.0, f"Latitude out of RFC 7946 bounds: {lat}"
    else:
        for child in coords:
            _check_longitudes(child)


def test_models_discovered():
    """All 5 latest model items should be discovered."""
    assert len(MODELS) >= 5


@pytest.mark.parametrize(
    "item",
    [m for _, m in MODELS],
    ids=[name for name, _ in MODELS],
)
def test_model_validates(item: pystac.Item):
    """Each model item should pass STAC + MLM schema validation."""
    item.validate()


@pytest.mark.parametrize(
    "item",
    [m for _, m in MODELS],
    ids=[name for name, _ in MODELS],
)
def test_model_conventions(item: pystac.Item):
    """Each model item should follow DEP naming, asset, checksum, and geometry rules."""
    assert item.collection_id == MODEL_COLLECTION_ID
    assert item.datetime is not None
    assert MODEL_ID_PATTERN.match(item.id)
    expected_id = f"{item.properties['dep:product']}_{item.datetime.strftime('%Y-%m-%d')}"
    assert item.id == expected_id

    assert item.geometry is not None
    _check_longitudes(item.geometry["coordinates"])

    model_assets = [
        asset
        for asset in item.assets.values()
        if asset.roles and "mlm:model" in asset.roles
    ]
    assert len(model_assets) == 1
    model_asset = model_assets[0]
    assert model_asset.href.startswith(f"{ODP_BUCKET_URL}/")
    assert model_asset.extra_fields.get("mlm:artifact_type")
    assert model_asset.extra_fields.get("file:size", 0) > 0
    assert MULTIHASH_SHA256_PATTERN.match(
        model_asset.extra_fields.get("file:checksum", "")
    )
