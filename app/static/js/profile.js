// Profile page: change password

document.getElementById("password-form").addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("pw-error");

  var current = document.getElementById("current-password").value;
  var newer = document.getElementById("new-password").value;

  if (current === "" || newer === "") {
    showError("pw-error", "Please fill in both fields.");
    return;
  }

  api("POST", "/api/auth/change-password", { current_password: current, new_password: newer })
    .then(function (result) {
      if (result.ok) {
        document.getElementById("password-form").reset();
        showToast("Password updated", "success");
      } else {
        showError("pw-error", errorMessage(result));
      }
    });
});
