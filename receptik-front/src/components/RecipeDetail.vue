<template>
  <div v-if="recipe" class="card shadow-sm mt-4">
    <div
      class="card-header bg-primary text-white d-flex justify-content-between align-items-center"
    >
      <h2 class="mb-0">{{ recipe.title }}</h2>
      <button @click="likeRecipe" class="btn btn-secondary btn-sm" v-if="!recipe.is_liked">
        <font-awesome-icon icon="fa-regular fa-heart" class="me-1" /> Поставити вподобайку
        {{ recipe.total_likes }}
      </button>
      <button @click="dislikeRecipe" class="btn btn-secondary btn-sm" v-if="recipe.is_liked">
        <font-awesome-icon icon="fa-solid fa-heart" class="me-1" /> Забрати вподобайку
        {{ recipe.total_likes }}
      </button>
      <button
        @click="deleteRecipe"
        class="btn btn-danger btn-sm"
        v-if="recipe.author.username === user.username"
      >
        <font-awesome-icon icon="fa-solid fa-trash" class="me-1" />
      </button>
    </div>

    <div class="card-body">
      <div class="row">
        <div class="col-md-4 border-end">
          <img v-if="recipe.image" :src="recipe.image" class="img-fluid mb-3" alt="Recipe image" />
          <h4>Інгредієнти</h4>
          <ul class="list-group list-group-flush">
            <li
              v-for="(ing, index) in recipe.ingredients"
              :key="index"
              class="list-group-item d-flex justify-content-between align-items-center"
            >
              {{ ing.name }}
              <span class="badge bg-secondary rounded-pill">{{ ing.amount }}</span>
            </li>
          </ul>
          <hr />
          <h4>Поживна інформація</h4>
          <ul class="list-group list-group-flush">
            <li class="list-group-item d-flex justify-content-between align-items-center">
              Калорії
              <span class="badge bg-secondary rounded-pill">{{ recipe.total_nutrients.kcal }}</span>
            </li>
            <li class="list-group-item d-flex justify-content-between align-items-center">
              Вуглеводи
              <span class="badge bg-secondary rounded-pill">{{
                recipe.total_nutrients.carbs
              }}</span>
            </li>
            <li class="list-group-item d-flex justify-content-between align-items-center">
              Жири
              <span class="badge bg-secondary rounded-pill">{{ recipe.total_nutrients.fat }}</span>
            </li>
            <li class="list-group-item d-flex justify-content-between align-items-center">
              Вуглеводи
              <span class="badge bg-secondary rounded-pill">{{
                recipe.total_nutrients.protein
              }}</span>
            </li>
          </ul>
        </div>

        <div class="col-md-8">
          <router-link
            :to="'/users/' + recipe.author.username"
            class="badge rounded-pill text-bg-primary"
          >
            <img
              v-if="recipe.author.avatar"
              :src="recipe.author.avatar"
              alt="Author avatar"
              class="rounded-circle me-2"
              style="width: 24px; height: 24px; object-fit: cover"
            />
            <font-awesome-icon v-else icon="fa-solid fa-user" class="me-2" />
            <span>{{ recipe.author.username }}</span>
          </router-link>
          <h4>Інструкція</h4>
          <p class="recipe-text">{{ recipe.text }}</p>
        </div>
      </div>
    </div>

    <div class="card-footer text-muted">
      <router-link to="/" class="btn btn-outline-secondary">← Назад</router-link>
    </div>
  </div>

  <div v-else-if="error" class="alert alert-danger mt-4">
    {{ error }}
  </div>
  <div v-else class="text-center mt-5">
    <div class="spinner-border text-primary" role="status"></div>
    <p>Loading recipe...</p>
  </div>

  <div class="mt-4">
    <textarea
      rows="3"
      v-model="newCommentText"
      type="text"
      required
      class="form-control"
      placeholder="Написати коментар..."
    />
    <button @click="createComment" class="btn btn-primary mt-2">Відправити</button>
  </div>

  <div v-for="comment in comments.items">
    <div class="d-flex mb-3 p-3 border-start border-3 ps-4 bg-light rounded shadow-sm">
      <div class="flex-shrink-0 me-3">
        <router-link :to="'/users/' + comment.user.username">
          <img
            v-if="comment.user.avatar"
            :src="comment.user.avatar"
            class="rounded-circle"
            width="40"
            height="40"
            alt="User avatar"
          />
          <font-awesome-icon v-else icon="fa-solid fa-user" class="me-3" width="40" height="40" />
        </router-link>
      </div>

      <div class="w-100">
        <div class="d-flex justify-content-between align-items-center mb-1">
          <router-link :to="'/users/' + comment.user.username">
            <h6 class="mb-0 fw-bold">@{{ comment.user.username }}</h6>
          </router-link>
        </div>

        <p class="mb-2 text-secondary">{{ comment.text }}</p>

        <button class="btn btn-sm btn-outline-primary mb-3" @click="replyId = comment.id">
          Відповісти
        </button>
        <div v-if="replyId === comment.id" class="mt-2">
          <textarea
            required
            class="form-control"
            placeholder="Написати відповідь..."
            v-model="commentAnswerText"
            id="commentText"
            rows="3"
          ></textarea>
          <button class="btn btn-primary mt-3" @click="createCommentAnswer">Відправити</button>
        </div>
        <div v-if="comment.replies && comment.replies.length" class="mt-2">
          <div v-for="reply in comment.replies" class="ms-4">
            <div class="d-flex mb-3 p-3 border-start border-3 ps-4 bg-light rounded shadow-sm">
              <router-link :to="'/users/' + reply.user.username">
                <div class="flex-shrink-0 me-3">
                  <img
                    v-if="reply.user.avatar"
                    :src="reply.user.avatar"
                    class="rounded-circle"
                    width="40"
                    height="40"
                    alt="User avatar"
                  />
                  <font-awesome-icon
                    v-else
                    icon="fa-solid fa-user"
                    class="me-3"
                    width="40"
                    height="40"
                  />
                </div>
              </router-link>
              <div class="w-100">
                <div class="d-flex justify-content-between align-items-center mb-1">
                  <router-link :to="'/users/' + reply.user.username">
                    <h6 class="mb-0 fw-bold">@{{ reply.user.username }}</h6>
                  </router-link>
                </div>
                <p class="mb-2 text-secondary">{{ reply.text }}</p>

                <button class="btn btn-sm btn-outline-primary mb-3" @click="replyId = reply.id">
                  Відповісти
                </button>
                <div v-if="replyId === reply.id" class="mt-2">
                  <textarea
                    required
                    class="form-control"
                    placeholder="Написати відповідь..."
                    v-model="commentAnswerText"
                    id="commentText"
                    rows="3"
                  ></textarea>
                  <button class="btn btn-primary mt-3" @click="createCommentAnswer">
                    Відправити
                  </button>
                </div>
                <div v-for="reply2 in reply.replies" class="ms-4">
                  <div
                    class="d-flex mb-3 p-3 border-start border-3 ps-4 bg-light rounded shadow-sm"
                  >
                    <div class="flex-shrink-0 me-3">
                      <router-link :to="'/users/' + reply2.user.username">
                        <img
                          v-if="reply2.user.avatar"
                          :src="reply2.user.avatar"
                          class="rounded-circle"
                          width="40"
                          height="40"
                          alt="User avatar"
                        />
                        <font-awesome-icon
                          v-else
                          icon="fa-solid fa-user"
                          class="me-3"
                          width="40"
                          height="40"
                        />
                      </router-link>
                    </div>
                    <div class="w-100">
                      <div class="d-flex justify-content-between align-items-center mb-1">
                        <router-link :to="'/users/' + reply2.user.username">
                          <h6 class="mb-0 fw-bold">@{{ reply2.user.username }}</h6>
                        </router-link>
                      </div>
                      <p class="mb-2 text-secondary">{{ reply2.text }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <nav aria-label="Page navigation">
    <ul class="pagination justify-content-center">
      <li class="page-item" :class="{ disabled: currentPage === 1 }">
        <a class="page-link" :href="`?page=${currentPage - 1}`">Попередня</a>
      </li>
      <li
        class="page-item"
        v-for="page in comments.total_pages"
        :class="{ active: page === currentPage }"
      >
        <a class="page-link" :href="`?page=${page}`">{{ page }}</a>
      </li>
      <li class="page-item" :class="{ disabled: currentPage === comments.total_pages }">
        <a class="page-link" :href="`?page=${currentPage + 1}`">Наступна</a>
      </li>
    </ul>
  </nav>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { recipeService } from "@/services/api";
import { jwtDecode } from "jwt-decode";
const currentPage = ref(1);
const route = useRoute();
const router = useRouter();
const recipe = ref(null);
const error = ref(null);
const comments = ref([]);
const commentAnswerText = ref("");
const replyId = ref(null);
const user = ref({ username: "" });

const fetchRecipe = async () => {
  try {
    const response = await recipeService.getById(route.params.id);
    recipe.value = response.data;
  } catch (err) {
    error.value = "Цей рецепт не було знайдено.";
  }
};
const newCommentText = ref("");
const createComment = async (evn, answerId = null) => {
  if (newCommentText.value.trim().length === 0) return;
  try {
    await recipeService.createComment(route.params.id, newCommentText.value, answerId);
    newCommentText.value = "";
    fetchComments();
  } catch (err) {}
};
const createCommentAnswer = async (evn) => {
  if (commentAnswerText.value.trim().length === 0) return;
  try {
    await recipeService.createComment(route.params.id, commentAnswerText.value, replyId.value);
    commentAnswerText.value = "";
    fetchComments();
  } catch (err) {}
};
const fetchComments = async () => {
  try {
    const response = await recipeService.getComments(route.params.id, currentPage.value);
    comments.value = response.data;
  } catch (err) {}
};

const deleteRecipe = async () => {
  if (confirm("Are you sure you want to delete this delicious recipe?")) {
    try {
      await recipeService.delete(route.params.id);
      router.push("/");
    } catch (err) {
      alert("Error: You might not have permission to delete this.");
    }
  }
};

const likeRecipe = async () => {
  try {
    await recipeService.like(route.params.id);
    recipe.value.is_liked = true;
    recipe.value.total_likes += 1;
  } catch (err) {
    alert("Error: You might not have permission to like this recipe.");
  }
};
const dislikeRecipe = async () => {
  try {
    await recipeService.dislike(route.params.id);
    recipe.value.is_liked = false;
    recipe.value.total_likes -= 1;
  } catch (err) {
    alert("Error: You might not have permission to like this recipe.");
  }
};

onMounted(() => {
  if (localStorage.getItem("token")) {
    const token = localStorage.getItem("token");
    user.value = jwtDecode(token);
  }
  fetchRecipe();
  if (route.query.page) {
    currentPage.value = parseInt(route.query.page);
  }
  fetchComments();
});
</script>

<style scoped>
.recipe-text {
  white-space: pre-line;
  line-height: 1.6;
}
</style>
