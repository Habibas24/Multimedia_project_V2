
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("profileForm");
  const message = document.getElementById("profileMessage");
  const submitButton = document.getElementById("profileSubmit");

  if (!form) return;

  function showMessage(text, type) {
    message.textContent = text;
    message.className = `message ${type}`;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (!form.reportValidity()) return;

    const profileData = {
      name: document.getElementById("name").value.trim(),
      age: Number(document.getElementById("age").value),
      gender: document.getElementById("gender").value,
      height_cm: Number(document.getElementById("height").value),
      weight_kg: Number(document.getElementById("weight").value),
      activity_level: document.getElementById("activity").value,
      goal: document.getElementById("goal").value
    };

    if (
      !profileData.name ||
      profileData.age <= 0 ||
      profileData.height_cm <= 0 ||
      profileData.weight_kg <= 0
    ) {
      showMessage("Please enter valid profile information.", "error");
      return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Creating your profile...";

    try {
      const result = await API.createProfile(profileData);

      if (!result.success || !result.user_id) {
        throw new Error("Profile could not be created.");
      }

      localStorage.setItem("nutriTrackUserId", String(result.user_id));
      localStorage.setItem("nutriTrackUserName", profileData.name);

      showMessage("Your profile has been created successfully!", "success");

      window.location.assign(
        new URL("dashboard.html", window.location.href).href
      );

    } catch (error) {
      showMessage(error.message, "error");
      submitButton.disabled = false;
      submitButton.innerHTML = 'Create My Profile <span>→</span>';
    }
  });
});
