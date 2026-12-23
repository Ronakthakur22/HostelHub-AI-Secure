// ================================================
// app.js — All the JavaScript functions
// This file makes the website interactive
// ================================================

// ---- IMPORTANT CONCEPTS USED HERE ----
// 1. document.getElementById("id")  → finds an HTML element by its id
// 2. element.textContent            → changes the text inside an element
// 3. element.style.display          → shows/hides an element
// 4. element.innerHTML              → changes the HTML inside an element
// 5. localStorage                   → saves data in the browser (like a cookie)
// 6. window.location.href           → goes to a different page


// ================================================
// HELPER FUNCTIONS
// Small functions used by many other functions
// ================================================

// --- Get initials from a name ---
// Example: "Rahul Sharma" → "RS"
function getInitials(name) {
  // split(" ") breaks the name into words: ["Rahul", "Sharma"]
  var words = name.split(" ");

  // map() creates a new array by transforming each item
  // word[0] = first letter of each word
  var initials = words.map(function(word) {
    return word[0]; // first letter
  });

  // join("") joins the array into a string: "RS"
  return initials.join("").toUpperCase(); // toUpperCase = capital letters
}


// --- Format a date nicely ---
// We just return the date string as-is (it's already formatted in our data)
function formatDate(dateStr) {
  if (dateStr === "" || dateStr === null || dateStr === undefined) {
    return "—"; // return dash if no date
  }
  return dateStr;
}


// --- Get today's day name ---
// Returns "Monday", "Tuesday", etc.
function getTodayDay() {
  // new Date() = creates a date object for right now
  var today = new Date();

  // getDay() returns a number: 0=Sunday, 1=Monday, 2=Tuesday, etc.
  var dayNumber = today.getDay();

  // Array of day names - index matches getDay() number
  var dayNames = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

  return dayNames[dayNumber]; // return the day name
}


// --- Show a toast notification ---
// A toast is a small popup message at the bottom right
function showToast(message, type) {
  // type = "success" (green) or "error" (red)
  if (type === undefined) {
    type = "success"; // default to success if not specified
  }

  // Find the toast element
  var toast = document.getElementById("toast");

  // Set the message text
  toast.textContent = message;

  // Set the CSS class for color (success=green, error=red)
  toast.className = "toast " + type + " show";
  // This adds "show" class which makes it visible (see CSS)

  // After 3 seconds, hide the toast
  setTimeout(function() {
    toast.className = "toast"; // remove "show" class → hides it
  }, 3000); // 3000 milliseconds = 3 seconds
}


// --- Open a modal popup ---
function openModal(modalId) {
  var modal = document.getElementById(modalId);
  modal.classList.add("open"); // add "open" class → makes it visible
}

// --- Close a modal popup ---
function closeModal(modalId) {
  var modal = document.getElementById(modalId);
  modal.classList.remove("open"); // remove "open" class → hides it
}


// --- Generate a simple ID ---
// Example: "CMP" + random number = "CMP48291"
function generateId(prefix) {
  var randomNum = Math.floor(Math.random() * 90000) + 10000;
  // Math.random() = random decimal 0 to 1
  // * 90000 = makes it 0 to 90000
  // Math.floor() = rounds down to whole number
  // + 10000 = makes it 5 digits minimum
  return prefix + randomNum;
}


// ================================================
// AUTH FUNCTIONS (Login / Logout)
// ================================================

// Stores which role is selected: "student" or "admin"
var selectedRole = "student";


// --- Switch between Student and Admin tabs ---
function selectRole(role) {
  selectedRole = role; // update our variable

  // Find both buttons
  var studentBtn = document.getElementById("btn-student");
  var adminBtn   = document.getElementById("btn-admin");

  // Remove "active" class from both
  studentBtn.classList.remove("active");
  adminBtn.classList.remove("active");

  // Add "active" class to the selected one
  if (role === "student") {
    studentBtn.classList.add("active");
  } else {
    adminBtn.classList.add("active");
  }
}


