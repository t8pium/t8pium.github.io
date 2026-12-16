// Run before the first stylesheet. A denied storage request should never hide the site.
(() => {
  const root = document.documentElement;
  const system = matchMedia("(prefers-color-scheme: dark)");
  const key = "topium.theme";
  const valid = (theme) => theme === "dark" || theme === "light";
  let choice, button, color, timer;
  try {
    choice = localStorage.getItem(key);
  } catch { /* System preference still works. */ }
  function apply() {
    const dark = valid(choice) ? choice === "dark" : system.matches;
    root.dataset.theme = dark ? "dark" : "light";
    if (button) {
      button.setAttribute("aria-pressed", String(dark));
      button.title = dark ? "Use light theme" : "Use dark theme";
    }
    if (color) color.content = dark ? "#0b0d10" : "#fafaf7";
  }
  apply();
  system.addEventListener("change", apply);
  window.addEventListener("storage", (event) => {
    if (event.key !== key && event.key !== null) return;
    choice = event.newValue;
    apply();
  });
  document.addEventListener("DOMContentLoaded", () => {
    color = document.querySelector('meta[name="theme-color"]');
    button = document.getElementById("theme");
    apply();
    if (!button) return;
    button.hidden = false;
    button.addEventListener("click", () => {
      root.classList.add("switching");
      clearTimeout(timer);
      timer = setTimeout(() => root.classList.remove("switching"), 230);
      choice = root.dataset.theme === "dark" ? "light" : "dark";
      apply();
      try {
        localStorage.setItem(key, choice);
      } catch { /* Retain the selection on this page. */ }
    });
  });
})();
