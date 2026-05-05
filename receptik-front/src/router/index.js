import { createRouter, createWebHistory } from "vue-router";

import RecipeListView from "../components/RecipeList.vue";
import RecipeDetailView from "../components/RecipeDetail.vue";
import RecipeCreateView from "../components/RecipeCreate.vue";
import LoginView from "../components/LoginPage.vue";
import UserPage from "../components/UserPage.vue";
import MyPage from "../components/MyPage.vue";
import MyLiked from "../components/MyLiked.vue";
import MyRecepies from "@/components/MyRecepies.vue";
import RegisterPage from "../components/RegistrationPage.vue";

const routes = [
  {
    path: "/",
    name: "home",
    component: RecipeListView,
  },
  {
    path: "/recipe/:id",
    name: "recipe-detail",
    component: RecipeDetailView,
    props: true,
  },
  {
    path: "/recipes/create",
    name: "recipe-create",
    component: RecipeCreateView,
    meta: { requiresAuth: true },
  },
  {
    path: "/login",
    name: "login",
    component: LoginView,
  },
  {
    path: "/users/:username",
    name: "userpage",
    component: UserPage,
    props: true,
  },
  {
    path: "/me",
    name: "mypage",
    component: MyPage,
    meta: { requiresAuth: true },
  },
  {
    path: "/me/likes",
    name: "mypage-likes",
    component: MyLiked,
    meta: { requiresAuth: true },
  },
  {
    path: "/me/recipes",
    name: "mypage-recipes",
    component: MyRecepies,
    meta: { requiresAuth: true },
  },
  {
    path: "/register",
    name: "register",
    component: RegisterPage,
    // Maps to POST /user/register
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

/**
 * Navigation Guard: Checks for token before accessing protected routes.
 * This aligns with the "security" definitions in your OpenAPI file.
 */
router.beforeEach((to, from, next) => {
  const isAuthenticated = !!localStorage.getItem("token");

  if (to.meta.requiresAuth && !isAuthenticated) {
    // If route requires auth and user isn't logged in, redirect to login
    next({ name: "login" });
  } else {
    next();
  }
});

export default router;
