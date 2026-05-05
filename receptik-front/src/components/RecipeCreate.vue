<template>
  <div class="max-width-600 mx-auto">
    <h3>Створити новий рецепт</h3>
    <form @submit.prevent="submitRecipe">
      <div class="mb-3">
        <label class="form-label">Назва</label>
        <input v-model="form.title" class="form-control" required />
      </div>
      <div class="mb-3">
        <label class="form-label">Інструкції</label>
        <textarea v-model="form.text" class="form-control" rows="4" required></textarea>
      </div>

      <h5>Інгредієнти</h5>
      <div
        v-for="(item, index) in form.ingredients"
        :key="index"
        class="row mb-2 align-items-center"
      >
        <div class="col-7">
          <span class="form-control bg-light">{{ item.name }}</span>
        </div>
        <div class="col-3">
          <input v-model="item.amount" type="number" class="form-control" placeholder="К-сть" />
        </div>
        <div class="col-2">
          <button
            @click="form.ingredients.splice(index, 1)"
            type="button"
            class="btn btn-outline-danger"
          >
            &times;
          </button>
        </div>
      </div>

      <button @click="openModal" type="button" class="btn btn-sm btn-secondary mb-3">
        + Додати інгредієнт
      </button>

      <div class="mb-3">
        <label class="form-label">Картинка рецепту</label>
        <input type="file" class="form-control" @change="handleFileChange" accept="image/*" />
      </div>

      <button type="submit" class="btn btn-success d-block w-100">Зберегти рецепт</button>
    </form>

    <div
      v-if="isModalOpen"
      class="modal fade show d-block"
      tabindex="-1"
      style="background: rgba(0, 0, 0, 0.5)"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Пошук інгредієнта</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body">
            <input
              v-model="searchQuery"
              @input="handleSearch"
              type="text"
              class="form-control"
              placeholder="Введіть мінімум 2 літери..."
              ref="searchInput"
            />

            <div class="list-group mt-2" v-if="searchResults.length > 0">
              <button
                v-for="ing in searchResults"
                :key="ing.id"
                @click="selectIngredient(ing)"
                class="list-group-item list-group-item-action"
              >
                {{ ing.name }} - {{ ing.kcal }} кКал / {{ ing.protein }} г білків / {{ ing.fat }} г
                жирів / {{ ing.carbs }} г вуглеводів
              </button>
            </div>

            <div v-else-if="searchQuery.length >= 2 && !isLoading" class="mt-3 text-center">
              <p class="text-muted">
                Нічого не знайдено. Створіть новий інгредієнт "{{ searchQuery }}"
              </p>
              <label class="form-label" for="newIngredientKcal">Калорійність</label>
              <input
                type="number"
                v-model="newIngredientKcal"
                id="newIngredientKcal"
                placeholder="Калорійність"
                class="form-control mb-2"
              />
              <label class="form-label" for="newIngredientProtein">Білки</label>
              <input
                type="number"
                v-model="newIngredientProtein"
                id="newIngredientProtein"
                placeholder="Білки"
                class="form-control mb-2"
              />
              <label class="form-label" for="newIngredientFat">Жири</label>
              <input
                type="number"
                v-model="newIngredientFat"
                id="newIngredientFat"
                placeholder="Жири"
                class="form-control mb-2"
              />
              <label class="form-label" for="newIngredientCarbs">Вуглеводи</label>
              <input
                type="number"
                v-model="newIngredientCarbs"
                placeholder="Вуглеводи"
                class="form-control mb-2"
              />
              <button @click="createNewIngredient" type="button" class="btn btn-primary btn-sm">
                Створити інгредієнт "{{ searchQuery }}"
              </button>
            </div>

            <div v-if="isLoading" class="text-center mt-2">
              <div class="spinner-border spinner-border-sm text-secondary"></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from "vue";
import { recipeService, ingredientService } from "@/services/api";
import { useRouter } from "vue-router";

const router = useRouter();

// Основна форма
const form = ref({
  title: "",
  text: "",
  ingredients: [],
});
const selectedFile = ref(null);

const newIngredientKcal = ref(0);
const newIngredientProtein = ref(0);
const newIngredientFat = ref(0);
const newIngredientCarbs = ref(0);

const isModalOpen = ref(false);
const searchQuery = ref("");
const searchResults = ref([]);
const isLoading = ref(false);
const searchInput = ref(null);

const handleFileChange = (event) => {
  selectedFile.value = event.target.files[0];
};

// Модальне вікно
const openModal = () => {
  isModalOpen.value = true;
  searchQuery.value = "";
  searchResults.value = [];
  nextTick(() => searchInput.value?.focus());
};

const closeModal = () => {
  isModalOpen.value = false;
};
let debounceTimeout = null;
const handleSearch = () => {
  clearTimeout(debounceTimeout);
  if (searchQuery.value.length < 2) {
    searchResults.value = [];
    return;
  }
  isLoading.value = true;
  debounceTimeout = setTimeout(async () => {
    try {
      const res = await ingredientService.getAll(searchQuery.value);
      searchResults.value = res.data;
    } catch (err) {
      console.error("Помилка пошуку:", err);
    } finally {
      isLoading.value = false;
    }
  }, 400);
};

// Вибір інгредієнта
const selectIngredient = (ing) => {
  form.value.ingredients.push({
    id: ing.id,
    name: ing.name,
    amount: 1,
  });
  closeModal();
};

// Створення нового інгредієнта
const createNewIngredient = async () => {
  try {
    isLoading.value = true;
    const res = await ingredientService.create({
      name: searchQuery.value,
      kcal: newIngredientKcal.value,
      protein: newIngredientProtein.value,
      fat: newIngredientFat.value,
      carbs: newIngredientCarbs.value,
    });
    selectIngredient(res.data);
  } catch (err) {
    alert("Не вдалося створити інгредієнт");
  } finally {
    isLoading.value = false;
  }
};

const submitRecipe = async () => {
  try {
    const formData = new FormData();
    formData.append("title", form.value.title);
    formData.append("text", form.value.text);
    if (selectedFile.value) {
      formData.append("image", selectedFile.value);
    }
    const ingredientsData = form.value.ingredients.map((i) => ({
      id: i.id,
      amount: i.amount,
    }));

    formData.append("ingredients", JSON.stringify(ingredientsData));

    await recipeService.create(formData);
    router.push("/");
  } catch (err) {
    alert("Помилка при збереженні. Перевірте авторизацію.");
  }
};
</script>

<style scoped>
.max-width-600 {
  max-width: 600px;
}
/* Проста стилізація для модалки, якщо не підключено JS Bootstrap */
.modal.d-block {
  display: block;
  background: rgba(0, 0, 0, 0.5);
}
</style>
