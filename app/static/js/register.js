// Register page: create a student account

var registerForm = document.getElementById("register-form");

registerForm.addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("error-msg");

  var data = {
    full_name: value("full-name"),
    email: value("email-input"),
    course: value("course"),
    year: document.getElementById("year").value,
    contact: value("contact"),
    password: document.getElementById("password-input").value
  };

  if (data.full_name === "" || data.email === "" || data.course === "" || data.password === "") {
    showError("error-msg", "Please fill in all the required fields.");
    return;
  }

  var button = document.getElementById("register-btn");
  button.disabled = true;

  api("POST", "/api/auth/register", data).then(function (result) {
    if (result.ok) {
      window.location.href = result.data.redirect;
    } else {
      button.disabled = false;
      showError("error-msg", errorMessage(result));
    }
  });
});
