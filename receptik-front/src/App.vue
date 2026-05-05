<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
    <div class="container">
      <router-link class="navbar-brand" to="/">Книга рецептів</router-link>
      <div class="navbar-nav">
        <router-link class="nav-link" to="/recipes/create">Cтворити рецепт</router-link>
        <router-link v-if="!isLoggedIn" class="nav-link" to="/login">Зайти в аккаунт</router-link>
        <div v-else class="nav-item dropdown">
          <a
            class="nav-link dropdown-toggle d-flex align-items-center"
            href="#"
            role="button"
            data-bs-toggle="dropdown"
            aria-expanded="false"
          >
            <img
              v-if="decodedToken.avatar"
              :src="decodedToken.avatar"
              alt="avatar"
              class="rounded-circle me-2"
              style="width: 24px; height: 24px; object-fit: cover"
            />
            <font-awesome-icon v-else icon="fa-solid fa-user" class="me-2" />
            <span>{{ decodedToken.username }}</span>
          </a>

          <ul class="dropdown-menu dropdown-menu-end">
            <li><h6 class="dropdown-header">Мій профіль</h6></li>
            <li><router-link class="dropdown-item" to="/me/likes">Мої вподобання</router-link></li>
            <li><router-link class="dropdown-item" to="/me/recipes">Мої рецепти</router-link></li>
            <li><router-link class="dropdown-item" to="/me">Змінити профіль</router-link></li>
            <li><hr class="dropdown-divider" /></li>
            <li>
              <a class="dropdown-item text-danger" href="#" @click.prevent="logout">Вийти</a>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </nav>
  <div class="container">
    <router-view />
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { jwtDecode } from "jwt-decode";
import "bootstrap";
const isLoggedIn = ref(!!localStorage.getItem("token"));
const router = useRouter();
const decodedToken = ref({
  username: "",
  avatar: "",
  email: " ",
});
onMounted(() => {
  if (isLoggedIn.value) {
    const token = localStorage.getItem("token");
    decodedToken.value = jwtDecode(token);
  }
});

const logout = () => {
  localStorage.removeItem("token");
  isLoggedIn.value = false;
  router.push("/login");
};
</script>

<style>
@import "bootstrap/dist/css/bootstrap.min.css";
</style>
