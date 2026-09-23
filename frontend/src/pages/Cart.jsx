import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import client from "../api/client.js";
import PayPalButtons from "../components/PayPalButtons.jsx";

export default function Cart() {
  const [cart, setCart] = useState(null);
  const [address, setAddress] = useState("");
  const [error, setError] = useState("");
  const [pendingOrder, setPendingOrder] = useState(null); // order awaiting payment
  const [paying, setPaying] = useState(false);
  const navigate = useNavigate();

  const load = async () => {
    const { data } = await client.get("/cart/");
    setCart(data);
  };

  useEffect(() => { load(); }, []);

  const updateQty = async (itemId, quantity) => {
    if (quantity < 1) return;
    await client.patch(`/cart/items/${itemId}/`, { quantity });
    load();
  };

  const removeItem = async (itemId) => {
    await client.delete(`/cart/items/${itemId}/`);
    load();
  };

  const checkout = async () => {
    setError("");
    try {
      const { data: order } = await client.post("/orders/checkout/", { shipping_address: address });
      setPendingOrder(order);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Checkout failed.");
    }
  };

  const handlePaymentApproved = async (details) => {
    setPaying(true);
    setError("");
    try {
      await client.post("/payments/", {
        order: pendingOrder.id,
        provider: "PAYPAL",
        provider_reference: details.id,
      });
      navigate("/orders", { state: { justPlaced: pendingOrder.order_number } });
    } catch (err) {
      setError(err.response?.data?.error?.message || "Payment could not be recorded.");
    } finally {
      setPaying(false);
    }
  };

  if (!cart) return <div className="container"><p style={{ opacity: 0.7 }}>Loading your cart…</p></div>;

  // Step 2: order placed, now collect payment
  if (pendingOrder) {
    return (
      <div className="container">
        <span className="eyebrow">Checkout</span>
        <h2>Pay for order {pendingOrder.order_number}</h2>
        {error && <div className="error">{error}</div>}
        <div className="card" style={{ maxWidth: 380, marginTop: 18 }}>
          <h3>Total due</h3>
          <p className="price" style={{ fontSize: "1.6rem" }}>${pendingOrder.total}</p>
          <div className="tear" />
          {paying ? (
            <p style={{ opacity: 0.7 }}>Recording your payment…</p>
          ) : (
            <PayPalButtons
              amount={pendingOrder.total}
              onApproved={handlePaymentApproved}
              onError={() => setError("PayPal checkout failed. Please try again.")}
            />
          )}
        </div>
        <p style={{ opacity: 0.6, fontSize: "0.85rem", marginTop: 16 }}>
          Sandbox checkout — no real charge is made. Order stays PENDING until payment completes.
        </p>
      </div>
    );
  }

  // Step 1: review cart, enter address
  return (
    <div className="container">
      <span className="eyebrow">Cart</span>
      <h2>Your basket</h2>
      {error && <div className="error">{error}</div>}
      {cart.items.length === 0 ? (
        <p style={{ opacity: 0.75, marginTop: 16 }}>Your basket is empty — browse the catalog to add something.</p>
      ) : (
        <table style={{ marginTop: 18 }}>
          <thead><tr><th>Item</th><th>Unit</th><th>Qty</th><th>Line total</th><th></th></tr></thead>
          <tbody>
            {cart.items.map((item) => (
              <tr key={item.id}>
                <td>{item.product_name}<br /><small>{item.sku}</small></td>
                <td className="price" style={{ fontSize: "0.95rem" }}>${item.unit_price}</td>
                <td>
                  <input type="number" min={1} value={item.quantity}
                    style={{ width: 66, marginBottom: 0 }}
                    onChange={(e) => updateQty(item.id, Number(e.target.value))} />
                </td>
                <td className="price" style={{ fontSize: "0.95rem" }}>${item.line_total}</td>
                <td><button className="secondary" onClick={() => removeItem(item.id)}>Remove</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <h3 style={{ marginTop: 24 }}>Total <span className="price" style={{ fontSize: "1.4rem", marginLeft: 8 }}>${cart.total}</span></h3>
      {cart.items.length > 0 && (
        <form onSubmit={(e) => { e.preventDefault(); checkout(); }} style={{ marginTop: 12 }}>
          <label>Shipping address</label>
          <textarea value={address} onChange={(e) => setAddress(e.target.value)} rows={3} required />
          <button type="submit" disabled={!address}>Continue to payment</button>
        </form>
      )}
    </div>
  );
}
