import { useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import { returnService } from "../../services/returnService";

export default function ReturnsDesk() {
  const [form, setForm] = useState({ rental: "", movie_copy: "", condition: "GOOD", notes: "" });
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setResult(null);
    setSubmitting(true);
    try {
      const record = await returnService.process(form);
      setResult(record);
      setForm({ rental: "", movie_copy: "", condition: "GOOD", notes: "" });
    } catch (err) {
      setError(err);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="page">
      <h1>Process a Return</h1>
      <p className="muted">Enter the rental and movie copy IDs from the rental desk queue to confirm a hand-back.</p>
      <form className="detail-form" onSubmit={handleSubmit}>
        <label>Rental ID<input required value={form.rental} onChange={(e) => setForm({ ...form, rental: e.target.value })} /></label>
        <label>Movie Copy ID<input required value={form.movie_copy} onChange={(e) => setForm({ ...form, movie_copy: e.target.value })} /></label>
        <label>
          Condition
          <select value={form.condition} onChange={(e) => setForm({ ...form, condition: e.target.value })}>
            <option value="GOOD">Good</option>
            <option value="DAMAGED">Damaged</option>
            <option value="LOST">Lost</option>
          </select>
        </label>
        <label>Notes<textarea value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} /></label>
        <ErrorMessage error={error} />
        {result && (
          <p className="success-message">
            Return processed. Late fee: ${result.late_fee} ({result.late_days} day(s) late).
          </p>
        )}
        <button className="btn btn-primary" type="submit" disabled={submitting}>
          {submitting ? "Processing..." : "Confirm return"}
        </button>
      </form>
    </main>
  );
}
