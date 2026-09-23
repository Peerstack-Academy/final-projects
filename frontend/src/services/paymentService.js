import { apiClient } from "./apiClient";

export const paymentService = {
  list: (params = {}) => apiClient.get("/payments/", { params }).then((r) => r.data),
  pay: (data) => apiClient.post("/payments/", data).then((r) => r.data),
  refund: (id) => apiClient.post(`/payments/${id}/refund/`).then((r) => r.data),
};
