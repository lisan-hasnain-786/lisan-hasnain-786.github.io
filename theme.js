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

  // CSS cannot tell that focus is inside the video player, so mark its box for the focus ring.
  window.addEventListener("blur", function () {
    setTimeout(function () {
      var box = document.activeElement && document.activeElement.closest(".video");
      if (box) box.classList.add("has-focus");
    });
  });
  window.addEventListener("focus", function () {
    var box = document.querySelector(".video.has-focus");
    if (box) box.classList.remove("has-focus");
  });

  // Back to top: scroll all the way up and move focus to the first thing on the page (the skip link),
  // so the keyboard and screen reader start over. Without JavaScript "#top" still scrolls up.
  document.addEventListener("click", function (event) {
    var link = event.target.closest && event.target.closest(".to-top");
    if (!link) return;
    event.preventDefault();
    window.scrollTo(0, 0);
    // A short pause: VoiceOver can miss a focus move made while it is still handling the key press.
    setTimeout(function () { document.querySelector("a.skip").focus({ preventScroll: true }); }, 150);
  });

  system.addEventListener("change", sync);
  // Coming back with the Back button can restore an older copy of the page.
  window.addEventListener("pageshow", function () { load(); sync(); });
})();
