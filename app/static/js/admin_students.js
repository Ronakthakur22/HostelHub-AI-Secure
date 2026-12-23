// Admin students page: add, edit, remove

document.getElementById("add-student-form").addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("add-error");

  var data = {
    full_name: value("new-name"),
    email: value("new-email"),
    password: document.getElementById("new-password").value,
    course: value("new-course"),
    year: document.getElementById("new-year").value,
    contact: value("new-contact"),
    room_code: document.getElementById("new-room").value
  };

  if (data.full_name === "" || data.email === "" || data.password === "" || data.course === "") {
    showError("add-error", "Please fill in all the fields marked *.");
    return;
  }

  api("POST", "/api/admin/students", data).then(function (result) {
    if (result.ok) {
      closeModal("add-student-modal");
      successAndReload("Student added!");
    } else {
      showError("add-error", errorMessage(result));
    }
  });
});

document.getElementById("edit-student-form").addEventListener("submit", function (event) {
  event.preventDefault();
  hideError("edit-error");

  var id = document.getElementById("edit-id").value;
  var data = {
    full_name: value("edit-name"),
    course: value("edit-course"),
    year: document.getElementById("edit-year").value,
    contact: value("edit-contact"),
    room_code: document.getElementById("edit-room").value
  };

  api("PUT", "/api/admin/students/" + id, data).then(function (result) {
    if (result.ok) {
      closeModal("edit-student-modal");
      successAndReload("Student updated!");
    } else {
      showError("edit-error", errorMessage(result));
    }
  });
});

// buttons inside the table (Edit / Remove)
document.addEventListener("click", function (event) {
  var editBtn = event.target.closest("[data-edit-student]");
  if (editBtn) {
    document.getElementById("edit-id").value = editBtn.getAttribute("data-id");
    document.getElementById("edit-name").value = editBtn.getAttribute("data-name");
    document.getElementById("edit-course").value = editBtn.getAttribute("data-course");
    document.getElementById("edit-year").value = editBtn.getAttribute("data-year");
    document.getElementById("edit-contact").value = editBtn.getAttribute("data-contact");
    document.getElementById("edit-room").value = editBtn.getAttribute("data-room");
    hideError("edit-error");
    openModal("edit-student-modal");
    return;
  }

  var deleteBtn = event.target.closest("[data-delete-student]");
  if (deleteBtn) {
    var name = deleteBtn.getAttribute("data-name");
    if (!window.confirm("Remove " + name + "? Their complaints will also be deleted.")) { return; }
    api("DELETE", "/api/admin/students/" + deleteBtn.getAttribute("data-id")).then(function (result) {
      if (result.ok) {
        successAndReload("Student removed");
      } else {
        showToast(errorMessage(result), "error");
      }
    });
  }
});
