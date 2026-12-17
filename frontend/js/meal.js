
document.addEventListener("DOMContentLoaded", () => {
  // =========================
  // User check
  // =========================

  const userId = localStorage.getItem("nutriTrackUserId");

  if (!userId) {
    window.location.href = "profile.html";
    return;
  }

  // =========================
  // HTML elements
  // =========================

  const methods = document.querySelectorAll(".input-method");

  const photoInput = document.getElementById("photoInput");
  const audioInput = document.getElementById("audioInput");
  const textInput = document.getElementById("textInput");

  const photoFile = document.getElementById("photoFile");
  const audioFile = document.getElementById("audioFile");
  const mealText = document.getElementById("mealText");

  const analyzeButton = document.getElementById("analyzeButton");
  const calculateButton = document.getElementById("calculateButton");
  const confirmSaveButton = document.getElementById("confirmSaveButton");

  const reviewSection = document.getElementById("reviewSection");
  const nutritionSection = document.getElementById("nutritionSection");
  const successSection = document.getElementById("mealSuccess");

  const foodItemsList = document.getElementById("foodItemsList");
  const nutritionItems = document.getElementById("nutritionItems");

  const inputError = document.getElementById("inputError");
  const reviewError = document.getElementById("reviewError");
  const nutritionError = document.getElementById("nutritionError");

  const detectionMessage = document.getElementById("detectionMessage");

  let selectedMethod = "photo";
  let detectedFoods = [];
  let previewFoods = [];

  // =========================
  // Helper functions
  // =========================

  function showMessage(element, message, type = "error") {
    if (!element) return;

    element.textContent = message;
    element.className = `message ${type}`;
  }

  function showError(element, message) {
    showMessage(element, message, "error");
  }

  function clearError(element) {
    if (!element) return;

    element.textContent = "";
    element.classList.add("hidden");
  }

  function setLoading(button, loading, loadingText, normalText) {
    button.disabled = loading;
    button.textContent = loading ? loadingText : normalText;
  }

  function showFilePreview(container, file) {
    if (!container) return;

    container.replaceChildren();

    const name = document.createElement("strong");
    name.textContent = file.name;

    const size = document.createElement("small");
    size.textContent =
      `${(file.size / 1024 / 1024).toFixed(2)} MB`;

    container.append(name, size);
    container.classList.remove("hidden");
  }

  // =========================
  // Choose input method
  // =========================

  methods.forEach(button => {
    button.addEventListener("click", () => {
      selectedMethod = button.dataset.method;

      methods.forEach(method => {
        method.classList.toggle("active", method === button);
      });

      photoInput.classList.toggle(
        "hidden",
        selectedMethod !== "photo"
      );

      audioInput.classList.toggle(
        "hidden",
        selectedMethod !== "audio"
      );

      textInput.classList.toggle(
        "hidden",
        selectedMethod !== "text"
      );

      clearError(inputError);
    });
  });

  // =========================
  // Photo preview
  // =========================

  photoFile.addEventListener("change", () => {
    clearError(inputError);

    if (photoFile.files[0]) {
      showFilePreview(
        document.getElementById("photoPreview"),
        photoFile.files[0]
      );
    }
  });

  // =========================
  // Audio preview
  // =========================

  audioFile.addEventListener("change", () => {
    clearError(inputError);

    if (audioFile.files[0]) {
      showFilePreview(
        document.getElementById("audioPreview"),
        audioFile.files[0]
      );
    }
  });

  // =========================
  // Analyze input
  // =========================

  analyzeButton.addEventListener("click", async (event) => {
    event.preventDefault();

    clearError(inputError);

    if (typeof API === "undefined") {
      showError(
        inputError,
        "API is not loaded. Check that api.js is connected."
      );
      return;
    }

    setLoading(
      analyzeButton,
      true,
      "Analyzing your meal...",
      "Analyze My Meal →"
    );

    try {
      let result;

      // -------------------------
      // Photo analysis
      // -------------------------

      if (selectedMethod === "photo") {
        const file = photoFile.files[0];

        if (!file) {
          throw new Error("Please choose a food photo first.");
        }

        showMessage(
          inputError,
          "Uploading image and analyzing...",
          "success"
        );

        result = await API.analyzeImage(file);

        console.log("Image API response:", result);

        if (!result || !result.food) {
          throw new Error(
            "The AI did not return a detected food."
          );
        }

        detectedFoods = [{
          name: result.food,
          alternatives: (result.alternatives || [])
            .map(item =>
              typeof item === "string" ? item : item.name
            )
            .filter(Boolean)
        }];
      }

      // -------------------------
      // Audio analysis
      // -------------------------

      else if (selectedMethod === "audio") {
        const file = audioFile.files[0];

        if (!file) {
          throw new Error(
            "Please choose an audio recording first."
          );
        }

        showMessage(
          inputError,
          "Analyzing your audio...",
          "success"
        );

        result = await API.analyzeAudio(file);

        detectedFoods = (result.food_items || []).map(item => ({
          name: item.food,
          alternatives: []
        }));
      }

      // -------------------------
      // Text analysis
      // -------------------------

      else {
        const text = mealText.value.trim();

        if (!text) {
          throw new Error(
            "Please describe your meal."
          );
        }

        showMessage(
          inputError,
          "Analyzing your text...",
          "success"
        );

        result = await API.analyzeText(text);

        detectedFoods = (result.food_items || []).map(item => ({
          name: item.food,
          alternatives: []
        }));
      }

      // -------------------------
      // Validate result
      // -------------------------

      if (!detectedFoods.length) {
        throw new Error(
          "No food items were detected. Please try again."
        );
      }

      // -------------------------
      // Display detected foods
      // -------------------------

      renderFoodItems();

      if (detectionMessage) {
        detectionMessage.textContent =
          result.message ||
          "Please review the detected food before confirming.";

        detectionMessage.classList.remove("hidden");
      }

      nutritionSection.classList.add("hidden");
      successSection.classList.add("hidden");

      reviewSection.classList.remove("hidden");

      clearError(inputError);

      reviewSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });

    } catch (error) {
      console.error("Meal analysis error:", error);

      showError(
        inputError,
        error.message || "Something went wrong."
      );

    } finally {
      setLoading(
        analyzeButton,
        false,
        "Analyzing your meal...",
        "Analyze My Meal →"
      );
    }
  });

  // =========================
  // Create food row
  // =========================

  function createFoodRow(food = {}) {
    const row = document.createElement("div");
    row.className = "food-item-row";

    const nameGroup = document.createElement("div");
    nameGroup.className = "food-name-group";

    const nameLabel = document.createElement("label");
    nameLabel.textContent = "Food Name";

    const nameInput = document.createElement("input");
    nameInput.type = "text";
    nameInput.className = "food-name-input";
    nameInput.placeholder = "Enter food name";
    nameInput.value = food.name || "";
    nameInput.required = true;

    nameGroup.append(nameLabel, nameInput);

    // AI alternatives

    if (food.alternatives && food.alternatives.length) {
      const alternativeLabel = document.createElement("small");
      alternativeLabel.textContent = "AI alternatives:";

      const alternativeSelect = document.createElement("select");
      alternativeSelect.className = "food-alternative-select";

      const defaultOption = document.createElement("option");
      defaultOption.value = "";
      defaultOption.textContent = "Keep detected food";

      alternativeSelect.append(defaultOption);

      food.alternatives.forEach(alternative => {
        const option = document.createElement("option");

        option.value = alternative;
        option.textContent = alternative;

        alternativeSelect.append(option);
      });

      alternativeSelect.addEventListener("change", () => {
        if (alternativeSelect.value) {
          nameInput.value = alternativeSelect.value;
        }
      });

      nameGroup.append(
        alternativeLabel,
        alternativeSelect
      );
    }

    // Quantity

    const quantityGroup = document.createElement("div");
    quantityGroup.className = "food-quantity-group";

    const quantityLabel = document.createElement("label");
    quantityLabel.textContent = "Quantity (grams)";

    const quantityInput = document.createElement("input");
    quantityInput.type = "number";
    quantityInput.className = "food-quantity-input";
    quantityInput.min = "0.1";
    quantityInput.step = "0.1";
    quantityInput.placeholder = "e.g. 150";
    quantityInput.required = true;

    quantityGroup.append(
      quantityLabel,
      quantityInput
    );

    // Remove button

    const removeButton = document.createElement("button");
    removeButton.type = "button";
    removeButton.className = "remove-food-button";
    removeButton.textContent = "Remove";

    removeButton.addEventListener("click", () => {
      row.remove();
    });

    row.append(
      nameGroup,
      quantityGroup,
      removeButton
    );

    return row;
  }

  // =========================
  // Render food items
  // =========================

  function renderFoodItems() {
    foodItemsList.replaceChildren();

    detectedFoods.forEach(food => {
      foodItemsList.append(
        createFoodRow(food)
      );
    });
  }

  // =========================
  // Add missing food manually
  // =========================

  document
    .getElementById("addFoodButton")
    .addEventListener("click", () => {
      foodItemsList.append(createFoodRow());
    });

  // =========================
  // Collect foods
  // =========================

  function collectFoods() {
    const rows = foodItemsList.querySelectorAll(
      ".food-item-row"
    );

    const foods = [];

    rows.forEach(row => {
      const name = row
        .querySelector(".food-name-input")
        .value.trim();

      const quantity = Number(
        row.querySelector(".food-quantity-input").value
      );

      if (
        !name ||
        !Number.isFinite(quantity) ||
        quantity <= 0
      ) {
        throw new Error(
          "Enter a valid food name and quantity greater than zero."
        );
      }

      foods.push({
        name,
        quantity_g: quantity
      });
    });

    if (!foods.length) {
      throw new Error("Please add at least one food item.");
    }

    return foods;
  }

  // =========================
  // Calculate nutrition
  // =========================

  calculateButton.addEventListener("click", async () => {
    clearError(reviewError);

    try {
      const foods = collectFoods();

      setLoading(
        calculateButton,
        true,
        "Calculating nutrition...",
        "Calculate Nutrition →"
      );

      const result = await API.previewMeal(foods);

      if (!result.success) {
        throw new Error(
          "Could not calculate meal nutrition."
        );
      }

      previewFoods = foods;

      renderNutrition(result);

      nutritionSection.classList.remove("hidden");

      nutritionSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });

    } catch (error) {
      showError(reviewError, error.message);

    } finally {
      setLoading(
        calculateButton,
        false,
        "Calculating nutrition...",
        "Calculate Nutrition →"
      );
    }
  });

  // =========================
  // Render nutrition
  // =========================

  function renderNutrition(result) {
    nutritionItems.replaceChildren();

    result.items.forEach(item => {
      const card = document.createElement("div");
      card.className = "nutrition-item-card";

      const details = document.createElement("div");
      details.className = "nutrition-item-details";

      const name = document.createElement("strong");
      name.textContent = item.name;

      const quantity = document.createElement("small");
      quantity.textContent = `${item.quantity_g} g`;

      details.append(name, quantity);

      const calories = document.createElement("strong");
      calories.className = "nutrition-item-calories";
      calories.textContent = `${item.calories} kcal`;

      card.append(details, calories);

      nutritionItems.append(card);
    });

    document.getElementById("totalCalories").textContent =
      Number(result.total.calories).toFixed(1);

    document.getElementById("totalProtein").textContent =
      `${Number(result.total.protein).toFixed(1)} g`;

    document.getElementById("totalCarbs").textContent =
      `${Number(result.total.carbs).toFixed(1)} g`;

    document.getElementById("totalFat").textContent =
      `${Number(result.total.fat).toFixed(1)} g`;
  }

  // =========================
  // Back to review
  // =========================

  document
    .getElementById("backToReviewButton")
    .addEventListener("click", () => {
      nutritionSection.classList.add("hidden");

      reviewSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    });

  // =========================
  // Confirm and save
  // =========================

  confirmSaveButton.addEventListener("click", async () => {
    clearError(nutritionError);

    try {
      const currentFoods = collectFoods();

      const unchanged =
        JSON.stringify(currentFoods) ===
        JSON.stringify(previewFoods);

      if (!unchanged) {
        throw new Error(
          "Your meal has changed. Please calculate nutrition again before saving."
        );
      }

      setLoading(
        confirmSaveButton,
        true,
        "Saving your meal...",
        "Confirm & Save"
      );

      const mealType =
        document.getElementById("mealType").value;

      const result = await API.saveMeal(
        userId,
        previewFoods,
        mealType
      );

      if (!result.success) {
        throw new Error(
          "The meal could not be saved."
        );
      }

      reviewSection.classList.add("hidden");
      nutritionSection.classList.add("hidden");
      successSection.classList.remove("hidden");

      successSection.scrollIntoView({
        behavior: "smooth",
        block: "center"
      });

    } catch (error) {
      showError(nutritionError, error.message);

    } finally {
      setLoading(
        confirmSaveButton,
        false,
        "Saving your meal...",
        "Confirm & Save"
      );
    }
  });

});
