const toggle = document.getElementById("nav-toggle");
const mobile = document.getElementById("mobile-nav");
if (toggle && mobile) {
  toggle.addEventListener("click", () => mobile.classList.toggle("hidden"));
}

const scriptTag = document.querySelector("script[data-clerk-pk]");
const publishableKey = scriptTag ? scriptTag.dataset.clerkPk : "";
const afterSignIn = scriptTag ? scriptTag.dataset.afterSignIn : "/dashboard";

async function loadClerk() {
  if (!publishableKey || publishableKey.includes("replace_me")) {
    return null;
  }
  await new Promise((resolve, reject) => {
    const el = document.createElement("script");
    el.src = "https://cdn.jsdelivr.net/npm/@clerk/clerk-js@5/dist/clerk.browser.js";
    el.onload = resolve;
    el.onerror = reject;
    document.head.appendChild(el);
  });
  const clerk = new window.Clerk(publishableKey);
  await clerk.load();
  return clerk;
}

loadClerk()
  .then((clerk) => {
    if (!clerk) return;
    window.__clerk = clerk;
    const signOutBtn = document.getElementById("sign-out-btn");
    if (signOutBtn) {
      signOutBtn.addEventListener("click", () => clerk.signOut({ redirectUrl: "/" }));
    }
    const mount = document.getElementById("clerk-mount");
    if (mount) {
      const mode = mount.dataset.mode || "sign-in";
      const opts = { afterSignInUrl: afterSignIn, afterSignUpUrl: afterSignIn };
      if (mode === "sign-up") clerk.mountSignUp(mount, opts);
      else clerk.mountSignIn(mount, opts);
    }
  })
  .catch(() => {
    const mount = document.getElementById("clerk-mount");
    if (mount) {
      mount.innerHTML =
        "<p class='text-sm text-bark'>Clerk did not load. Set CLERK_PUBLISHABLE_KEY in .env and allow this origin in the Clerk dashboard.</p>";
    }
  });
