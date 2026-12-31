// Small, dependency-free interactions for the launch site.
(function () {
  "use strict";

  var year = document.getElementById("year");
  if (year) {
    year.textContent = String(new Date().getFullYear());
  }

  var form = document.getElementById("contact-form");
  var status = document.getElementById("form-status");

  if (!form || !status) {
    return;
  }

  function setStatus(message) {
    status.textContent = message;
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();

    if (!form.checkValidity()) {
      form.reportValidity();
      setStatus("Please fill in the three fields so I can reply.");
      return;
    }

    var data = new FormData(form);
    var name = String(data.get("name") || "").trim();
    var email = String(data.get("email") || "").trim();
    var message = String(data.get("message") || "").trim();
    var to = String(form.getAttribute("data-email") || "").trim();

    if (!name || !email || !message) {
      setStatus("Please fill in the three fields so I can reply.");
      return;
    }

    if (!to || to.indexOf("@") === -1) {
      setStatus("The contact email is not set up yet. Please try again shortly.");
      return;
    }

    var subject = "Website inquiry from " + name;
    var body = [
      "Name: " + name,
      "Email: " + email,
      "",
      message
    ].join("\n");

    setStatus("Opening your email app to send this to " + to + "...");
    window.location.href =
      "mailto:" + to +
      "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(body);
  });
})();
