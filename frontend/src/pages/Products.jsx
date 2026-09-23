import React, { useEffect, useState } from "react";
import client from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";

export default function Products() {
  const { user } = useAuth();
  const [products, setProducts] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");

  const load = async (q = "") => {
    setLoading(true);
    try {
      const { data } = await client.get("/catalog/products/", { params: q ? { q } : {} });
      setProducts(data.results || data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const addToCart = async (product) => {
    try {
      const { data: detail } = await client.get(`/catalog/products/${product.id}/`);
      const variant = detail.variants?.[0];
      if (!variant) { setMessage("This product has no purchasable variant yet."); return; }
      await client.post("/cart/items/", { variant: variant.id, quantity: 1 });
      setMessage(`${product.name} added to cart.`);
    } catch (err) {
      setMessage(err.response?.data?.error?.message || "Could not add to cart.");
    }
  };

  return (
    <div className="container">
      <span className="eyebrow">Catalog</span>
      <h2>Today's stock</h2>
      <form onSubmit={(e) => { e.preventDefault(); load(search); }} style={{ display: "flex", gap: 8, maxWidth: 420, marginTop: 18, marginBottom: 4 }}>
        <input placeholder="Search the shelves..." value={search} onChange={(e) => setSearch(e.target.value)} style={{ marginBottom: 0 }} />
        <button type="submit" style={{ flexShrink: 0 }}>Search</button>
      </form>
      {message && <p className="badge" style={{ marginTop: 14 }}>{message}</p>}
      {loading ? (
        <p style={{ opacity: 0.7, marginTop: 24 }}>Checking the shelves…</p>
      ) : (
        <div className="grid">
          {products.map((p) => (
            <div className="card" key={p.id}>
              {p.primary_image ? (
                <img className="thumb" src={p.primary_image} alt={p.name} />
              ) : (
                <div className="thumb placeholder">no photo yet</div>
              )}
              <span className="category-label">{p.category_name}</span>
              <h3>{p.name}</h3>
              <div className="tear" />
              <span className="price">${p.min_price}</span>
              {user?.role === "CUSTOMER" && <button onClick={() => addToCart(p)}>Add to cart</button>}
            </div>
          ))}
          {!products.length && <p style={{ opacity: 0.7 }}>Nothing matches that search.</p>}
        </div>
      )}
    </div>
  );
}
