<template>
  <h2>Рецепти від {{ route.params.username }}</h2>
  <main>
    <div class="row">
      <div v-if="error" class="col-12 mb-3">
        <div class="alert alert-danger" role="alert">
          Трапилася помилка. Можливо користувача не існує.
        </div>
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
            <a class="page-link" href="#" @click.prevent="changePage(currentPage - 1)">Попередня</a>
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
            <a class="page-link" href="#" @click.prevent="changePage(currentPage + 1)">Наступна</a>
          </li>
        </ul>
      </nav>
    </div>
  </main>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { recipeService } from "../services/api";
import { useRoute, useRouter } from "vue-router";

const currentPage = ref(1);
const recipes = ref([]);
const route = useRoute();
const router = useRouter();
const error = ref(null);
const loadRecipes = async (page = 1) => {
  console.log(route);
  try {
    const res = await recipeService.getByUser(route.params.username, page);
    recipes.value = res.data;
  } catch (err) {
    error.value = err;
  }
};

const changePage = async (page) => {
  currentPage.value = page;
  router.push({ path: `/users/${route.params.username}`, query: { page: currentPage.value } });
  loadRecipes(currentPage.value);
};

onMounted(() => {
  console.log(route);
  if (route.query.page) {
    currentPage.value = parseInt(route.query.page);
  }
  loadRecipes(currentPage.value);
});
</script>
