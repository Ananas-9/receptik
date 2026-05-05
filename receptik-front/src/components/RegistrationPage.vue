<template>
  <div>
    <div class="row justify-content-center mt-5">
      <div class="col-md-4">
        <div class="card shadow">
          <div class="card-body">
            <h3 class="card-title text-center mb-4">Вхід в систему</h3>

            <form @submit.prevent="handleLogin">
              <div class="mb-3">
                <label for="email" class="form-label">Електронна пошта</label>
                <input
                  v-model="credentials.email"
                  type="email"
                  class="form-control"
                  id="email"
                  required
                />
              </div>
              <div class="mb-3">
                <label for="username" class="form-label">Нікнейм</label>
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
              <div class="mb-3">
                <label for="confirm_password" class="form-label">Повторіть пароль</label>
                <input
                  v-model="credentials.confirm_password"
                  type="password"
                  class="form-control"
                  id="confirm_password"
                  required
                />
              </div>
              <div v-if="loginError" class="alert alert-danger py-2">
                {{ loginError }}
              </div>
              <div class="mb-3">
                <label class="form-label">Ваш аватар</label>
                <input
                  type="file"
                  class="form-control"
                  @change="handleFileChange"
                  accept="image/*"
                />
              </div>
              <button type="submit" class="btn btn-primary w-100 mb-3" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                Реєстрація
              </button>
            </form>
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
const selectedFile = ref(null);
const handleFileChange = (event) => {
  selectedFile.value = event.target.files[0];
};
const credentials = reactive({
  email: "",
  username: "",
  password: "",
  confirm_password: "",
});
const validateEmail = () => {
  var re =
    /^(([^<>()\[\]\\.,;:\s@"]+(\.[^<>()\[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/;
  return re.test(credentials.email);
};
const handleLogin = async () => {
  loading.value = true;
  loginError.value = "";
  if (credentials.password !== credentials.confirm_password) {
    loginError.value = "Passwords do not match.";
    loading.value = false;
    return;
  }
  try {
    const formData = new FormData();
    formData.append("email", credentials.email);
    formData.append("username", credentials.username);
    formData.append("password", credentials.password);
    if (selectedFile.value) {
      formData.append("avatar", selectedFile.value);
    }
    const response = await authService.register(formData);
    router.push("/login").then(() => {
      window.location.reload();
    });
  } catch (err) {
    loginError.value = "Invalid username or password. Please try again.";
  } finally {
    loading.value = false;
  }
};
</script>
