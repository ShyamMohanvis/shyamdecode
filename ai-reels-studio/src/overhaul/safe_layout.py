from dataclasses import dataclass


@dataclass(frozen=True)
class BoundingBox:
    left: int
    top: int
    right: int
    bottom: int

    def intersects(self, other: "BoundingBox") -> bool:
        return not (
            self.right < other.left
            or other.right < self.left
            or self.bottom < other.top
            or other.bottom < self.top
        )

    def min_gap(self, other: "BoundingBox") -> int:
        dx = max(other.left - self.right, self.left - other.right, 0)
        dy = max(other.top - self.bottom, self.top - other.bottom, 0)
        return max(dx, dy)


W = 1080
H = 1920
MIN_GAP = 24

BRAND_BOX = BoundingBox(64, 268, 360, 322)
CAPTION_BOX = BoundingBox(70, 1595, 1010, 1705)

PLATFORM_ZONES = {
    "instagram": (
        BoundingBox(0, 0, 1080, 180),
        BoundingBox(0, 1740, 1080, 1920),
    ),
    "youtube": (
        BoundingBox(0, 0, 1080, 210),
        BoundingBox(0, 1760, 1080, 1920),
    ),
    "tiktok": (
        BoundingBox(0, 0, 1080, 260),
        BoundingBox(810, 260, 1080, 760),
        BoundingBox(0, 1700, 1080, 1920),
    ),
}


def validate_layout(objects):
    collisions = []
    for name, box in objects:
        if box.intersects(BRAND_BOX):
            collisions.append({
                "object": name,
                "box": [box.left, box.top, box.right, box.bottom],
            })
            continue
        gap = box.min_gap(BRAND_BOX)
        if gap < MIN_GAP:
            collisions.append({
                "object": name,
                "box": [box.left, box.top, box.right, box.bottom],
                "gap": gap,
            })
    for platform, zones in PLATFORM_ZONES.items():
        for zone in zones:
            if BRAND_BOX.intersects(zone):
                collisions.append({
                    "object": f"brand_vs_{platform}_ui",
                    "box": [zone.left, zone.top, zone.right, zone.bottom],
                })
    return collisions
