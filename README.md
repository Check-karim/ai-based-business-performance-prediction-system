# BizPredict AI — Business Performance Prediction System

An AI-driven web application that forecasts business revenue, profit, and performance scores using machine learning. Built with **Python (Flask)**, **MySQL**, and **scikit-learn**.

## Features

- **Homepage** — Modern landing page with product overview
- **About Us** — Mission, technology, and how the AI works
- **Login & Register** — Secure authentication with hashed passwords
- **User Dashboard** — Submit business metrics and receive AI predictions
- **Admin Dashboard** — View system stats, manage users, monitor predictions
- **AI Engine** — Gradient boosting models for revenue/profit forecasting

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Backend    | Python 3.10+, Flask                 |
| Database   | MySQL 8.0+                          |
| ML         | scikit-learn (GradientBoosting)     |
| Frontend   | HTML, CSS (custom modern UI)        |

## Prerequisites

- Python 3.10 or higher
- MySQL Server 8.0 or higher
- pip (Python package manager)

## Installation

### 1. Clone or navigate to the project

```bash
cd "business prediction performance"
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up the database

Start MySQL, then import the schema:

```bash
mysql -u root -p < database.sql
```

Or open `database.sql` in MySQL Workbench and execute it.

### 5. Configure environment variables

Copy the example env file and edit your MySQL credentials:

```bash
copy .env.example .env
```

Edit `.env`:

```env
SECRET_KEY=your-random-secret-key
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=business_prediction_db
```

### 6. Run the application

```bash
python app.py
```

Open your browser at **http://localhost:5000**

## Default Admin Credentials

| Field    | Value  |
|----------|--------|
| Username | `admin` |
| Password | `admin` |

> Change the admin password in production.

## Usage

### For Users

1. Register a new account from the homepage
2. Log in and go to **Dashboard**
3. Enter business metrics (revenue, expenses, employees, marketing spend, customers)
4. Click **Generate Prediction** to receive AI forecasts

### For Admins

1. Log in with admin credentials
2. View system-wide statistics
3. Manage registered users
4. Monitor recent predictions across all users
5. Download full system reports as **Excel** or **PDF** from the admin dashboard

## Project Structure

```
business prediction performance/
├── app.py                  # Flask application & routes
├── config.py               # Configuration settings
├── database.sql            # MySQL schema & seed data
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── models/
│   └── predictor.py        # AI prediction engine
├── utils/
│   └── db.py               # Database helper functions
├── static/
│   ├── css/style.css       # Modern UI styles
│   └── js/main.js          # Client-side scripts
├── templates/              # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── about.html
│   ├── login.html
│   ├── register.html
│   ├── admin_dashboard.html
│   └── user_dashboard.html
└── .cursor/rules/          # Cursor AI project rules
```

## API Routes

| Route              | Method | Description              |
|--------------------|--------|--------------------------|
| `/`                | GET    | Homepage                 |
| `/about`           | GET    | About page               |
| `/login`           | GET/POST | User login             |
| `/register`        | GET/POST | User registration      |
| `/logout`          | GET    | Log out                  |
| `/dashboard`       | GET    | User dashboard           |
| `/predict`         | POST   | Submit metrics & predict |
| `/admin`           | GET    | Admin dashboard          |
| `/admin/download-report/excel` | GET | Download Excel report |
| `/admin/download-report/pdf`   | GET | Download PDF report   |
| `/admin/delete-user/<id>` | POST | Delete user    |

## License

MIT License — free to use and modify.
