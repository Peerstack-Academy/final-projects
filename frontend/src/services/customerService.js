import { apiClient } from "./apiClient";

export const customerService = {
  list: (params = {}) => apiClient.get("/customers/", { params }).then((r) => r.data),
  get: (id) => apiClient.get(`/customers/${id}/`).then((r) => r.data),
  create: (data) => apiClient.post("/customers/", data).then((r) => r.data),
  update: (id, data) => apiClient.patch(`/customers/${id}/`, data).then((r) => r.data),
};
