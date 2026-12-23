// Admin rooms page: add, edit, delete rooms

function clearRoomForm() {
  document.getElementById("room-id").value = "";
  document.getElementById("room-code").value = "";
  document.getElementById("room-block").value = "";
  document.getElementById("room-floor").value = "";
  document.getElementById("room-capacity").value = "2";
  document.getElementById("room-facilities").value = "";
  document.getElementById("room-modal-title").textContent = "🛏️ Add Room";
  hideError("room-error");
}

document.getElementById("room-form").addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("room-error");

  var id = document.getElementById("room-id").value;
  var data = {
    code: value("room-code"),
    block: value("room-block"),
    floor: value("room-floor"),
    capacity: parseInt(document.getElementById("room-capacity").value, 10),
    facilities: value("room-facilities")
  };

  if (data.code === "" || data.block === "" || data.floor === "" || isNaN(data.capacity)) {
    showError("room-error", "Please fill in all the fields marked *.");
    return;
  }

  var method = id === "" ? "POST" : "PUT";
  var url = id === "" ? "/api/admin/rooms" : "/api/admin/rooms/" + id;

  api(method, url, data).then(function (result) {
    if (result.ok) {
      closeModal("room-modal");
      successAndReload("Room saved!");
    } else {
      showError("room-error", errorMessage(result));
    }
  });
});

document.addEventListener("click", function (event) {
  if (event.target.closest("[data-new-room]")) {
    clearRoomForm();
    return;
  }

  var editBtn = event.target.closest("[data-edit-room]");
  if (editBtn) {
    clearRoomForm();
    document.getElementById("room-id").value = editBtn.getAttribute("data-id");
    document.getElementById("room-code").value = editBtn.getAttribute("data-code");
    document.getElementById("room-block").value = editBtn.getAttribute("data-block");
    document.getElementById("room-floor").value = editBtn.getAttribute("data-floor");
    document.getElementById("room-capacity").value = editBtn.getAttribute("data-capacity");
    document.getElementById("room-facilities").value = editBtn.getAttribute("data-facilities");
    document.getElementById("room-modal-title").textContent = "✏️ Edit Room";
    openModal("room-modal");
    return;
  }

  var deleteBtn = event.target.closest("[data-delete-room]");
  if (deleteBtn) {
    if (!window.confirm("Delete room " + deleteBtn.getAttribute("data-code") + "?")) { return; }
    api("DELETE", "/api/admin/rooms/" + deleteBtn.getAttribute("data-id")).then(function (result) {
      if (result.ok) {
        successAndReload("Room deleted");
      } else {
        showToast(errorMessage(result), "error");
      }
    });
  }
});
