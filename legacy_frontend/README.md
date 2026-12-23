# 🏠 HostelHub — Hostel Management System

> Built with plain HTML, CSS, and JavaScript — no frameworks, no libraries, no complexity.
> Every line of code is commented and explained for beginners.

---

## 🔐 Demo Login

| Role    | Email             | Password   |
|---------|-------------------|------------|
| Student | student@demo.com  | student123 |
| Admin   | admin@demo.com    | admin123   |

---

## ▶️ How to Run

1. Download and unzip the project
2. Open the folder in VS Code
3. Install the **Live Server** extension
4. Right-click `index.html` → **Open with Live Server**
5. Done! Login and explore.

---

## 📁 Files Explained (in simple terms)

| File | What it does |
|---|---|
| `index.html` | The login page — first page you see |
| `student-dashboard.html` | Student home page with stats and today's mess |
| `complaints.html` | Raise and view complaints |
| `mess.html` | Full weekly mess menu |
| `notices.html` | Hostel announcements |
| `admin.html` | Admin panel — manage students, complaints, notices |
| `style.css` | All the styling — colors, layout, fonts |
| `data.js` | All the fake data — students, rooms, complaints |
| `app.js` | All the logic — what happens when buttons are clicked |

---

## 🧠 Concepts You Learn From This Project

| Concept | Where it's used |
|---|---|
| HTML structure | Every page |
| CSS Flexbox | Sidebar + card layouts |
| CSS Grid | Stats cards, 2-column layouts |
| CSS Variables | Colors defined once, used everywhere |
| JS Variables | Storing data and state |
| JS Arrays | List of students, complaints, notices |
| JS Objects | Each student, room, complaint is an object |
| JS Loops | Looping through students to display them |
| JS Functions | Every button click runs a function |
| JS DOM | `getElementById`, `innerHTML`, `classList` |
| `localStorage` | Saving the logged-in user |
| JS Events | `onclick`, `oninput` |
| CSS Animations | Cards sliding up on load |
| Modals | Popup dialogs for forms |

---

## ✨ Features

**Student Side:**
- Login with role selection
- Dashboard with greeting, stats, today's mess, recent notices
- Raise complaints with category and priority
- Filter complaints by status
- Full weekly mess menu with day tabs
- Notice board with pinned notices

**Admin Side:**
- Dashboard with stats and bar chart
- Manage students: add, remove, search
- Manage complaints: update status (Pending → In Progress → Resolved)
- Post, pin, and delete notices
- Tab navigation within one page

---

## 🎨 How to Customize

| What to change | Where |
|---|---|
| Hostel name | Search "HostelHub" in all files, replace with your name |
| Colors | Change `--yellow`, `--dark` etc. in `style.css` top section |
| Student names | Edit the `students` array in `data.js` |
| Mess menu | Edit the `messMenu` object in `data.js` |
| Room numbers | Edit the `rooms` array in `data.js` |
| Notices | Edit the `notices` array in `data.js` |
| Login credentials | Edit `loginCredentials` array in `data.js` |

---

## 👨‍💻 Built by

**[Your Name Here]**
- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your Name](https://linkedin.com/in/yourname)

---

## 📄 License
MIT — free to use, modify, and share.
