document.addEventListener("DOMContentLoaded", () => {
  const alerts = document.querySelectorAll(".alert");
  alerts.forEach((alert) => {
    setTimeout(() => {
      alert.style.opacity = "0";
      alert.style.transform = "translateX(20px)";
      alert.style.transition = "all 0.3s ease";
      setTimeout(() => alert.remove(), 300);
    }, 4000);
  });

  const currentPath = window.location.pathname;
  document.querySelectorAll(".nav-links a").forEach((link) => {
    if (link.getAttribute("href") === currentPath) {
      link.classList.add("active");
    }
  });

  const namePattern = /^[A-Za-z]+(?: [A-Za-z]+)*$/;
  const usernamePattern = /^[a-zA-Z][a-zA-Z0-9_]*$/;

  function showFieldError(input, message) {
    let error = input.parentElement.querySelector(".field-error");
    if (!error) {
      error = document.createElement("span");
      error.className = "field-error";
      input.parentElement.appendChild(error);
    }
    error.textContent = message;
    input.classList.add("field-invalid");
  }

  function clearFieldError(input) {
    const error = input.parentElement.querySelector(".field-error");
    if (error) error.remove();
    input.classList.remove("field-invalid");
  }

  function validateNameInput(input) {
    const value = input.value.trim();
    if (!value) {
      showFieldError(input, "Full name is required.");
      return false;
    }
    if (!namePattern.test(value)) {
      showFieldError(input, "Name may only contain letters and spaces.");
      return false;
    }
    clearFieldError(input);
    return true;
  }

  function validateUsernameInput(input) {
    const value = input.value.trim();
    if (!value) {
      showFieldError(input, "Username is required.");
      return false;
    }
    if (/\s/.test(value)) {
      showFieldError(input, "Username cannot contain spaces.");
      return false;
    }
    if (/^\d/.test(value)) {
      showFieldError(input, "Username cannot start with a number.");
      return false;
    }
    if (!usernamePattern.test(value)) {
      showFieldError(input, "Username must start with a letter and use only letters, numbers, or underscores.");
      return false;
    }
    clearFieldError(input);
    return true;
  }

  const registerForm = document.getElementById("register-form");
  if (registerForm) {
    const nameInput = document.getElementById("name");
    const usernameInput = document.getElementById("username");

    nameInput.addEventListener("input", () => validateNameInput(nameInput));
    usernameInput.addEventListener("input", () => validateUsernameInput(usernameInput));

    registerForm.addEventListener("submit", (event) => {
      const nameValid = validateNameInput(nameInput);
      const usernameValid = validateUsernameInput(usernameInput);
      if (!nameValid || !usernameValid) {
        event.preventDefault();
      }
    });
  }
});
