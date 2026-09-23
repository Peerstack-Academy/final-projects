import { apiClient } from "./apiClient";

export const inventoryService = {
  listBranches: (params = {}) => apiClient.get("/branches/", { params }).then((r) => r.data),
  createBranch: (data) => apiClient.post("/branches/", data).then((r) => r.data),

  listCopies: (params = {}) => apiClient.get("/movie-copies/", { params }).then((r) => r.data),
  createCopy: (data) => apiClient.post("/movie-copies/", data).then((r) => r.data),
  setCopyStatus: (id, status) => apiClient.post(`/movie-copies/${id}/set-status/`, { status }).then((r) => r.data),

  listPrices: (params = {}) => apiClient.get("/rental-prices/", { params }).then((r) => r.data),
  createPrice: (data) => apiClient.post("/rental-prices/", data).then((r) => r.data),
};
