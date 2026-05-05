import axios from "axios";

const API_URL = "http://localhost:8000";

const api = axios.create({
  baseURL: API_URL,
});

// Add Authorization header if token exists
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authService = {
  login: (credentials) => {
    const params = new URLSearchParams();
    params.append("username", credentials.username);
    params.append("password", credentials.password);
    return api.post("/user/auth", params);
  },
  register: (userData) => api.post("/user/register", userData),
  getMe: () => api.get("/user/me"),
  edit: (data) => api.post(`/user/me`, data),
};

export const recipeService = {
  getAll: (page = 1) => api.get(`/recepts?page=${page}`),
  getById: (id) => api.get(`/recept/${id}`),
  getByUser: (username, page = 1) => api.get(`/recepts/user/${username}?page=${page}`),
  getMyRecipes: () => api.get("/user/my"),
  search: (params) => api.get("/recepts/search", { params }),
  create: (data) => api.post("/recept", data),
  delete: (id) => api.delete(`/recept/${id}`),
  like: (id) => api.post(`/recept/${id}/like`),
  dislike: (id) => api.delete(`/recept/${id}/like`),
  myLiked: (page = 1) => api.get(`/user/likes?page=${page}`),
  getComments: (id, page = 1) => api.get(`/recept/${id}/comments/?page=${page}`),
  createComment: (id, text, answerId = null) =>
    api.post(`/recept/${id}/comments`, { text: text, answer_id: answerId }),
};

export const ingredientService = {
  getAll: (name = "") => api.get(`/ingredient?name=${name}`),
  create: (data) => api.post("/ingredient", data),
  delete: (id) => api.delete(`/ingredient/${id}`),
};