// --- Handle Login button click ---
function handleLogin() {
  // Get what the user typed
  var emailInput    = document.getElementById("email-input");
  var passwordInput = document.getElementById("password-input");
  var errorMsg      = document.getElementById("error-msg");

  var email    = emailInput.value;    // .value reads what user typed
  var password = passwordInput.value;

  // Loop through our credentials array to find a match
  var matchedUser = null; // will store the matching user if found

  for (var i = 0; i < loginCredentials.length; i++) {
    // loginCredentials is defined in data.js
    var cred = loginCredentials[i];

    // Check if email AND password AND role all match
    if (cred.email === email && cred.password === password && cred.role === selectedRole) {
      matchedUser = cred; // we found a match!
      break; // stop looping, no need to continue
    }
  }

  // If we found a matching user
  if (matchedUser !== null) {
    // Hide the error message
    errorMsg.style.display = "none";

    // Save the logged-in user info in localStorage
    // localStorage stores data in the browser that stays even after refresh
    localStorage.setItem("loggedInUser", JSON.stringify(matchedUser));
    // JSON.stringify() converts object to string so we can save it

    // Go to the correct dashboard based on role
    if (matchedUser.role === "student") {
      window.location.href = "student-dashboard.html"; // go to student page
    } else {
      window.location.href = "admin.html"; // go to admin page
    }

  } else {
    // Show error message
    errorMsg.style.display = "block";
  }
}


// --- Logout function ---
function logout() {
  // Remove user from localStorage
  localStorage.removeItem("loggedInUser");

  // Go back to login page
  window.location.href = "index.html";
}


// --- Check if user is logged in ---
// Call this at the top of every protected page
function checkLogin(requiredRole) {
  // Get saved user from localStorage
  var savedUser = localStorage.getItem("loggedInUser");

  // If nothing saved, nobody is logged in
  if (savedUser === null) {
    window.location.href = "index.html"; // send to login
    return null;
  }

  // Parse the string back to an object
  var user = JSON.parse(savedUser);
  // JSON.parse() is the reverse of JSON.stringify()

  // If a role is required, check it matches
  if (requiredRole !== undefined && user.role !== requiredRole) {
    window.location.href = "index.html"; // wrong role, send to login
    return null;
  }

  return user; // return the user object
}


// --- Fill in user info in sidebar ---
// Call this on every dashboard page
function fillSidebarUser() {
  var savedUser = localStorage.getItem("loggedInUser");
  if (savedUser === null) return;

  var user = JSON.parse(savedUser);

  // Find the sidebar elements and fill them
  var avatarEl = document.getElementById("sidebar-avatar");
  var nameEl   = document.getElementById("sidebar-name");
  var roleEl   = document.getElementById("sidebar-role");

  if (avatarEl) avatarEl.textContent = getInitials(user.name);
  if (nameEl)   nameEl.textContent   = user.name;
  if (roleEl)   roleEl.textContent   = user.role === "admin" ? "Admin / Warden" : "Student";
}


// ================================================
// STUDENT DASHBOARD FUNCTIONS
// ================================================

// --- Load the student dashboard page ---
function loadStudentDashboard() {
  // Check login first
  var user = checkLogin("student");
  if (user === null) return; // stop if not logged in

  // Fill sidebar with user info
  fillSidebarUser();

  // --- Fill greeting ---
  var hour   = new Date().getHours(); // getHours() = 0 to 23
  var greet  = "Good morning";
  if (hour >= 12 && hour < 17) greet = "Good afternoon";
  if (hour >= 17)              greet = "Good evening";

  var greetEl = document.getElementById("greeting");
  if (greetEl) {
    greetEl.textContent = greet + ", " + user.name.split(" ")[0] + " 👋";
  }

  // --- Fill today's date ---
  var dateEl = document.getElementById("today-date");
  if (dateEl) {
    var today = new Date();
    // toLocaleDateString formats the date nicely
    dateEl.textContent = today.toLocaleDateString("en-IN", {
      weekday: "long",
      year: "numeric",
      month: "long",
      day: "numeric"
    });
  }

  // --- Fill room number in banner ---
  // Find the logged-in student in our students array
  var myStudent = null;
  for (var i = 0; i < students.length; i++) {
    if (students[i].name === user.name) {
      myStudent = students[i];
      break;
    }
  }

  var roomEl = document.getElementById("my-room-number");
  if (roomEl && myStudent) {
    roomEl.textContent = myStudent.room || "Not Assigned";
  }

  // --- Fill stats ---
  // Count pending complaints (just for this student for now)
  var pendingCount  = 0;
  var resolvedCount = 0;
  for (var j = 0; j < complaints.length; j++) {
    if (complaints[j].status === "Pending")  pendingCount++;
    if (complaints[j].status === "Resolved") resolvedCount++;
  }

  var pendingEl  = document.getElementById("stat-pending");
  var resolvedEl = document.getElementById("stat-resolved");
  var noticesEl  = document.getElementById("stat-notices");

  if (pendingEl)  pendingEl.textContent  = pendingCount;
  if (resolvedEl) resolvedEl.textContent = resolvedCount;
  if (noticesEl)  noticesEl.textContent  = notices.length;

  // --- Fill today's mess ---
  loadTodayMess();

  // --- Fill recent notices ---
  loadRecentNotices();
}


