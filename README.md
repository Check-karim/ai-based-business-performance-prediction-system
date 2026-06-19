# BizPredict AI — RISA Performance Prediction System

An AI-driven web application built for the **Rwanda Information Society Authority (RISA)** to forecast digital service performance, staff productivity, and system demand using machine learning. Built with **Python (Flask)**, **MySQL**, and **scikit-learn**.

## RISA Strategic Goals

- **Predict usage** of digital services (Irembo, e-government platforms)
- **Analyze staff productivity** across teams and reporting periods
- **Forecast system demand** or downtime risks before they impact citizens
- **Improve service delivery efficiency** with data-driven planning

## Features

- **Homepage** — RISA-focused overview with role-based use cases
- **About Us** — Mission, technology, and how the AI supports public digital services
- **Login & Register** — Secure authentication with hashed passwords
- **User Dashboard** — Input metrics, view forecasts, and track prediction history
- **Admin Dashboard** — Manage users, analyze system trends, configure oversight, and decide from reports
- **AI Engine** — Gradient boosting models for revenue/profit and performance forecasting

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

### For RISA Staff (Normal Users)

| Use Case | What you can do in the system |
|----------|-------------------------------|
| **Input** | Register and log in; submit monthly/yearly metrics (service volume, costs, workforce, outreach spend, citizens served); generate AI predictions |
| **View** | See forecasted revenue, profit, performance score (0–100), and confidence %; compare submitted vs. predicted values |
| **Track** | Browse last 10 predictions and metric submissions; monitor score/confidence trends; document delivery history for reviews |

**Additional staff capabilities:**

- Secure account registration with validated name and username
- Password-protected login and logout
- Period-based reporting (select month and year per submission)
- Instant flash feedback after each prediction run
- Personal dashboard scoped to your own data only
- History tables for predictions and submitted metrics
- Productivity context via workforce and service volume inputs
- Early warning when scores drop — useful for capacity planning

**Typical RISA tasks:**

1. Log Irembo or e-government service volumes for the reporting period
2. Enter operating costs, team size, and outreach spend
3. Record citizen transactions or users served
4. Click **Generate Prediction** for AI forecasts
5. Review history before unit meetings or quarterly reviews

### For RISA Administrators

| Use Case | What you can do in the system |
|----------|-------------------------------|
| **Manage** | View all staff accounts; see per-user metrics and prediction counts; delete inactive users; enforce role-based access |
| **Configure** | Admin-only dashboard; secure hashed credentials; centralized MySQL storage; standardized Excel/PDF exports |
| **Analyze** | Organization-wide KPIs (users, metrics, predictions, avg. performance); recent predictions feed; cross-team activity comparison |
| **Decide** | Download Excel/PDF reports; plan ICT capacity; allocate staff and budget; prioritize low-performing units |

**Additional admin capabilities:**

- Four live stat cards: total users, metrics submitted, predictions made, average performance
- Registered users table with email, join date, and activity counts
- Recent predictions table across all staff (last 10)
- One-click **Download Excel** for full spreadsheet analysis
- One-click **Download PDF** for leadership summaries
- Safe user deletion (cascades related metrics and predictions)
- Protection against deleting admin accounts
- Redirect and permission checks if a staff user tries to access admin pages

**Typical RISA leadership tasks:**

1. Log in with admin credentials
2. Review adoption — how many units are submitting data
3. Check organization-wide average performance score
4. Identify teams with low scores or low submission activity
5. Export Excel or PDF reports for planning and stakeholder meetings
6. Remove duplicate or inactive accounts to keep data clean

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
