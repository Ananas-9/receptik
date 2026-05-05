<template>
  <div>
    <div class="row justify-content-center mt-5">
      <div class="col-md-4">
        <div class="card shadow">
          <div class="card-body">
            <h3 class="card-title text-center mb-4">Вхід в систему</h3>
            <form @submit.prevent="handleLogin">
              <div class="mb-3">
                <label for="username" class="form-label">Електронна пошта</label>
                <input
                  v-model="credentials.username"
                  type="text"
                  class="form-control"
                  id="username"
                  required
                />
              </div>
              <div class="mb-3">
                <label for="password" class="form-label">Пароль</label>
                <input
                  v-model="credentials.password"
                  type="password"
                  class="form-control"
                  id="password"
                  required
                />
              </div>
              <div v-if="loginError" class="alert alert-danger py-2">
                {{ loginError }}
              </div>
              <button type="submit" class="btn btn-primary w-100 mb-3" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                Вхід
              </button>
            </form>
            <div class="text-center">
              <p class="small text-muted">
                Немає акаунту? Не проблема:
                <router-link to="/register">Зареєструватися</router-link>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from "vue";
import { useRouter } from "vue-router";
import { authService } from "@/services/api";

const router = useRouter();
const loading = ref(false);
const loginError = ref("");

const credentials = reactive({
  username: "",
  password: "",
});

const handleLogin = async () => {
  loading.value = true;
  loginError.value = "";

  try {
    const response = await authService.login(credentials);
    localStorage.setItem("token", response.data.access_token);
    router.push("/").then(() => {
      window.location.reload();
    });
  } catch (err) {
    loginError.value = "Invalid username or password. Please try again.";
  } finally {
    loading.value = false;
  }
};
</script>
