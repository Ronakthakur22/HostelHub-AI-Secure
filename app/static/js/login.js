// Login page: send email + password to the server.
// The server decides the role. We only follow the "redirect" it sends back.

var loginForm = document.getElementById("login-form");

loginForm.addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("error-msg");

  var email = value("email-input");
  var password = document.getElementById("password-input").value;   // do not trim passwords

  if (email === "" || password === "") {
    showError("error-msg", "Please enter your email and password.");
    return;
  }

  var button = document.getElementById("login-btn");
  button.disabled = true;

  api("POST", "/api/auth/login", { email: email, password: password }).then(function (result) {
    if (result.ok) {
      window.location.href = result.data.redirect;
    } else {
      button.disabled = false;
      showError("error-msg", errorMessage(result));
    }
  });
});
