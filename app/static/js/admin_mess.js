// Admin mess page: save one day's menu

document.addEventListener("click", function (event) {
  var button = event.target.closest("[data-save-day]");
  if (!button) { return; }

  var row = button.closest("tr");
  var day = row.getAttribute("data-day");
  var data = {};
  var inputs = row.querySelectorAll("[data-meal]");
  for (var i = 0; i < inputs.length; i++) {
    data[inputs[i].getAttribute("data-meal")] = inputs[i].value.trim();
  }

  api("PUT", "/api/admin/mess/" + day, data).then(function (result) {
    if (result.ok) {
      showToast(day + " menu saved", "success");
    } else {
      showToast(errorMessage(result), "error");
    }
  });
});
