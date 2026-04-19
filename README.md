# Smart Expense Tracker

A full-stack web application designed to help you intelligently manage your finances, featuring a built-in Smart AI engine that analyzes your spending habits and provides personalized savings insights.

## ✨ Features
* **Modern Premium UI:** A beautiful, responsive "Glassmorphism" light-mode design with fluid animations.
* **Smart AI Insights:** A native rule-based Python AI engine that analyzes your salary against your category spending to provide actionable financial advice.
* **Full CRUD Functionality:** Add, edit, and instantly delete your expenses.
* **Interactive Analytics:** Visual Donut charts rendered with Chart.js to help you visualize where your money goes.
* **Data Export:** Export your entire financial history to CSV or download a beautifully formatted PDF report (which includes your AI insights!).
* **Secure Authentication:** JWT-based stateless authentication with password hashing.

## 🛠️ Technology Stack
* **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-JWT-Extended
* **Database:** SQLite
* **Frontend:** Vanilla HTML, CSS3, JavaScript (Fetch API)
* **Visualization:** Chart.js

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone <your-github-repo-url>
   cd expense_tracker
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Application:**
   ```bash
   python run.py
   ```

5. Open your web browser and go to `http://127.0.0.1:5000`
