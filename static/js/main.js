document.addEventListener("DOMContentLoaded", () => {
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");

  if (navToggle && navLinks) {
    navToggle.addEventListener("click", () => {
      navLinks.classList.toggle("open");
    });
  }

  // Helper buttons on the Rule-Based Assistant page to fill example issues
  const exampleButtons = document.querySelectorAll("[data-fill-query]");
  const queryInput = document.getElementById("assistantQueryInput");

  exampleButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      if (queryInput) {
        queryInput.value = btn.getAttribute("data-fill-query") || "";
        queryInput.focus();
      }
    });
  });
});