import React, { useEffect, useState } from "react";

interface Product {
  id: number;
  sku: string;
  name: string;
  category: string;
  priceCents: number;
  tags: string[];
}

interface Recommendation {
  product_id: number;
  sku: string;
  name: string;
  price_cents: number;
  score: number;
  reason: string;
}

export default function App() {
  const [products, setProducts] = useState<Product[]>([]);
  const [cart, setCart] = useState<number[]>([]);
  const [recs, setRecs] = useState<Recommendation[]>([]);

  useEffect(() => {
    fetch("/api/products")
      .then((r) => r.json())
      .then((data: Product[]) => setProducts(data))
      .catch(() => setProducts([]));
  }, []);

  useEffect(() => {
    fetch("/api/ai/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ cart_product_ids: cart, limit: 3 }),
    })
      .then((r) => r.json())
      .then((data) => setRecs(data.recommendations ?? []))
      .catch(() => setRecs([]));
  }, [cart]);

  const toggleCart = (id: number) =>
    setCart((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));

  return (
    <main style={{ maxWidth: 960, margin: "0 auto", padding: 32 }}>
      <h1 style={{ fontSize: 32, marginBottom: 6 }}>AI-Powered Smart Store</h1>
      <p style={{ color: "#475569", marginTop: 0 }}>
        Nginx Gateway → React Vite TS + .NET 8 Minimal APIs + Python FastAPI AI + PostgreSQL
      </p>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))", gap: 16, marginTop: 24 }}>
        {products.map((p) => {
          const inCart = cart.includes(p.id);
          return (
            <div
              key={p.id}
              style={{
                border: "2px solid #0f172a",
                borderRadius: 12,
                padding: 16,
                background: inCart ? "#dcfce7" : "#ffffff",
                boxShadow: "4px 4px 0 #0f172a",
              }}
            >
              <div style={{ fontSize: 12, fontWeight: 700, color: "#2563eb" }}>{p.sku} · {p.category}</div>
              <h3 style={{ margin: "6px 0" }}>{p.name}</h3>
              <div style={{ fontWeight: 800, marginBottom: 12 }}>${(p.priceCents / 100).toFixed(2)}</div>
              <button
                onClick={() => toggleCart(p.id)}
                style={{
                  padding: "8px 14px",
                  borderRadius: 8,
                  border: "2px solid #0f172a",
                  background: inCart ? "#0f172a" : "#fef3c7",
                  color: inCart ? "#ffffff" : "#0f172a",
                  fontWeight: 700,
                  cursor: "pointer",
                }}
              >
                {inCart ? "In Cart ✓" : "Add to Cart"}
              </button>
            </div>
          );
        })}
      </section>

      <section style={{ marginTop: 32, padding: 20, border: "2px solid #9333ea", borderRadius: 12, background: "#f3e8ff" }}>
        <h2 style={{ marginTop: 0 }}>AI Recommendations (Python FastAPI)</h2>
        {recs.length === 0 ? (
          <p>Add an item to your cart to trigger live recommendations.</p>
        ) : (
          <ul>
            {recs.map((r) => (
              <li key={r.product_id} style={{ marginBottom: 8 }}>
                <strong>{r.name}</strong> (${(r.price_cents / 100).toFixed(2)}) — <em>{r.reason}</em> (score {r.score})
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}
