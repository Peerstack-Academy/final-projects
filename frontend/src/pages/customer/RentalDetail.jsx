import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import CreditCardInput from "../../components/CreditCardInput";
import ErrorMessage from "../../components/ErrorMessage";
import LoadingSpinner from "../../components/LoadingSpinner";
import StatusBadge from "../../components/StatusBadge";
import { paymentService } from "../../services/paymentService";
import { rentalService } from "../../services/rentalService";

export default function RentalDetail() {
  const { id } = useParams();
  const [rental, setRental] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [paying, setPaying] = useState(false);
  const [provider, setProvider] = useState("STRIPE");
  const [token, setToken] = useState("");
  const [showCardForm, setShowCardForm] = useState(false);

  const load = () => rentalService.get(id).then(setRental).catch(setError).finally(() => setLoading(false));

  useEffect(() => { load(); }, [id]);

  const handleCancel = async () => {
    setError(null);
    try {
      await rentalService.cancel(id);
      load();
    } catch (err) {
      setError(err);
    }
  };

  const handlePay = async (e) => {
    e.preventDefault();
    setError(null);
    setPaying(true);
    try {
      await paymentService.pay({ rental: id, provider, payment_method_token: token });
      await load();
    } catch (err) {
      setError(err);
    } finally {
      setPaying(false);
    }
  };

  if (loading) return <LoadingSpinner label="Loading rental..." />;
  if (!rental) return <ErrorMessage error={error} fallback="Rental not found." />;

  return (
    <main className="page">
      <h1>Rental {rental.checkout_reference.slice(0, 8)}</h1>
      <StatusBadge status={rental.status} />

      <table className="data-table">
        <thead><tr><th>Movie</th><th>Copy</th><th>Price</th></tr></thead>
        <tbody>
          {rental.items.map((item) => (
            <tr key={item.id}>
              <td>{item.movie_title}</td>
              <td>{item.copy_barcode || "—"}</td>
              <td>${item.unit_price}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="rental-totals">
        <p>Subtotal: ${rental.subtotal}</p>
        <p>Deposit: ${rental.deposit_amount}</p>
        <p>Late fee: ${rental.late_fee_amount}</p>
        <p>Tax: ${rental.tax_amount}</p>
        <p><strong>Total: ${rental.total_amount}</strong></p>
        {rental.due_date && <p>Due: {new Date(rental.due_date).toLocaleString()}</p>}
      </div>

      <ErrorMessage error={error} />

      {rental.status === "PENDING_PAYMENT" && (
        <>
          <form className="detail-form" onSubmit={handlePay}>
            <h3>Pay for this rental</h3>
            <label>
              Payment method
              <select value={provider} onChange={(e) => { setProvider(e.target.value); setShowCardForm(e.target.value === "STRIPE"); }}>
                <option value="STRIPE">💳 Credit / Debit Card (Stripe)</option>
                <option value="PAYPAL">PayPal</option>
              </select>
            </label>

            {provider === "STRIPE" && (
              <CreditCardInput onTokenReady={setToken} />
            )}

            {provider === "PAYPAL" && (
              <label>
                PayPal Order ID
                <input
                  value={token}
                  onChange={(e) => setToken(e.target.value)}
                  placeholder="Enter PayPal Order ID"
                  required
                />
              </label>
            )}

            <button className="btn btn-primary" type="submit" disabled={paying || !token}>
              {paying ? "Processing..." : `Pay $${rental.total_amount}`}
            </button>
          </form>
          <button className="btn btn-secondary" onClick={handleCancel}>Cancel rental</button>
        </>
      )}
    </main>
  );
}
