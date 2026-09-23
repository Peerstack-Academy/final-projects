import { apiClient } from "./apiClient";

export const staffService = {
  list: (params = {}) => apiClient.get("/staff/", { params }).then((r) => r.data),
  get: (id) => apiClient.get(`/staff/${id}/`).then((r) => r.data),
  create: (data) => apiClient.post("/staff/", data).then((r) => r.data),
};
