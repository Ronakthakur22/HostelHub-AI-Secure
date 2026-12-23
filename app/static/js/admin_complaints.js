// Admin complaints page: change status and write a reply

function updateComplaint(id, data, message) {
  return api("PUT", "/api/admin/complaints/" + id, data).then(function (result) {
    if (result.ok) {
      successAndReload(message);
    } else {
      showToast(errorMessage(result), "error");
    }
    return result;
  });
}

document.addEventListener("click", function (event) {
  var statusBtn = event.target.closest("[data-set-status]");
  if (statusBtn) {
    updateComplaint(statusBtn.getAttribute("data-id"),
                    { status: statusBtn.getAttribute("data-set-status") }, "Status updated");
    return;
  }

  var replyBtn = event.target.closest("[data-reply]");
  if (replyBtn) {
    document.getElementById("reply-id").value = replyBtn.getAttribute("data-id");
    document.getElementById("reply-title").textContent = "Reply to " + replyBtn.getAttribute("data-code");
    document.getElementById("reply-status").value = replyBtn.getAttribute("data-status");
    document.getElementById("reply-text").value = replyBtn.getAttribute("data-response");
    hideError("reply-error");
    openModal("reply-modal");
  }
});

document.getElementById("reply-form").addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("reply-error");

  var id = document.getElementById("reply-id").value;
  var data = {
    status: document.getElementById("reply-status").value,
    admin_response: value("reply-text")
  };

  api("PUT", "/api/admin/complaints/" + id, data).then(function (result) {
    if (result.ok) {
      closeModal("reply-modal");
      successAndReload("Complaint updated");
    } else {
      showError("reply-error", errorMessage(result));
    }
  });
});
