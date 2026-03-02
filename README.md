# 🏢 Building Maintenance Request System

A comprehensive, role-based web application to manage building maintenance requests. Built with Python, Flask, SQLite, and Bootstrap 5.

## ✨ Features

- **Role-Based Access Control**: Separate views and functionalities for Tenants and Admins.
- **Tenant Portal**: Submit maintenance requests, view status of previous requests, and edit pending requests.
- **Image Uploads**: Tenants can attach photos to better describe maintenance issues.
- **Comments System**: Threaded discussions on tickets allow tenants and staff to provide updates and clarification.
- **Admin Assignment**: Admins can delegate tasks to specific maintenance staff or members.
- **Admin Dashboard**: Overview statistics of all requests, sortable/filterable tables to quickly find issues by status or priority.
- **Status Tracking**: Requests progress through `Pending`, `In Progress`, and `Completed` states.
- **Priority Signaling**: High priority requests are visually highlighted (Red for High, Orange for Medium).
- **Secure Authentication**: Password hashing using Werkzeug and session management using Flask-Login.

---

## 🛠 Tech Stack

- **Backend**: Python 3.11+, Flask
- **Database**: SQLite, Flask-SQLAlchemy (ORM)
- **Authentication**: Flask-Login, Werkzeug Security
- **Frontend**: HTML5, CSS3, Bootstrap 5 (CDN), Bootstrap Icons

---

## 🚀 Setup & Installation Guide

Follow these steps to get the project running on your local machine.

### 1. Prerequisites
Ensure you have Python 3.11 or newer installed on your system.
You can check your Python version by running:
```bash
python --version
```

### 2. Clone/Navigate to the Project Directory
Open your terminal and navigate to the project folder:
```bash
cd "Building Maintenance Request System"
```

### 3. Create and Activate a Virtual Environment
It is highly recommended to use a virtual environment to manage dependencies.
```bash
# Create the virtual environment
python3 -m venv venv

# Activate on macOS/Linux:
source venv/bin/activate

# Activate on Windows:
venv\Scripts\activate
```

### 4. Install Dependencies
Install all required Python packages using `pip`:
```bash
pip install -r requirements.txt
```

### 5. Initialize the Database & Admin User
The SQLite database (`database.db`) will be created automatically. To seed the initial Admin account into the database, run the custom CLI command:
```bash
flask seed-admin
```

✅ **Default Admin Credentials**:
- **Email**: `admin@example.com`
- **Password**: `admin123`

---

## 💻 How to Run the Application

Once the setup is complete, you can start the Flask development server by running:

```bash
python app.py
```

The server will start running. Open your web browser and navigate to:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

### 🧪 Testing the Flow
1. **As an Admin**: Log in using the default admin credentials above. You will see the Admin Dashboard with statistics and all pending requests.
2. **As a Tenant**: Click on "Register" in the navigation bar to create a new tenant account. Once registered and logged in, you can create new maintenance tickets and track their statuses.
