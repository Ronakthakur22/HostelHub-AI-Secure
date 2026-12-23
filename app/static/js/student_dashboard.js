// Student dashboard: greeting uses the browser's own clock (so it matches the student's time)

var hour = new Date().getHours();
var greeting = "Good evening";
if (hour < 12) {
  greeting = "Good morning";
} else if (hour < 17) {
  greeting = "Good afternoon";
}

var greetingBox = document.getElementById("greeting");
greetingBox.textContent = greeting + ", " + greetingBox.getAttribute("data-name") + " 👋";

document.getElementById("today-date").textContent =
  new Date().toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
