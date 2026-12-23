// ================================================
// common.js - small helpers used on every page
// ================================================

// Sends a request to our API.
// It always adds the X-Requested-With header (our CSRF protection needs it).
// Returns a promise with { ok, status, data }
function api(method, url, body) {
  var options = {
    method: method,
    credentials: "same-origin",
    headers: { "X-Requested-With": "HostelHub" }
  };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  return fetch(url, options).then(function (res) {
    return res.json().catch(function () { return {}; }).then(function (data) {
      return { ok: res.ok, status: res.status, data: data };
    });
  }).catch(function () {
    return { ok: false, status: 0, data: { detail: "Cannot reach the server. Check your connection." } };
  });
}

// Turns an error response into one readable sentence
function errorMessage(result) {
  var detail = result.data && result.data.detail;
  if (Array.isArray(detail)) {
    // validation errors from FastAPI come as a list
    return detail.map(function (d) {
      return String(d.msg).replace("Value error, ", "");
    }).join(". ");
  }
  return detail || "Something went wrong. Please try again.";
}

var toastTimer = null;
function showToast(message, type) {
  var toast = document.getElementById("toast");
  if (!toast) { return; }
  toast.textContent = message;               // textContent = safe (never runs HTML)
  toast.className = "toast show " + (type || "success");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function () { toast.className = "toast"; }, 3000);
}

function openModal(id) {
  var modal = document.getElementById(id);
  if (modal) { modal.classList.add("open"); }
}

function closeModal(id) {
  var modal = document.getElementById(id);
  if (modal) { modal.classList.remove("open"); }
}

// show the message, then reload the page so it shows the new data
function successAndReload(message) {
  showToast(message, "success");
  setTimeout(function () { window.location.reload(); }, 700);
}

// We cannot use onclick="..." in the HTML (the Content Security Policy blocks it).
// So we listen for clicks on the whole page and look at data-* attributes.
document.addEventListener("click", function (event) {
  var openBtn = event.target.closest("[data-open-modal]");
  if (openBtn) {
    openModal(openBtn.getAttribute("data-open-modal"));
    return;
  }

  var closeBtn = event.target.closest("[data-close-modal]");
  if (closeBtn) {
    var overlay = closeBtn.closest(".modal-overlay");
    if (overlay) { overlay.classList.remove("open"); }
    return;
  }

  // clicking the dark area outside a modal closes it
  if (event.target.classList.contains("modal-overlay")) {
    event.target.classList.remove("open");
    return;
  }

  if (event.target.closest("#menu-btn")) {
    document.getElementById("sidebar").classList.toggle("open");
    return;
  }

  if (event.target.closest("[data-logout]")) {
    api("POST", "/api/auth/logout").then(function () { window.location.href = "/"; });
  }
});

// Escape key closes any open modal
document.addEventListener("keydown", function (event) {
  if (event.key === "Escape") {
    var open = document.querySelectorAll(".modal-overlay.open");
    for (var i = 0; i < open.length; i++) { open[i].classList.remove("open"); }
  }
});

// show / hide the red error box inside a form
function showError(id, message) {
  var box = document.getElementById(id);
  if (!box) { return; }
  box.textContent = message;
  box.classList.remove("hidden");
}

function hideError(id) {
  var box = document.getElementById(id);
  if (box) { box.classList.add("hidden"); }
}

function value(id) {
  return document.getElementById(id).value.trim();
}
