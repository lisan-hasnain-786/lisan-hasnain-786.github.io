// Inline error messages for the contact and testing request forms, following the W3C WAI forms tutorial.
// Without JavaScript the browser's own checks still apply.
(function () {
  var form = document.querySelector("form.contact");
  var fields = Array.from(form.querySelectorAll("input[required], textarea[required]"));
  // A link to contact.html#demo arrives with the screen reader demo already chosen.
  var demo = document.getElementById("demo");
  if (demo && location.hash === "#demo") demo.checked = true;
  // The site feedback questions show only when that choice is picked. Without JavaScript they always show.
  var feedback = document.getElementById("feedback");
  if (feedback) {
    var reveal = function () {
      feedback.hidden = feedback.disabled = !document.getElementById("site-feedback").checked;
    };
    form.addEventListener("change", function (event) {
      if (event.target.name === "topic") reveal();
    });
    window.addEventListener("pageshow", reveal); // Back keeps the earlier choice
    reveal();
  }
  form.noValidate = true; // set here, so it only applies when these messages can replace the browser's

  // The words for what is wrong with a field, or "" when it is fine.
  function problem(field) {
    if (!field.value.trim() && !field.validity.badInput) return field.dataset.empty;
    return field.validity.valid ? "" : field.dataset.invalid || field.dataset.empty;
  }

  function show(field, text) {
    var id = field.id + "-error";
    var message = document.getElementById(id);
    var hint = document.getElementById(field.id + "-hint") ? field.id + "-hint" : "";
    if (!text) {
      if (message) message.remove();
      field.removeAttribute("aria-invalid");
      if (hint) field.setAttribute("aria-describedby", hint);
      else field.removeAttribute("aria-describedby");
      return;
    }
    if (!message) {
      field.insertAdjacentHTML("afterend", '<p class="error" id="' + id + '"></p>');
      message = field.nextElementSibling;
    }
    message.textContent = "Error: " + text;
    field.setAttribute("aria-invalid", "true");
    field.setAttribute("aria-describedby", hint ? hint + " " + id : id);
  }

  form.addEventListener("submit", function (event) {
    var first = null;
    fields.forEach(function (field) {
      var text = problem(field);
      show(field, text);
      if (text && !first) first = field;
    });
    if (!first) return;
    event.preventDefault();
    first.focus();
  });

  // A message goes away once its field is fixed. No new messages appear while typing.
  form.addEventListener("input", function (event) {
    if (event.target.getAttribute("aria-invalid") && !problem(event.target)) show(event.target, "");
  });
})();
