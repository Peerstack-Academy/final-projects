import { apiClient } from "./apiClient";

export const wishlistService = {
  list: () => apiClient.get("/wishlist/").then((r) => r.data),
  add: (movieId) => apiClient.post("/wishlist/", { movie: movieId }).then((r) => r.data),
  remove: (id) => apiClient.delete(`/wishlist/${id}/`),
};
