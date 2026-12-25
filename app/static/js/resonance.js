document.addEventListener("DOMContentLoaded", () => {
  const toggleBtn = document.getElementById("mobile-menu-toggle");
  const drawer = document.getElementById("mobile-nav-drawer");

  if (toggleBtn && drawer) {
    toggleBtn.addEventListener("click", () => {
      const isOpen = drawer.classList.toggle("is-open");
      toggleBtn.setAttribute("aria-expanded", String(isOpen));
    });
  }

  // Demo credential autofill helper on login screen
  const demoFillBtn = document.getElementById("fill-demo-credentials");
  if (demoFillBtn) {
    demoFillBtn.addEventListener("click", () => {
      const emailInput = document.getElementById("email");
      const passwordInput = document.getElementById("password");
      if (emailInput && passwordInput) {
        emailInput.value = "demo@resonance.pet";
        passwordInput.value = "Resonance2026!";
        emailInput.focus();
      }
    });
  }

  // Blog category client-side filter tabs
  const filterBtns = document.querySelectorAll("[data-blog-filter]");
  const articleCards = document.querySelectorAll("[data-article-category]");
  if (filterBtns.length && articleCards.length) {
    filterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const chosen = btn.getAttribute("data-blog-filter");
        filterBtns.forEach((b) => {
          b.classList.toggle("btn-primary", b === btn);
          b.classList.toggle("btn-secondary", b !== btn);
        });
        articleCards.forEach((card) => {
          const cat = card.getAttribute("data-article-category");
          card.style.display = chosen === "all" || cat === chosen ? "" : "none";
        });
      });
    });
  }
});
