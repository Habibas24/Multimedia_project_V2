
document.addEventListener("DOMContentLoaded", async () => {
  const userId = localStorage.getItem("nutriTrackUserId");
  const userName = localStorage.getItem("nutriTrackUserName");

  const message = document.getElementById("dashboardMessage");

  if (!userId) {
    window.location.href = "profile.html";
    return;
  }

  document.getElementById("userName").textContent =
    userName || "there";

  function showMessage(text) {
    message.textContent = text;
    message.className = "message error";
  }

  function formatNumber(value) {
    return Number(value || 0).toLocaleString("en-US", {
      maximumFractionDigits: 1
    });
  }

  function displaySummary(summary) {
    const calories = Number(summary.calories || 0);
    const goal = Number(summary.calorie_goal || 0);
    const remaining = Number(summary.remaining_calories || 0);

    document.getElementById("consumedCalories").textContent =
      formatNumber(calories);

    document.getElementById("calorieGoal").textContent =
      `Goal: ${formatNumber(goal)} kcal`;

    document.getElementById("remainingCalories").textContent =
      `${formatNumber(remaining)} kcal remaining`;

    const percentage = goal > 0
      ? Math.min((calories / goal) * 100, 100)
      : 0;

    document.getElementById("calorieProgressBar").style.width =
      `${percentage}%`;

    document.getElementById("caloriePercentage").textContent =
      `${Math.round(percentage)}%`;

    document.getElementById("proteinValue").textContent =
      formatNumber(summary.protein);

    document.getElementById("carbsValue").textContent =
      formatNumber(summary.carbs);

    document.getElementById("fatValue").textContent =
      formatNumber(summary.fat);

    document.getElementById("mealsCount").textContent =
      formatNumber(summary.meals_count);
  }

  function displayHistory(meals) {
    const container = document.getElementById("mealHistory");

    if (!meals || meals.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">🍽️</div>
          <h3>No meals recorded yet</h3>
          <p>Your saved meals will appear here.</p>
          <a href="meal.html" class="btn btn-primary">
            Add Your First Meal
          </a>
        </div>
      `;
      return;
    }

    container.innerHTML = meals.map(meal => {
      const items = Array.isArray(meal.items)
        ? meal.items
        : [];

      const names = items
        .map(item => escapeHTML(item.name))
        .join(", ");

      const mealType = escapeHTML(
        meal.meal_type || "other"
      );

      const date = meal.created_at
        ? new Date(meal.created_at.replace(" ", "T") + "Z")
            .toLocaleString()
        : "";

      return `
        <article class="history-card">
          <div class="history-meal-icon">🍴</div>

          <div class="history-details">
            <h3>${capitalize(mealType)}</h3>
            <p>${names || "Meal items"}</p>
            <small>${escapeHTML(date)}</small>
          </div>

          <strong class="history-calories">
            ${formatNumber(meal.total_calories)} kcal
          </strong>
        </article>
      `;
    }).join("");
  }

  function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#039;"
    })[character]);
  }

  function capitalize(value) {
    return value.charAt(0).toUpperCase() + value.slice(1);
  }

  try {
    const [summaryResult, historyResult] = await Promise.all([
      API.getDailySummary(userId),
      API.getMealHistory(userId)
    ]);

    if (!summaryResult.success) {
      throw new Error("Could not load daily summary.");
    }

    displaySummary(summaryResult.summary);
    displayHistory(historyResult.meals);

  } catch (error) {
    showMessage(error.message);
  }

  document.getElementById("logoutButton").addEventListener("click", () => {
    localStorage.removeItem("nutriTrackUserId");
    localStorage.removeItem("nutriTrackUserName");
    window.location.href = "index.html";
  });
});
