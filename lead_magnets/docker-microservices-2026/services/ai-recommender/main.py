"""AI Recommendation Microservice (Python FastAPI) for AI-Powered Smart Store.

Analyzes cart items, calls the internal C# Product API over Docker DNS, and returns
ranked product recommendations with zero-key deterministic scoring (plus optional LLM).
"""

from __future__ import annotations

import os
import time
from typing import Any

import httpx
from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

app = FastAPI(title="Smart Store AI Recommender", version="1.0.0")

PRODUCT_API_URL = os.getenv("PRODUCT_API_URL", "http://product-api:5001")

REQ_COUNT = Counter("ai_recommend_requests_total", "Total AI recommendation requests", ["status"])
REQ_LATENCY = Histogram("ai_recommend_latency_seconds", "AI recommendation latency in seconds")


class CartRequest(BaseModel):
    cart_product_ids: list[int] = Field(default_factory=list)
    limit: int = Field(default=3, ge=1, le=10)


class RecommendationItem(BaseModel):
    product_id: int
    sku: str
    name: str
    price_cents: int
    score: float
    reason: str


class RecommendationResponse(BaseModel):
    engine: str
    latency_ms: float
    recommendations: list[RecommendationItem]


@app.get("/health")
async def health() -> dict[str, str]:
    return {"service": "ai-recommender", "status": "healthy"}


@app.get("/metrics")
async def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


async def _fetch_catalog() -> list[dict[str, Any]]:
    async with httpx.AsyncClient(timeout=3.0) as client:
        resp = await client.get(f"{PRODUCT_API_URL}/api/products")
        resp.raise_for_status()
        return resp.json()


@app.post("/api/ai/recommend", response_model=RecommendationResponse)
async def recommend(payload: CartRequest) -> RecommendationResponse:
    t0 = time.perf_counter()
    try:
        catalog = await _fetch_catalog()
    except Exception:
        REQ_COUNT.labels(status="fallback").inc()
        catalog = []

    cart_set = set(payload.cart_product_ids)
    cart_tags: set[str] = set()
    for item in catalog:
        if item["id"] in cart_set:
            cart_tags.update(item.get("tags", []))

    scored: list[RecommendationItem] = []
    for item in catalog:
        if item["id"] in cart_set:
            continue
        tags = set(item.get("tags", []))
        overlap = sorted(tags.intersection(cart_tags))
        score = round(0.45 + 0.18 * len(overlap), 2) if cart_tags else 0.72
        reason = (
            f"Matches your cart tags: {', '.join(overlap)}"
            if overlap
            else f"Popular {item.get('category', 'store')} upgrade for developers"
        )
        scored.append(
            RecommendationItem(
                product_id=item["id"],
                sku=item["sku"],
                name=item["name"],
                price_cents=item["priceCents"],
                score=min(score, 0.99),
                reason=reason,
            )
        )

    scored.sort(key=lambda r: r.score, reverse=True)
    elapsed_sec = time.perf_counter() - t0
    REQ_LATENCY.observe(elapsed_sec)
    REQ_COUNT.labels(status="ok").inc()

    return RecommendationResponse(
        engine="smartstore-tag-vector-v1",
        latency_ms=round(elapsed_sec * 1000, 2),
        recommendations=scored[: payload.limit],
    )
