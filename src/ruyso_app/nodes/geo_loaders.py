"""
Geospatial data-loading nodes: read a vector file from disk into a
geopandas ``GeoDataFrame``.

These share ``LoaderParams`` with the plain loaders but output a
``geodataframe`` port. A ``GeoDataFrame`` is a pandas ``DataFrame``
subclass, so that output can still be wired into any node expecting a
plain ``dataframe`` (see the dtype compatibility rule in
``engine.graph``).
"""

from __future__ import annotations

from typing import Any

import geopandas as gpd
from pydantic import Field

from ruyso_app.core.node import Node
from ruyso_app.core.port import Port
from ruyso_app.core.registry import register_node
from ruyso_app.nodes.loaders import LoaderParams


@register_node
class GeoJSONLoader(Node):
    """Load a GeoJSON file into a GeoDataFrame."""

    node_type = "geojson_loader"
    category = "loading"
    inputs: list[Port] = []
    outputs = [Port(name="gdf", dtype="geodataframe")]
    params_schema = LoaderParams

    def run(self, **inputs: Any) -> dict[str, Any]:
        self.validate_inputs(inputs)
        return {"gdf": gpd.read_file(self.params.local_path())}


@register_node
class ShapefileLoader(Node):
    """Load an ESRI Shapefile (``.shp``) into a GeoDataFrame."""

    node_type = "shapefile_loader"
    category = "loading"
    inputs: list[Port] = []
    outputs = [Port(name="gdf", dtype="geodataframe")]
    params_schema = LoaderParams

    def run(self, **inputs: Any) -> dict[str, Any]:
        self.validate_inputs(inputs)
        return {"gdf": gpd.read_file(self.params.local_path())}


class GeoPackageLoaderParams(LoaderParams):
    """Parameters for :class:`GeoPackageLoader`."""

    layer: str | None = Field(
        default=None,
        description="Layer name to read. Blank = the file's first layer.",
    )


@register_node
class GeoPackageLoader(Node):
    """Load one layer of a GeoPackage (``.gpkg``) into a GeoDataFrame."""

    node_type = "geopackage_loader"
    category = "loading"
    inputs: list[Port] = []
    outputs = [Port(name="gdf", dtype="geodataframe")]
    params_schema = GeoPackageLoaderParams

    def run(self, **inputs: Any) -> dict[str, Any]:
        self.validate_inputs(inputs)
        return {"gdf": gpd.read_file(self.params.local_path(), layer=self.params.layer or None)}


@register_node
class GeoParquetLoader(Node):
    """
    Load a GeoParquet file into a GeoDataFrame.

    Uses ``geopandas.read_parquet``, which decodes the WKB geometry
    column and reads the CRS from the file's ``geo`` metadata. The
    plain ``parquet_loader`` cannot do this -- it would hand back the
    geometry column as raw bytes.
    """

    node_type = "geoparquet_loader"
    category = "loading"
    inputs: list[Port] = []
    outputs = [Port(name="gdf", dtype="geodataframe")]
    params_schema = LoaderParams

    def run(self, **inputs: Any) -> dict[str, Any]:
        self.validate_inputs(inputs)
        return {"gdf": gpd.read_parquet(self.params.local_path())}


@register_node
class GeoFeatherLoader(Node):
    """
    Load a GeoArrow / GeoFeather file into a GeoDataFrame.

    Uses ``geopandas.read_feather`` (WKB geometry + CRS from the
    Arrow file's ``geo`` metadata); the plain ``feather_loader``
    cannot reconstruct the geometry.
    """

    node_type = "geofeather_loader"
    category = "loading"
    inputs: list[Port] = []
    outputs = [Port(name="gdf", dtype="geodataframe")]
    params_schema = LoaderParams

    def run(self, **inputs: Any) -> dict[str, Any]:
        self.validate_inputs(inputs)
        return {"gdf": gpd.read_feather(self.params.local_path())}
