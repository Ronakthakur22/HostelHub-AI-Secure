// Assistant chat page.
// IMPORTANT: the answer comes from an AI, so we never put it in innerHTML.
// textContent shows it as plain text, so HTML or <script> inside it can never run.

var chatForm = document.getElementById("chat-form");
var chatInput = document.getElementById("chat-input");
var chatMessages = document.getElementById("chat-messages");
var chatSend = document.getElementById("chat-send");

function addMessage(text, who, extra) {
  var box = document.createElement("div");
  box.className = "chat-msg " + who + (extra ? " " + extra : "");
  box.textContent = text;
  chatMessages.appendChild(box);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return box;
}

function addNote(box, text) {
  var note = document.createElement("div");
  note.className = "chat-note";
  note.textContent = text;
  box.appendChild(note);
}

function ask(question) {
  addMessage(question, "me");
  var waiting = addMessage("Thinking...", "bot");
  chatSend.disabled = true;

  api("POST", "/api/assistant/ask", { question: question }).then(function (result) {
    chatSend.disabled = false;
    chatMessages.removeChild(waiting);

    if (!result.ok) {
      addMessage(errorMessage(result), "bot", "warn");
      return;
    }

    var data = result.data;
    var box = addMessage(data.answer, "bot", data.mode === "blocked" ? "warn" : "");

    if (data.sources && data.sources.length > 0) {
      addNote(box, "Sources: " + data.sources.join(", "));
    }
    if (data.note) {
      addNote(box, data.note);
    }
  });
}

chatForm.addEventListener("submit", function (event) {
  event.preventDefault();
  var question = chatInput.value.trim();
  if (question.length < 2) { return; }
  chatInput.value = "";
  ask(question);
});

// the suggestion buttons
document.addEventListener("click", function (event) {
  var button = event.target.closest("[data-suggest]");
  if (button) {
    ask(button.getAttribute("data-suggest"));
  }
});
