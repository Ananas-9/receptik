<template>
  <h4>Привіт, {{ user.username }}!</h4>
  <div class="row justify-content-center align-items-center">
    <div class="col-md-3 justify-content-center align-items-center">
      <img :src="user.avatar" v-if="user.avatar" alt="avatar" class="img-fluid rounded-circle" />
      <font-awesome-icon v-else icon="fa-solid fa-user" class="fallback-icon" />
    </div>
    <div class="col-md-9 justify-content-center align-items-center">
      <form @submit.prevent="handleChanges">
        <div class="mb-3">
          <label class="form-label">Ваш новий аватар</label>
          <input type="file" class="form-control" @change="handleFileChange" accept="image/*" />
        </div>
        <div class="mb-3">
          <label class="form-label">Ваш новий опис</label>
          <textarea rows="3" class="form-control" v-model="newDescription" />
        </div>
        <button type="submit" class="btn btn-primary">Зберегти</button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { jwtDecode } from "jwt-decode";
import { authService } from "../services/api";

const user = ref({
  username: "",
  avatar: "",
  description: "",
});

const selectedFile = ref(null);
const handleFileChange = (event) => {
  selectedFile.value = event.target.files[0];
};
const newDescription = ref("");
const handleChanges = async () => {
  const formData = new FormData();
  if (selectedFile.value) {
    formData.append("avatar", selectedFile.value);
  }
  if (newDescription.value !== user.value.description) {
    formData.append("description", newDescription.value);
  }
  if (Array.from(formData.keys()).length > 0) {
    try {
      const r = await authService.edit(formData);
      localStorage.setItem("token", r.data.access_token);
    } catch (e) {
      alert(e.response.data.message);
    }
  }
  window.location.reload();
};
onMounted(() => {
  const token = localStorage.getItem("token");
  user.value = jwtDecode(token);
  newDescription.value = user.value.description;
});
</script>

<style>
.fallback-icon {
  font-size: 150px;
}
.profile-img,
.fallback-icon {
  width: 150px;
  height: 150px;
  object-fit: cover;
}
</style>
