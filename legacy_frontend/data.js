// ================================================
// data.js — All the fake data for our project
// Think of this as our "database" stored in JS
// ================================================

// ---- WHAT IS AN OBJECT? ----
// An object holds related data together using key: value pairs
// Example: { name: "Rahul", age: 20 }

// ---- WHAT IS AN ARRAY? ----
// An array is a LIST of things: [item1, item2, item3]
// An array of objects = a list of records (like a database table)


// ================================================
// STUDENTS DATA
// This is an array (list) of student objects
// Each student object has: id, name, email, room, course, year, contact
// ================================================

var students = [
  {
    id: "S001",
    name: "Rahul Sharma",
    email: "rahul@demo.com",
    room: "A-101",
    course: "B.Tech CSE",
    year: "2nd Year",
    contact: "9876543210",
    joinDate: "15 July 2024"
  },
  {
    id: "S002",
    name: "Priya Patel",
    email: "priya@demo.com",
    room: "B-204",
    course: "B.Tech ECE",
    year: "3rd Year",
    contact: "9876543211",
    joinDate: "12 July 2023"
  },
  {
    id: "S003",
    name: "Arjun Mehta",
    email: "arjun@demo.com",
    room: "A-103",
    course: "B.Tech ME",
    year: "1st Year",
    contact: "9876543212",
    joinDate: "10 July 2025"
  },
  {
    id: "S004",
    name: "Sneha Reddy",
    email: "sneha@demo.com",
    room: "C-301",
    course: "BCA",
    year: "2nd Year",
    contact: "9876543213",
    joinDate: "18 July 2024"
  },
  {
    id: "S005",
    name: "Karan Singh",
    email: "karan@demo.com",
    room: "B-202",
    course: "B.Tech IT",
    year: "4th Year",
    contact: "9876543214",
    joinDate: "14 July 2022"
  },
  {
    id: "S006",
    name: "Ananya Iyer",
    email: "ananya@demo.com",
    room: "",             // empty string = no room assigned yet
    course: "MCA",
    year: "1st Year",
    contact: "9876543215",
    joinDate: "20 July 2025"
  }
];


// ================================================
// ROOMS DATA
// capacity = max students allowed
// occupied = how many are currently in the room
// occupants = list of student names in that room
// ================================================

var rooms = [
  {
    id: "A-101",
    block: "A",
    floor: "1st Floor",
    capacity: 2,
    occupied: 1,
    type: "Double Room",
    facilities: ["AC", "WiFi"],
    occupants: ["Rahul Sharma"]
  },
  {
    id: "A-102",
    block: "A",
    floor: "1st Floor",
    capacity: 2,
    occupied: 0,
    type: "Double Room",
    facilities: ["WiFi"],
    occupants: []
  },
  {
    id: "A-103",
    block: "A",
    floor: "1st Floor",
    capacity: 3,
    occupied: 1,
    type: "Triple Room",
    facilities: ["WiFi"],
    occupants: ["Arjun Mehta"]
  },
  {
    id: "B-201",
    block: "B",
    floor: "2nd Floor",
    capacity: 1,
    occupied: 0,
    type: "Single Room",
    facilities: ["AC", "WiFi", "TV"],
    occupants: []
  },
  {
    id: "B-202",
    block: "B",
    floor: "2nd Floor",
    capacity: 2,
    occupied: 1,
    type: "Double Room",
    facilities: ["AC", "WiFi"],
    occupants: ["Karan Singh"]
  },
  {
    id: "B-204",
    block: "B",
    floor: "2nd Floor",
    capacity: 2,
    occupied: 1,
    type: "Double Room",
    facilities: ["WiFi"],
    occupants: ["Priya Patel"]
  },
  {
    id: "C-301",
    block: "C",
    floor: "3rd Floor",
    capacity: 2,
    occupied: 1,
    type: "Double Room",
    facilities: ["AC", "WiFi"],
    occupants: ["Sneha Reddy"]
  },
  {
    id: "C-302",
    block: "C",
    floor: "3rd Floor",
    capacity: 3,
    occupied: 0,
    type: "Triple Room",
    facilities: ["WiFi"],
    occupants: []
  }
];


// ================================================
// COMPLAINTS DATA
// status can be: "Pending", "In Progress", "Resolved"
// priority can be: "High", "Medium", "Low"
// ================================================

