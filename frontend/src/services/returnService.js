import { apiClient } from "./apiClient";

export const returnService = {
  list: (params = {}) => apiClient.get("/returns/", { params }).then((r) => r.data),
  process: (data) => apiClient.post("/returns/", data).then((r) => r.data),
};