// --- Load today's mess on dashboard ---
function loadTodayMess() {
  var todayDay  = getTodayDay();
  var todayMenu = messMenu[todayDay]; // get today's menu from data.js

  var dayEl  = document.getElementById("today-day");
  var messEl = document.getElementById("today-mess");

  if (dayEl) dayEl.textContent = todayDay;

  if (messEl && todayMenu) {
    // Build HTML string for the mess menu
    messEl.innerHTML =
      "<div class='meal-row'>" +
        "<span class='meal-time'>☀️ Breakfast</span>" +
        "<span class='meal-item'>" + todayMenu.breakfast + "</span>" +
      "</div>" +
      "<div class='meal-row'>" +
        "<span class='meal-time'>🌞 Lunch</span>" +
        "<span class='meal-item'>" + todayMenu.lunch + "</span>" +
      "</div>" +
      "<div class='meal-row'>" +
        "<span class='meal-time'>🍵 Snacks</span>" +
        "<span class='meal-item'>" + todayMenu.snacks + "</span>" +
      "</div>" +
      "<div class='meal-row'>" +
        "<span class='meal-time'>🌙 Dinner</span>" +
        "<span class='meal-item'>" + todayMenu.dinner + "</span>" +
      "</div>";
  }
}


// --- Load 2 recent notices on dashboard ---
function loadRecentNotices() {
  var noticesEl = document.getElementById("recent-notices");
  if (!noticesEl) return;

  // Show only first 2 notices (most recent)
  var recentTwo = notices.slice(0, 2); // slice(0, 2) = take first 2 items

  var html = "";
  for (var i = 0; i < recentTwo.length; i++) {
    var notice = recentTwo[i];
    html +=
      "<div style='padding:12px 0; border-bottom:1px solid var(--border)'>" +
        (notice.pinned ? "<span class='badge badge-pending' style='margin-bottom:6px;display:inline-block'>📌 Pinned</span><br>" : "") +
        "<strong style='font-size:14px'>" + notice.title + "</strong>" +
        "<p style='font-size:13px;color:var(--text-grey);margin-top:4px;line-height:1.5'>" + notice.body.substring(0, 100) + "...</p>" +
        // .substring(0, 100) = show only first 100 characters
        "<span style='font-size:11px;color:var(--text-grey)'>" + notice.date + "</span>" +
      "</div>";
  }

  noticesEl.innerHTML = html;
}


// ================================================
// COMPLAINTS PAGE FUNCTIONS
// ================================================

// --- Load the complaints page ---
function loadComplaints() {
  var user = checkLogin(); // any logged-in user can see complaints
  if (user === null) return;

  fillSidebarUser();
  renderComplaints(complaints); // show all complaints
  updateComplaintStats();
}


// --- Update complaint stats (count by status) ---
function updateComplaintStats() {
  var pending    = 0;
  var inProgress = 0;
  var resolved   = 0;

  // Loop through all complaints and count each status
  for (var i = 0; i < complaints.length; i++) {
    if (complaints[i].status === "Pending")     pending++;
    if (complaints[i].status === "In Progress") inProgress++;
    if (complaints[i].status === "Resolved")    resolved++;
  }

  // Fill the stat numbers on screen
  var pendingEl    = document.getElementById("count-pending");
  var progressEl   = document.getElementById("count-progress");
  var resolvedEl   = document.getElementById("count-resolved");

  if (pendingEl)  pendingEl.textContent  = pending;
  if (progressEl) progressEl.textContent = inProgress;
  if (resolvedEl) resolvedEl.textContent = resolved;
}


