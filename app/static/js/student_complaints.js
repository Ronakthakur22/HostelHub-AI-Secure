// Student complaints page: submit a new complaint

document.getElementById("complaint-form").addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("complaint-error");

  var category = document.getElementById("cmp-category").value;
  var priority = document.getElementById("cmp-priority").value;
  var description = value("cmp-issue");

  if (category === "") {
    showError("complaint-error", "Please select a category.");
    return;
  }
  if (description.length < 10) {
    showError("complaint-error", "Please describe the issue in at least 10 characters.");
    return;
  }

  api("POST", "/api/complaints", { category: category, priority: priority, description: description })
    .then(function (result) {
      if (result.ok) {
        closeModal("complaint-modal");
        successAndReload("Complaint submitted!");
      } else {
        showError("complaint-error", errorMessage(result));
      }
    });
});
