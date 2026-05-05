<template>
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h2>Список рецептів</h2>
  </div>

  <div class="row">
    <aside class="col-lg-3 col-md-12 mb-4">
      <div class="card shadow-sm">
        <div class="card-body">
          <h5 class="card-title mb-3">Фільтри</h5>
          <form @change="searchRecipes" @submit.prevent="searchRecipes">
            <div class="mb-4">
              <label class="form-label fw-bold">Пошук</label>
              <input
                v-model="filters.search_name"
                class="form-control"
                placeholder="Назва, інгредієнт, автор..."
                @input="searchRecipes"
              />
            </div>
            <label class="form-label fw-bold">Калорійність</label>
            <div class="input-group mb-3">
              <span class="input-group-text">від</span>
              <input
                type="text"
                class="form-control"
                v-model="filters.min_kcal"
                placeholder="Калорійність"
                aria-label="min_kcal"
              />
              <span class="input-group-text">до</span>
              <input
                type="text"
                class="form-control"
                v-model="filters.max_kcal"
                placeholder="Калорійність"
                aria-label="max_kcal"
              />
            </div>
            <label class="form-label fw-bold">Білки</label>
            <div class="input-group mb-3">
              <span class="input-group-text">від</span>
              <input
                type="text"
                class="form-control"
                v-model="filters.min_protein"
                placeholder="Білки"
                aria-label="min_protein"
              />
              <span class="input-group-text">до</span>
              <input
                type="text"
                class="form-control"
                v-model="filters.max_protein"
                placeholder="Білки"
                aria-label="max_protein"
              />
            </div>
            <label class="form-label fw-bold">Вуглеводи</label>
            <div class="input-group mb-3">
              <span class="input-group-text">від</span>
              <input
                type="text"
                class="form-control"
                v-model="filters.min_carbs"
                placeholder="Вуглеводи"
                aria-label="min_carbs"
              />
              <span class="input-group-text">до</span>
              <input
                type="text"
                class="form-control"
                v-model="filters.max_carbs"
                placeholder="Вуглеводи"
                aria-label="max_carbs"
              />
            </div>

            <button class="btn btn-outline-secondary btn-sm w-100" @click="resetFilters">
              Скинути фільтри
            </button>
          </form>
        </div>
      </div>
    </aside>

    <main class="col-lg-9">
      <div class="row">
        <div v-if="recipes.items.length === 0" class="col-12 text-center py-5">
          <p class="text-muted">Рецептів не знайдено</p>
        </div>

        <div v-for="recipe in recipes.items" :key="recipe.id" class="col-12 mb-3">
          <router-link :to="'/recipe/' + recipe.id" class="text-decoration-none text-dark">
            <div class="card h-100 recipe-card shadow-sm">
              <div class="row g-0">
                <div class="col-md-4" v-if="recipe.image">
                  <img
                    :src="recipe.image"
                    class="img-fluid rounded-start h-100 object-fit-cover"
                    :alt="recipe.title"
                  />
                </div>
                <div :class="recipe.image ? 'col-md-8' : 'col-12'">
                  <div class="card-body">
                    <h5 class="card-title">{{ recipe.title }}</h5>
                    <p class="card-text">
                      <small
                        class="text-muted"
                        v-for="(ingredient, index) in recipe.ingredients"
                        :key="index"
                      >
                        {{ ingredient }}<span v-if="index < recipe.ingredients.length - 1">, </span>
                      </small>
                    </p>

                    <div class="d-flex justify-content-start gap-4 mt-3">
                      <span class="text-muted">
                        <font-awesome-icon icon="fa-regular fa-heart" class="me-1 text-danger" />
                        {{ recipe.total_likes }}
                      </span>
                      <span class="text-muted">
                        <font-awesome-icon icon="fa-solid fa-comment" class="me-1 text-primary" />
                        {{ recipe.total_comments }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </router-link>
        </div>
        <nav aria-label="Page navigation" class="mt-4">
          <ul class="pagination justify-content-center">
            <li class="page-item" :class="{ disabled: currentPage === 1 }">
              <a class="page-link" href="#" @click.prevent="changePage(currentPage - 1)"
                >Previous</a
              >
            </li>
            <li
              class="page-item"
              v-for="page in recipes.total_pages"
              :key="page"
              :class="{ active: page === currentPage }"
            >
              <a class="page-link" href="#" @click.prevent="changePage(page)">{{ page }}</a>
            </li>

            <li class="page-item" :class="{ disabled: currentPage === recipes.total_pages }">
              <a class="page-link" href="#" @click.prevent="changePage(currentPage + 1)">Next</a>
            </li>
          </ul>
        </nav>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from "vue";
import { recipeService } from "@/services/api";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();

const recipes = ref({ items: [], total_pages: 1, current_page: 1 });
const filters = ref({
  search_name: "",
  min_kcal: 0,
  max_kcal: null,
  min_protein: 0,
  max_protein: null,
  min_fat: 0,
  max_fat: null,
  min_carbs: 0,
  max_carbs: null,
});
const currentPage = ref(1);

const loadRecipes = async (page = 1) => {
  const res = await recipeService.getAll(page);
  recipes.value = res.data;
};

const changePage = async (page) => {
  if (page < 1 || page > recipes.value.total_pages) return;
  currentPage.value = page;
  if (route.query.filters) {
    router.push({ path: "", query: { page: currentPage.value, filters: route.query.filters } });
    searchRecipes();
  } else {
    router.push({ path: "", query: { page: currentPage.value } });
    loadRecipes(currentPage.value);
  }
};

const searchRecipes = async () => {
  let localFilters = { ...filters.value };
  if (localFilters.search_name.length < 3) {
    localFilters.search_name = "";
  }
  if (localFilters.min_kcal < 0 || localFilters.min_kcal == "") localFilters.min_kcal = 0;
  if (localFilters.min_protein < 0 || localFilters.min_protein == "") localFilters.min_protein = 0;
  if (localFilters.min_fat < 0 || localFilters.min_fat == "") localFilters.min_fat = 0;
  if (localFilters.min_carbs < 0 || localFilters.min_carbs == "") localFilters.min_carbs = 0;
  if (
    JSON.stringify(localFilters) ===
    JSON.stringify({
      search_name: "",
      min_kcal: 0,
      max_kcal: null,
      min_protein: 0,
      max_protein: null,
      min_fat: 0,
      max_fat: null,
      min_carbs: 0,
      max_carbs: null,
    })
  ) {
    router.push({ path: "", query: { page: currentPage.value } });
    loadRecipes(currentPage.value);
    return;
  }
  router.push({
    path: "",
    query: { page: currentPage.value, filters: JSON.stringify(localFilters) },
  });

  const res = await recipeService.search({ ...localFilters, page: currentPage.value });
  recipes.value = res.data;
};

const resetFilters = () => {
  filters.value = {
    search_name: "",
    min_kcal: 0,
    max_kcal: null,
    min_protein: 0,
    max_protein: null,
    min_fat: 0,
    max_fat: null,
    min_carbs: 0,
    max_carbs: null,
  };
  searchRecipes();
};

onMounted(() => {
  if (route.query.page) {
    currentPage.value = parseInt(route.query.page);
  }
  if (route.query.filters) {
    filters.value = JSON.parse(route.query.filters);
    searchRecipes();
  } else {
    loadRecipes(currentPage.value);
  }
});
</script>