// --- Show complaints in the list ---
function renderComplaints(list) {
  var container = document.getElementById("complaints-list");
  if (!container) return;

  // If no complaints, show empty state
  if (list.length === 0) {
    container.innerHTML =
      "<div class='empty-state'>" +
        "<div class='empty-icon'>✅</div>" +
        "<p class='empty-text'>No complaints found</p>" +
      "</div>";
    return;
  }

  var html = "";

  // Loop through each complaint and build its HTML
  for (var i = 0; i < list.length; i++) {
    var c = list[i]; // c = current complaint

    // Decide badge class based on status
    var statusBadge = "badge-pending";
    if (c.status === "In Progress") statusBadge = "badge-progress";
    if (c.status === "Resolved")    statusBadge = "badge-resolved";

    // Decide badge class based on priority
    var priorityBadge = "badge-medium";
    if (c.priority === "High") priorityBadge = "badge-high";
    if (c.priority === "Low")  priorityBadge = "badge-low";

    html +=
      "<div style='background:white;border-radius:14px;border:1px solid var(--border);padding:18px 22px;margin-bottom:12px'>" +

        // Top row: ID + badges
        "<div class='flex-between' style='margin-bottom:8px'>" +
          "<span style='font-size:11px;font-family:monospace;color:var(--text-grey)'>" + c.id + " · " + c.date + "</span>" +
          "<div style='display:flex;gap:6px'>" +
            "<span class='badge " + priorityBadge + "'>" + c.priority + "</span>" +
            "<span class='badge " + statusBadge   + "'>" + c.status   + "</span>" +
          "</div>" +
        "</div>" +

        // Issue description
        "<p style='font-size:15px;font-weight:600;margin-bottom:6px'>" + c.issue + "</p>" +

        // Meta info
        "<div style='display:flex;gap:14px;font-size:13px;color:var(--text-grey)'>" +
          "<span>👤 " + c.studentName + "</span>" +
          "<span>🏠 " + c.room       + "</span>" +
          "<span>📂 " + c.category   + "</span>" +
          (c.resolvedDate ? "<span>✅ Resolved: " + c.resolvedDate + "</span>" : "") +
        "</div>" +

      "</div>";
  }

  container.innerHTML = html;
}


// --- Filter complaints by status ---
function filterComplaints(status) {
  var filtered = [];

  if (status === "all") {
    filtered = complaints; // show all
  } else {
    // Loop and keep only matching status
    for (var i = 0; i < complaints.length; i++) {
      if (complaints[i].status === status) {
        filtered.push(complaints[i]); // push = add to array
      }
    }
  }

  renderComplaints(filtered);
}


// --- Submit a new complaint ---
function submitComplaint() {
  // Read the form values
  var category = document.getElementById("cmp-category").value;
  var priority = document.getElementById("cmp-priority").value;
  var issue    = document.getElementById("cmp-issue").value.trim();
  // .trim() removes spaces from start and end

  // Validate - make sure fields are filled
  if (category === "" || issue === "") {
    showToast("Please fill all fields", "error");
    return; // stop the function
  }

  // Get logged-in user
  var user = JSON.parse(localStorage.getItem("loggedInUser"));

  // Find the student's room
  var myRoom = "";
  for (var i = 0; i < students.length; i++) {
    if (students[i].name === user.name) {
      myRoom = students[i].room;
      break;
    }
  }

  // Create a new complaint object
  var newComplaint = {
    id:          generateId("CMP"),
    studentName: user.name,
    room:        myRoom,
    category:    category,
    issue:       issue,
    priority:    priority,
    status:      "Pending",
    date:        new Date().toLocaleDateString("en-IN"),
    resolvedDate: ""
  };

  // Add to front of array (newest first)
  complaints.unshift(newComplaint); // unshift = add to beginning

  // Close the modal
  closeModal("complaint-modal");

  // Clear the form
  document.getElementById("cmp-category").value = "";
  document.getElementById("cmp-issue").value    = "";

  // Refresh the list and stats
  renderComplaints(complaints);
  updateComplaintStats();

  showToast("Complaint submitted successfully! ✅");
}


// ================================================
// MESS MENU PAGE FUNCTIONS
// ================================================

var selectedDay = getTodayDay(); // default = today

