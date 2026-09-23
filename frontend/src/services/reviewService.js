import { apiClient } from "./apiClient";

export const reviewService = {
  list: (params = {}) => apiClient.get("/reviews/", { params }).then((r) => r.data),
  create: (data) => apiClient.post("/reviews/", data).then((r) => r.data),
  update: (id, data) => apiClient.patch(`/reviews/${id}/`, data).then((r) => r.data),
  remove: (id) => apiClient.delete(`/reviews/${id}/`),
  moderate: (id, isFlagged) => apiClient.post(`/reviews/${id}/moderate/`, { is_flagged: isFlagged }).then((r) => r.data),
};
