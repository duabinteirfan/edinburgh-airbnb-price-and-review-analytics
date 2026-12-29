# Part code: 12
"""Turn the Inside Airbnb neighbourhood boundaries into a TopoJSON map for Power BI's shape map visual."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "raw" / "neighbourhoods.geojson"
TARGET = ROOT / "powerbi" / "edinburgh_neighbourhoods.topojson"
TOLERANCE = 0.00008  # degrees, about 5 to 9 metres


def simplify(points, tolerance):
    """Douglas-Peucker line simplification."""
    if len(points) < 3:
        return points
    (x1, y1), (x2, y2) = points[0], points[-1]
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** 0.5
    best, index = 0.0, 0
    for i in range(1, len(points) - 1):
        x, y = points[i]
        if length:
            gap = abs(dy * (x - x1) - dx * (y - y1)) / length
        else:
            gap = ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
        if gap > best:
            best, index = gap, i
    if best <= tolerance:
        return [points[0], points[-1]]
    return simplify(points[: index + 1], tolerance)[:-1] + simplify(points[index:], tolerance)


def main():
    features = json.loads(SOURCE.read_text())["features"]
    arcs, geometries = [], []
    for number, feature in enumerate(features):
        geometry = feature["geometry"]
        polygons = geometry["coordinates"]
        if geometry["type"] == "Polygon":
            polygons = [polygons]
        shape = []
        for polygon in polygons:
            rings = []
            for ring in polygon:
                points = [(p[0], p[1]) for p in ring]
                half = len(points) // 2
                small = simplify(points[: half + 1], TOLERANCE)[:-1] + simplify(points[half:], TOLERANCE)
                if len(small) < 4:
                    small = points
                arcs.append([[round(x, 5), round(y, 5)] for x, y in small])
                rings.append([len(arcs) - 1])
            shape.append(rings)
        name = feature["properties"]["neighbourhood"]
        geometries.append({"type": "MultiPolygon", "id": number, "arcs": shape,
                           "properties": {"neighbourhood": name}})
    xs = [x for arc in arcs for x, _ in arc]
    ys = [y for arc in arcs for _, y in arc]
    topology = {"type": "Topology", "bbox": [min(xs), min(ys), max(xs), max(ys)], "arcs": arcs,
                "objects": {"edinburgh_neighbourhoods": {"type": "GeometryCollection", "geometries": geometries}}}
    TARGET.write_text(json.dumps(topology, separators=(",", ":")))
    print(f"{len(geometries)} neighbourhoods, {len(xs)} points, {TARGET.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
