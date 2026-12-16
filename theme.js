// Light and dark mode. Loaded in <head> so a saved choice applies before the page is drawn.
(function () {
  var root = document.documentElement;
  var system = window.matchMedia("(prefers-color-scheme: dark)");
  var buttons = [];

  function load() {
    var saved = null;
    try { saved = localStorage.getItem("theme"); } catch (e) {}
    if (saved === "light" || saved === "dark") root.dataset.theme = saved;
  }

  function isDark() {
    return root.dataset.theme ? root.dataset.theme === "dark" : system.matches;
  }

  function sync() {
    var current = isDark() ? "dark" : "light";
    buttons.forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.dataset.choice === current));
    });
  }

  load();

  document.addEventListener("DOMContentLoaded", function () {
    buttons = document.querySelectorAll(".theme-toggle");
    document.querySelector(".themes").hidden = false; // hidden without JavaScript, where they could not work
    sync();
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        root.dataset.theme = button.dataset.choice;
        try { localStorage.setItem("theme", button.dataset.choice); } catch (e) {}
        sync();
      });
    });
  });

  system.addEventListener("change", sync);
  // Coming back with the Back button can restore an older copy of the page.
  window.addEventListener("pageshow", function () { load(); sync(); });
})();
