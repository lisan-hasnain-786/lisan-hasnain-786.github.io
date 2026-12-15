// Light and dark mode. Loaded in <head> so a saved choice applies before the page is drawn.
(function () {
  var root = document.documentElement;
  var system = window.matchMedia("(prefers-color-scheme: dark)");
  var button = null;

  function load() {
    var saved = null;
    try { saved = localStorage.getItem("theme"); } catch (e) {}
    if (saved === "light" || saved === "dark") root.dataset.theme = saved;
  }

  function isDark() {
    return root.dataset.theme ? root.dataset.theme === "dark" : system.matches;
  }

  function sync() {
    if (button) button.setAttribute("aria-pressed", String(isDark()));
  }

  load();

  document.addEventListener("DOMContentLoaded", function () {
    button = document.querySelector(".theme-toggle");
    button.hidden = false; // hidden without JavaScript, where it could not work
    sync();
    button.addEventListener("click", function () {
      var next = isDark() ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) {}
      sync();
    });
  });

  system.addEventListener("change", sync);
  // Coming back with the Back button can restore an older copy of the page.
  window.addEventListener("pageshow", function () { load(); sync(); });
})();