// --- Load the mess menu page ---
function loadMessMenu() {
  checkLogin();
  fillSidebarUser();
  renderDayTabs();
  renderMealCards(selectedDay);
  renderWeekSummary();
}


// --- Render the day selector tabs ---
function renderDayTabs() {
  var tabsEl = document.getElementById("day-tabs");
  if (!tabsEl) return;

  var days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
  var todayDay = getTodayDay();
  var html = "";

  for (var i = 0; i < days.length; i++) {
    var day = days[i];
    var isActive  = (day === selectedDay) ? " active-tab"  : "";
    var isToday   = (day === todayDay)    ? " today-tab"   : "";
    var todayStar = (day === todayDay)    ? " ★"           : "";

    html +=
      "<button class='day-tab" + isActive + isToday + "' " +
        "onclick='selectDay(\"" + day + "\")'>" +
        day + todayStar +
      "</button>";
  }

  tabsEl.innerHTML = html;
}


// --- Switch to a different day ---
function selectDay(day) {
  selectedDay = day;
  renderDayTabs();         // re-render tabs (updates active highlight)
  renderMealCards(day);    // re-render meal cards
}


// --- Show meal cards for a day ---
function renderMealCards(day) {
  var menu = messMenu[day]; // get the day's menu from data.js
  var el   = document.getElementById("meal-cards");
  if (!el || !menu) return;

  var meals = [
    { time: "☀️ Breakfast", key: "breakfast" },
    { time: "🌞 Lunch",     key: "lunch"     },
    { time: "🍵 Snacks",    key: "snacks"    },
    { time: "🌙 Dinner",    key: "dinner"    }
  ];

  var html = "";
  for (var i = 0; i < meals.length; i++) {
    var meal = meals[i];
    html +=
      "<div class='card'>" +
        "<div class='card-header'>" +
          "<span class='card-title'>" + meal.time + "</span>" +
        "</div>" +
        "<div class='card-body' style='font-size:15px;font-weight:500'>" +
          menu[meal.key] +
        "</div>" +
      "</div>";
  }

  el.innerHTML = html;
}


// --- Show full week summary ---
function renderWeekSummary() {
  var el   = document.getElementById("week-summary");
  if (!el) return;

  var days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
  var html = "";

  for (var i = 0; i < days.length; i++) {
    var day  = days[i];
    var menu = messMenu[day];
    var isToday = (day === getTodayDay());

    html +=
      "<div style='display:flex;align-items:center;padding:10px 0;border-bottom:1px solid rgba(255,255,255,0.08)'>" +
        "<span style='width:100px;color:var(--yellow);font-weight:600;flex-shrink:0'>" +
          day + (isToday ? " ★" : "") +
        "</span>" +
        "<span style='color:rgba(255,252,242,0.5);font-size:13px'>" +
          menu.breakfast + " · " + menu.lunch + " · " + menu.dinner +
        "</span>" +
      "</div>";
  }

  el.innerHTML = html;
}


// ================================================
// NOTICES PAGE FUNCTIONS
// ================================================

function loadNotices() {
  checkLogin();
  fillSidebarUser();
  renderNotices();
}

function renderNotices() {
  var el = document.getElementById("notices-list");
  if (!el) return;

  // Sort: pinned notices first, then by date (newest first)
  var sorted = notices.slice(); // .slice() makes a copy of the array
  sorted.sort(function(a, b) {
    // sort() compares two items: return negative, zero, or positive
    if (a.pinned && !b.pinned) return -1; // a comes first
    if (!a.pinned && b.pinned) return 1;  // b comes first
    return 0; // keep original order
  });

  var html = "";
  for (var i = 0; i < sorted.length; i++) {
    var n = sorted[i];
    html +=
      "<div style='background:white;border-radius:16px;border:1px solid " +
        (n.pinned ? "rgba(232,160,32,0.3)" : "var(--border)") +
        ";border-left:" + (n.pinned ? "4px solid var(--yellow)" : "1px solid var(--border)") +
        ";padding:22px 24px;margin-bottom:14px'>" +

        (n.pinned ? "<span class='badge badge-pending' style='margin-bottom:8px;display:inline-block'>📌 Pinned</span><br>" : "") +

        "<div class='flex-between' style='margin-bottom:8px'>" +
          "<strong style='font-size:16px'>" + n.title + "</strong>" +
          "<span style='font-size:12px;color:var(--text-grey)'>" + n.date + "</span>" +
        "</div>" +

        "<p style='font-size:14px;color:var(--text-grey);line-height:1.6;margin-bottom:10px'>" + n.body + "</p>" +

        "<span style='font-size:12px;color:var(--text-grey)'>👤 Posted by " + n.postedBy + "</span>" +

      "</div>";
  }

  el.innerHTML = html;
}


