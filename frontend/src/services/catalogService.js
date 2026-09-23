import { apiClient } from "./apiClient";

export const catalogService = {
  listMovies: (params = {}) => apiClient.get("/movies/", { params }).then((r) => r.data),
  getMovie: (id) => apiClient.get(`/movies/${id}/`).then((r) => r.data),
  createMovie: (data) => apiClient.post("/movies/", data).then((r) => r.data),
  updateMovie: (id, data) => apiClient.patch(`/movies/${id}/`, data).then((r) => r.data),
  archiveMovie: (id) => apiClient.delete(`/movies/${id}/`),

  listGenres: (params = {}) => apiClient.get("/genres/", { params }).then((r) => r.data),
  createGenre: (data) => apiClient.post("/genres/", data).then((r) => r.data),

  listFormats: (params = {}) => apiClient.get("/movie-formats/", { params }).then((r) => r.data),
  createFormat: (data) => apiClient.post("/movie-formats/", data).then((r) => r.data),

  listAgeRatings: (params = {}) => apiClient.get("/age-ratings/", { params }).then((r) => r.data),
  createAgeRating: (data) => apiClient.post("/age-ratings/", data).then((r) => r.data),
};