var complaints = [
  {
    id: "CMP001",
    studentName: "Rahul Sharma",
    room: "A-101",
    category: "Electrical",
    issue: "Fan not working since 2 days, please fix urgently",
    priority: "High",
    status: "Pending",
    date: "18 July 2025",
    resolvedDate: ""
  },
  {
    id: "CMP002",
    studentName: "Priya Patel",
    room: "B-204",
    category: "Plumbing",
    issue: "Water leakage from bathroom tap, wasting water",
    priority: "High",
    status: "In Progress",
    date: "17 July 2025",
    resolvedDate: ""
  },
  {
    id: "CMP003",
    studentName: "Arjun Mehta",
    room: "A-103",
    category: "Cleaning",
    issue: "Room not cleaned for 3 days, need immediate cleaning",
    priority: "Medium",
    status: "Resolved",
    date: "15 July 2025",
    resolvedDate: "16 July 2025"
  },
  {
    id: "CMP004",
    studentName: "Sneha Reddy",
    room: "C-301",
    category: "WiFi",
    issue: "Internet very slow, keeps disconnecting every hour",
    priority: "Medium",
    status: "Pending",
    date: "19 July 2025",
    resolvedDate: ""
  },
  {
    id: "CMP005",
    studentName: "Karan Singh",
    room: "B-202",
    category: "Furniture",
    issue: "Chair is broken, need replacement",
    priority: "Low",
    status: "In Progress",
    date: "16 July 2025",
    resolvedDate: ""
  }
];


// ================================================
// NOTICES DATA
// pinned = true means show at top always
// ================================================

var notices = [
  {
    id: "N001",
    title: "Electricity Maintenance Sunday",
    body: "Power will be off from 2 PM to 5 PM on Sunday 20 July. Please charge your devices in advance and plan accordingly.",
    date: "18 July 2025",
    pinned: true,
    postedBy: "Admin"
  },
  {
    id: "N002",
    title: "Hostel Fee Last Date - July 25",
    body: "Hostel fee for Semester 5 must be paid by July 25, 2025. A late fee of Rs 500 will be charged after the due date. Pay at the hostel office.",
    date: "17 July 2025",
    pinned: true,
    postedBy: "Admin"
  },
  {
    id: "N003",
    title: "Guest Entry Policy Updated",
    body: "Guests are now allowed only between 10 AM and 8 PM. All guests must register at the gate with a valid ID. No overnight guests allowed.",
    date: "15 July 2025",
    pinned: false,
    postedBy: "Warden"
  },
  {
    id: "N004",
    title: "Annual Sports Day Registrations Open",
    body: "Register for Annual Sports Day events before July 22. Events include cricket, badminton, chess, and table tennis. Contact the sports secretary to register.",
    date: "14 July 2025",
    pinned: false,
    postedBy: "Admin"
  }
];


// ================================================
// MESS MENU DATA
// This is an object where keys are day names
// Each day has 4 meals: breakfast, lunch, snacks, dinner
// ================================================

var messMenu = {
  Monday: {
    breakfast: "Aloo Poha + Masala Chai",
    lunch:     "Dal Tadka + Steamed Rice + Roti + Salad",
    snacks:    "Samosa + Tea",
    dinner:    "Paneer Butter Masala + Naan + Dal"
  },
  Tuesday: {
    breakfast: "Idli (4 pcs) + Sambar + Coconut Chutney",
    lunch:     "Rajma + Steamed Rice + Roti + Salad",
    snacks:    "Vada Pav + Tea",
    dinner:    "Aloo Gobi + Roti + Dal + Rice"
  },
  Wednesday: {
    breakfast: "Upma + Banana + Juice",
    lunch:     "Chole Bhature",
    snacks:    "Biscuits + Cold Drink",
    dinner:    "Mix Vegetable + Roti + Khichdi"
  },
  Thursday: {
    breakfast: "Aloo Paratha (2 pcs) + Curd + Pickle",
    lunch:     "Dal Makhani + Steamed Rice + Roti",
    snacks:    "Bread Pakora + Tea",
    dinner:    "Kadhi Pakora + Rice + Roti"
  },
  Friday: {
    breakfast: "Puri (4 pcs) + Aloo Bhaji",
    lunch:     "Chana Masala + Rice + Roti",
    snacks:    "Nachos + Nimbu Pani",
    dinner:    "Dal Fry + Jeera Rice + Roti"
  },
  Saturday: {
    breakfast: "Masala Dosa + Sambar + Chutney",
    lunch:     "Veg Biryani + Raita + Salad",
    snacks:    "Instant Noodles + Tea",
    dinner:    "Dum Aloo + Roti + Salad"
  },
  Sunday: {
    breakfast: "Puri + Suji Halwa + Pickle",
    lunch:     "Special Sunday Thali (full meal)",
    snacks:    "Ice Cream",
    dinner:    "Shahi Paneer + Naan + Kheer"
  }
};


// ================================================
// LOGIN CREDENTIALS
// This checks who can login and with what role
// ================================================

var loginCredentials = [
  {
    email: "student@demo.com",
    password: "student123",
    role: "student",
    name: "Rahul Sharma"
  },
  {
    email: "admin@demo.com",
    password: "admin123",
    role: "admin",
    name: "Admin"
  }
];


// ================================================
// CURRENTLY LOGGED IN USER
// We store this when someone logs in
// null means nobody is logged in yet
// ================================================

var currentUser = null;