// ================================================
// ADMIN PAGE FUNCTIONS
// ================================================

function loadAdminDashboard() {
  var user = checkLogin("admin");
  if (user === null) return;

  fillSidebarUser();

  // Fill stats
  document.getElementById("stat-total-students").textContent = students.length;
  document.getElementById("stat-total-rooms").textContent    = rooms.length;

  // Count occupied rooms (rooms with at least 1 occupant)
  var occupiedCount = 0;
  for (var i = 0; i < rooms.length; i++) {
    if (rooms[i].occupied > 0) occupiedCount++;
  }
  document.getElementById("stat-occupied-rooms").textContent = occupiedCount;

  // Count pending complaints
  var pendingCount = 0;
  for (var j = 0; j < complaints.length; j++) {
    if (complaints[j].status === "Pending") pendingCount++;
  }
  document.getElementById("stat-pending-complaints").textContent = pendingCount;

  // Load recent activity
  loadAdminActivity();
}

function loadAdminActivity() {
  var el = document.getElementById("admin-activity");
  if (!el) return;

  var activities = [
    { text: "Rahul Sharma raised a new complaint (Electrical)", time: "2 hours ago", dot: "#e8a020" },
    { text: "Complaint CMP002 marked In Progress",             time: "5 hours ago", dot: "#2563eb" },
    { text: "New student Ananya Iyer added",                   time: "1 day ago",   dot: "#2d9e5f" },
    { text: "Notice posted: Hostel Fee Last Date",             time: "2 days ago",  dot: "#9333ea" },
    { text: "Complaint CMP003 resolved",                       time: "3 days ago",  dot: "#2d9e5f" }
  ];

  var html = "";
  for (var i = 0; i < activities.length; i++) {
    var act = activities[i];
    html +=
      "<div style='display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-bottom:1px solid rgba(229,224,213,0.5)'>" +
        "<div style='width:8px;height:8px;border-radius:50%;background:" + act.dot + ";margin-top:5px;flex-shrink:0'></div>" +
        "<div>" +
          "<div style='font-size:13px'>" + act.text + "</div>" +
          "<div style='font-size:11px;color:var(--text-grey);margin-top:2px'>" + act.time + "</div>" +
        "</div>" +
      "</div>";
  }

  el.innerHTML = html;
}


// --- Admin: Manage Students ---
function loadAdminStudents() {
  checkLogin("admin");
  fillSidebarUser();
  renderStudentsTable(students);
}

function renderStudentsTable(list) {
  var el = document.getElementById("students-table-body");
  if (!el) return;

  if (list.length === 0) {
    el.innerHTML = "<tr><td colspan='5'><div class='empty-state'><p class='empty-text'>No students found</p></div></td></tr>";
    return;
  }

  var html = "";
  for (var i = 0; i < list.length; i++) {
    var s = list[i];
    html +=
      "<tr>" +
        "<td>" +
          "<div style='display:flex;align-items:center;gap:10px'>" +
            "<div style='width:36px;height:36px;border-radius:10px;background:var(--yellow);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px'>" +
              getInitials(s.name) +
            "</div>" +
            "<div>" +
              "<div style='font-weight:600;font-size:14px'>" + s.name  + "</div>" +
              "<div style='font-size:12px;color:var(--text-grey)'>" + s.email + "</div>" +
            "</div>" +
          "</div>" +
        "</td>" +
        "<td><code style='background:var(--bg);padding:3px 8px;border-radius:6px'>" + s.id + "</code></td>" +
        "<td>" + s.course + " · " + s.year + "</td>" +
        "<td>" +
          (s.room
            ? "<span class='badge badge-resolved'>" + s.room + "</span>"
            : "<span class='badge badge-pending'>Unassigned</span>") +
        "</td>" +
        "<td>" +
          "<button class='btn btn-danger btn-sm' onclick='removeStudent(\"" + s.id + "\")'>Remove</button>" +
        "</td>" +
      "</tr>";
  }

  el.innerHTML = html;
}

