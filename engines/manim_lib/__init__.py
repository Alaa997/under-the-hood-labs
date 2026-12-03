"""Reusable Manim Community Edition components for Tech Shorts Studio (1080x1920 @ 60 FPS)."""

from .theme import (
    BRAND,
    COLORS,
    SAFE_CANVAS_CENTER,
    SAFE_CANVAS_HEIGHT,
    SAFE_CANVAS_WIDTH,
    CAPTION_ZONE_CENTER,
    StudioScene,
    configure_vertical_hd,
    px_to_manim,
    px_size_to_manim,
)
from .components import (
    TechNode,
    DataPacket,
    EdgeBeam,
    MetricCounter,
    MemoryBlockGrid,
    BTreeVisualizer,
    TokenBucketNode,
    GlassCalloutCard,
    TimelineSync,
)

__all__ = [
    "BRAND",
    "COLORS",
    "SAFE_CANVAS_CENTER",
    "SAFE_CANVAS_HEIGHT",
    "SAFE_CANVAS_WIDTH",
    "CAPTION_ZONE_CENTER",
    "StudioScene",
    "configure_vertical_hd",
    "px_to_manim",
    "px_size_to_manim",
    "TechNode",
    "DataPacket",
    "EdgeBeam",
    "MetricCounter",
    "MemoryBlockGrid",
    "BTreeVisualizer",
    "TokenBucketNode",
    "GlassCalloutCard",
    "TimelineSync",
]
