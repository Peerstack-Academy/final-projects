import { apiClient } from "./apiClient";

export const reservationService = {
  list: (params = {}) => apiClient.get("/reservations/", { params }).then((r) => r.data),
  create: (data) => apiClient.post("/reservations/", data).then((r) => r.data),
  cancel: (id) => apiClient.post(`/reservations/${id}/cancel/`).then((r) => r.data),
};
