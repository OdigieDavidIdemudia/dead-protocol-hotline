// Small enough to read. Theme persistence only; the run flow lands with the API.
(function () {
  const root = document.documentElement;
  const button = document.getElementById("theme-toggle");
  const label = document.getElementById("theme-label");
  const stored = localStorage.getItem("hotline-theme");
  const initial = stored === "light" || stored === "dark" ? stored : "dark";

  function apply(theme) {
    root.setAttribute("data-theme", theme);
    if (label) label.textContent = theme === "dark" ? "Dark" : "Light";
    if (button) button.setAttribute("aria-pressed", String(theme === "light"));
  }

  apply(initial);

  if (button) {
    button.addEventListener("click", function () {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      apply(next);
      localStorage.setItem("hotline-theme", next);
    });
  }
})();
