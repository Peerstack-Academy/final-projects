import { apiClient } from "./apiClient";

export const rentalService = {
  list: (params = {}) => apiClient.get("/rentals/", { params }).then((r) => r.data),
  get: (id) => apiClient.get(`/rentals/${id}/`).then((r) => r.data),
  checkout: (items) => apiClient.post("/rentals/", { items }).then((r) => r.data),
  cancel: (id) => apiClient.post(`/rentals/${id}/cancel/`).then((r) => r.data),
};