function searchStudents() {
  var query = document.getElementById("student-search").value.toLowerCase();

  var filtered = [];
  for (var i = 0; i < students.length; i++) {
    var s = students[i];
    // Check if query matches name, room, or course
    if (s.name.toLowerCase().includes(query) ||
        s.room.toLowerCase().includes(query) ||
        s.course.toLowerCase().includes(query)) {
      filtered.push(s);
    }
  }

  renderStudentsTable(filtered);
}

function removeStudent(id) {
  if (!confirm("Are you sure you want to remove this student?")) return;

  // Find and remove student from array
  for (var i = 0; i < students.length; i++) {
    if (students[i].id === id) {
      students.splice(i, 1); // splice(index, 1) removes 1 item at index i
      break;
    }
  }

  renderStudentsTable(students);
  showToast("Student removed successfully");
}

function addStudent() {
  var name    = document.getElementById("new-student-name").value.trim();
  var course  = document.getElementById("new-student-course").value.trim();
  var contact = document.getElementById("new-student-contact").value.trim();
  var room    = document.getElementById("new-student-room").value;

  if (!name || !course) {
    showToast("Please fill name and course", "error");
    return;
  }

  var newStudent = {
    id:       "S00" + (students.length + 1),
    name:     name,
    email:    name.toLowerCase().replace(" ", "") + "@demo.com",
    room:     room,
    course:   course,
    year:     "1st Year",
    contact:  contact,
    joinDate: new Date().toLocaleDateString("en-IN")
  };

  students.push(newStudent);
  closeModal("add-student-modal");
  renderStudentsTable(students);
  showToast(name + " added successfully!");
}


// --- Admin: Manage Complaints ---
function loadAdminComplaints() {
  checkLogin("admin");
  fillSidebarUser();
  renderAdminComplaints(complaints);
}

function renderAdminComplaints(list) {
  var el = document.getElementById("admin-complaints-list");
  if (!el) return;

  // Sort by priority: High → Medium → Low
  var priorityOrder = { "High": 0, "Medium": 1, "Low": 2 };
  var sorted = list.slice().sort(function(a, b) {
    return priorityOrder[a.priority] - priorityOrder[b.priority];
  });

  var html = "";
  for (var i = 0; i < sorted.length; i++) {
    var c = sorted[i];

    var statusBadge   = "badge-pending";
    if (c.status === "In Progress") statusBadge = "badge-progress";
    if (c.status === "Resolved")    statusBadge = "badge-resolved";

    var priorityBadge = "badge-medium";
    if (c.priority === "High") priorityBadge = "badge-high";
    if (c.priority === "Low")  priorityBadge = "badge-low";

    html +=
      "<div style='background:white;border-radius:14px;border:1px solid var(--border);padding:18px 22px;margin-bottom:12px'>" +

        "<div class='flex-between' style='margin-bottom:8px'>" +
          "<span style='font-size:11px;font-family:monospace;color:var(--text-grey)'>" + c.id + "</span>" +
          "<div style='display:flex;gap:6px'>" +
            "<span class='badge " + priorityBadge + "'>" + c.priority + "</span>" +
            "<span class='badge " + statusBadge   + "'>" + c.status   + "</span>" +
          "</div>" +
        "</div>" +

        "<p style='font-size:15px;font-weight:600;margin-bottom:8px'>" + c.issue + "</p>" +

        "<div style='display:flex;gap:14px;font-size:13px;color:var(--text-grey);margin-bottom:12px'>" +
          "<span>👤 " + c.studentName + "</span>" +
          "<span>🏠 " + c.room       + "</span>" +
          "<span>📂 " + c.category   + "</span>" +
          "<span>📅 " + c.date       + "</span>" +
        "</div>" +

        // Action buttons (only show if not resolved)
        (c.status !== "Resolved" ?
          "<div style='display:flex;gap:8px'>" +
            (c.status !== "In Progress" ?
              "<button class='btn btn-outline btn-sm' onclick='updateComplaintStatus(\"" + c.id + "\", \"In Progress\")'>▶ Mark In Progress</button>"
            : "") +
            "<button class='btn btn-sm' style='background:rgba(45,158,95,0.1);color:var(--green);border:1px solid rgba(45,158,95,0.2)' " +
              "onclick='updateComplaintStatus(\"" + c.id + "\", \"Resolved\")'>✅ Mark Resolved</button>" +
          "</div>"
        : "<span style='font-size:13px;color:var(--green)'>✔ Complaint closed on " + c.resolvedDate + "</span>") +

      "</div>";
  }

  el.innerHTML = html || "<div class='empty-state'><div class='empty-icon'>✅</div><p class='empty-text'>No complaints</p></div>";
}

