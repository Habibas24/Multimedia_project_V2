
const API_BASE_URL = "http://127.0.0.1:8000";

async function apiRequest(endpoint, options = {}) {
  const isFormData = options.body instanceof FormData;

  const config = {
    ...options,
    headers: {
      ...(isFormData ? {} : { "Content-Type": "application/json" }),
      ...(options.headers || {})
    }
  };

  let response;

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, config);
  } catch (error) {
    throw new Error(
      "Cannot connect to the server. Make sure FastAPI is running."
    );
  }

  let data;

  try {
    data = await response.json();
  } catch {
    data = {};
  }

  if (!response.ok) {
    throw new Error(
      data.detail || data.message || `Request failed (${response.status})`
    );
  }

  return data;
}

const API = {
  createProfile(profileData) {
    return apiRequest("/profile", {
      method: "POST",
      body: JSON.stringify(profileData)
    });
  },

  analyzeImage(file) {
    const formData = new FormData();
    formData.append("file", file);

    return apiRequest("/analyze-image", {
      method: "POST",
      body: formData
    });
  },

  analyzeAudio(file) {
    const formData = new FormData();
    formData.append("file", file);

    return apiRequest("/analyze-audio", {
      method: "POST",
      body: formData
    });
  },

  analyzeText(text) {
    return apiRequest("/analyze-text", {
      method: "POST",
      body: JSON.stringify({ text })
    });
  },

  previewMeal(foods) {
    return apiRequest("/meals/preview", {
      method: "POST",
      body: JSON.stringify({ foods })
    });
  },

  saveMeal(userId, foods, mealType) {
    return apiRequest("/meals", {
      method: "POST",
      body: JSON.stringify({
        user_id: Number(userId),
        foods,
        meal_type: mealType
      })
    });
  },

  getDailySummary(userId) {
    return apiRequest(`/meals/${userId}/daily-summary`);
  },

  getMealHistory(userId) {
    return apiRequest(`/meals/${userId}/history`);
  }
};
