const TONE_BY_STATUS = {
  AVAILABLE: "success", ACTIVE: "success", SUCCEEDED: "success", RETURNED: "success", PUBLISHED: "success",
  RESERVED: "warning", PENDING_PAYMENT: "warning", PENDING: "warning", RENTED: "info",
  OVERDUE: "danger", DAMAGED: "danger", LOST: "danger", FAILED: "danger", CANCELLED: "neutral",
  EXPIRED: "neutral", ARCHIVED: "neutral", REFUNDED: "neutral", DRAFT: "neutral",
};

export default function StatusBadge({ status }) {
  const tone = TONE_BY_STATUS[status] || "neutral";
  return <span className={`badge badge-${tone}`}>{status.replace(/_/g, " ")}</span>;
}