function updateComplaintStatus(id, newStatus) {
  // Find the complaint by id and update its status
  for (var i = 0; i < complaints.length; i++) {
    if (complaints[i].id === id) {
      complaints[i].status = newStatus;
      if (newStatus === "Resolved") {
        complaints[i].resolvedDate = new Date().toLocaleDateString("en-IN");
      }
      break;
    }
  }

  renderAdminComplaints(complaints);
  showToast("Complaint " + id + " marked as " + newStatus);
}


// --- Admin: Manage Notices ---
function loadAdminNotices() {
  checkLogin("admin");
  fillSidebarUser();
  renderAdminNotices();
}

function renderAdminNotices() {
  var el = document.getElementById("admin-notices-list");
  if (!el) return;

  var sorted = notices.slice().sort(function(a, b) {
    if (a.pinned && !b.pinned) return -1;
    if (!a.pinned && b.pinned) return 1;
    return 0;
  });

  var html = "";
  for (var i = 0; i < sorted.length; i++) {
    var n = sorted[i];
    html +=
      "<div style='background:white;border-radius:14px;border:1px solid var(--border);border-left:" +
        (n.pinned ? "4px solid var(--yellow)" : "1px solid var(--border)") +
        ";padding:20px 22px;margin-bottom:12px'>" +

        (n.pinned ? "<span class='badge badge-pending' style='margin-bottom:8px;display:inline-block'>📌 Pinned</span><br>" : "") +

        "<div class='flex-between' style='margin-bottom:8px'>" +
          "<strong style='font-size:15px'>" + n.title + "</strong>" +
          "<span style='font-size:12px;color:var(--text-grey)'>" + n.date + "</span>" +
        "</div>" +

        "<p style='font-size:14px;color:var(--text-grey);line-height:1.5;margin-bottom:12px'>" + n.body + "</p>" +

        "<div style='display:flex;gap:8px'>" +
          "<button class='btn btn-outline btn-sm' onclick='togglePin(\"" + n.id + "\")'>" +
            (n.pinned ? "📌 Unpin" : "📌 Pin") +
          "</button>" +
          "<button class='btn btn-danger btn-sm' onclick='deleteNotice(\"" + n.id + "\")'>🗑 Delete</button>" +
        "</div>" +

      "</div>";
  }

  el.innerHTML = html || "<div class='empty-state'><div class='empty-icon'>📢</div><p class='empty-text'>No notices yet</p></div>";
}

function postNotice() {
  var title  = document.getElementById("notice-title").value.trim();
  var body   = document.getElementById("notice-body").value.trim();
  var pinned = document.getElementById("notice-pinned").checked;

  if (!title || !body) {
    showToast("Please fill title and message", "error");
    return;
  }

  var newNotice = {
    id:       generateId("N"),
    title:    title,
    body:     body,
    pinned:   pinned,
    date:     new Date().toLocaleDateString("en-IN"),
    postedBy: "Admin"
  };

  notices.unshift(newNotice); // add to beginning
  closeModal("notice-modal");
  document.getElementById("notice-title").value = "";
  document.getElementById("notice-body").value  = "";
  renderAdminNotices();
  showToast("Notice posted successfully!");
}

function togglePin(id) {
  for (var i = 0; i < notices.length; i++) {
    if (notices[i].id === id) {
      notices[i].pinned = !notices[i].pinned; // ! flips true to false and false to true
      break;
    }
  }
  renderAdminNotices();
  showToast("Notice updated");
}

function deleteNotice(id) {
  if (!confirm("Delete this notice?")) return;
  for (var i = 0; i < notices.length; i++) {
    if (notices[i].id === id) {
      notices.splice(i, 1);
      break;
    }
  }
  renderAdminNotices();
  showToast("Notice deleted");
}
