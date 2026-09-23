import { useState } from "react";

/**
 * Simulated credit card input form for demo purposes.
 * In production, this would use Stripe Elements / PayPal SDK
 * to collect card details client-side without touching our backend.
 * For demo: formats card number, validates expiry & CVC, and
 * returns a simulated token string.
 */
export default function CreditCardInput({ onTokenReady }) {
  const [cardNumber, setCardNumber] = useState("");
  const [expiry, setExpiry] = useState("");
  const [cvc, setCvc] = useState("");
  const [cardName, setCardName] = useState("");

  const formatCardNumber = (value) => {
    const digits = value.replace(/\D/g, "").slice(0, 16);
    return digits.replace(/(\d{4})(?=\d)/g, "$1 ");
  };

  const formatExpiry = (value) => {
    const digits = value.replace(/\D/g, "").slice(0, 4);
    if (digits.length >= 2) return digits.slice(0, 2) + " / " + digits.slice(2);
    return digits;
  };

  const handleCardNumberChange = (e) => {
    const formatted = formatCardNumber(e.target.value);
    setCardNumber(formatted);
    notifyParent(formatted, expiry, cvc);
  };

  const handleExpiryChange = (e) => {
    const formatted = formatExpiry(e.target.value);
    setExpiry(formatted);
    notifyParent(cardNumber, formatted, cvc);
  };

  const handleCvcChange = (e) => {
    const val = e.target.value.replace(/\D/g, "").slice(0, 4);
    setCvc(val);
    notifyParent(cardNumber, expiry, val);
  };

  const notifyParent = (num, exp, cv) => {
    const digits = num.replace(/\s/g, "");
    if (digits.length >= 13 && exp.length >= 5 && cv.length >= 3) {
      onTokenReady(`sim_card_${digits.slice(-4)}_${Date.now()}`);
    } else {
      onTokenReady("");
    }
  };

  const getCardBrand = () => {
    const num = cardNumber.replace(/\s/g, "");
    if (num.startsWith("4")) return "💳 Visa";
    if (/^5[1-5]/.test(num) || /^2[2-7]/.test(num)) return "💳 Mastercard";
    if (num.startsWith("37") || num.startsWith("34")) return "💳 Amex";
    if (num.startsWith("6")) return "💳 Discover";
    return "💳";
  };

  return (
    <div className="card-input">
      <div className="card-input-header">
        <span className="card-brand">{getCardBrand()}</span>
        <span className="muted">🔒 Secure payment</span>
      </div>
      <label>
        Cardholder name
        <input
          type="text"
          placeholder="John Doe"
          value={cardName}
          onChange={(e) => setCardName(e.target.value)}
          required
        />
      </label>
      <label>
        Card number
        <input
          type="text"
          placeholder="1234 5678 9012 3456"
          value={cardNumber}
          onChange={handleCardNumberChange}
          maxLength={19}
          required
          className="card-number-input"
        />
      </label>
      <div className="card-input-row">
        <label>
          Expiry
          <input
            type="text"
            placeholder="MM / YY"
            value={expiry}
            onChange={handleExpiryChange}
            maxLength={7}
            required
          />
        </label>
        <label>
          CVC
          <input
            type="text"
            placeholder="123"
            value={cvc}
            onChange={handleCvcChange}
            maxLength={4}
            required
          />
        </label>
      </div>
    </div>
  );
}
