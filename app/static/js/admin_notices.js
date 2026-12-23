// Admin notices page: post, pin, delete

document.getElementById("notice-form").addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("notice-error");

  var data = {
    title: value("notice-title"),
    body: value("notice-body"),
    audience: document.getElementById("notice-audience").value,
    pinned: document.getElementById("notice-pinned").checked
  };

  if (data.title === "" || data.body === "") {
    showError("notice-error", "Please fill in the title and the message.");
    return;
  }

  api("POST", "/api/admin/notices", data).then(function (result) {
    if (result.ok) {
      closeModal("notice-modal");
      successAndReload("Notice posted!");
    } else {
      showError("notice-error", errorMessage(result));
    }
  });
});

document.addEventListener("click", function (event) {
  var pinBtn = event.target.closest("[data-toggle-pin]");
  if (pinBtn) {
    api("POST", "/api/admin/notices/" + pinBtn.getAttribute("data-id") + "/toggle-pin").then(function (result) {
      if (result.ok) { successAndReload("Notice updated"); } else { showToast(errorMessage(result), "error"); }
    });
    return;
  }

  var deleteBtn = event.target.closest("[data-delete-notice]");
  if (deleteBtn) {
    if (!window.confirm("Delete this notice?")) { return; }
    api("DELETE", "/api/admin/notices/" + deleteBtn.getAttribute("data-id")).then(function (result) {
      if (result.ok) { successAndReload("Notice deleted"); } else { showToast(errorMessage(result), "error"); }
    });
  }
});
