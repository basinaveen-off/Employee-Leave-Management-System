# Employee Leave Management System (ELMS)

A web-based Employee Leave Management System developed using **FastAPI, Python, SQLAlchemy, MySQL, and Jinja2**. The system simplifies employee leave applications, administrative approvals, leave balance management, and unauthorized absence tracking through a centralized platform.

## Project Overview

The Employee Leave Management System provides separate interfaces for employees and administrators.

Employees can apply for leave, monitor their leave balances, and track application statuses. Administrators can manage employee records, review leave applications, approve or reject requests, update leave allocations, manage holidays, and record unauthorized absences.

The application includes validation rules to ensure accurate leave calculations and prevent invalid or overlapping leave applications.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | Web framework and routing |
| SQLAlchemy | ORM and database operations |
| MySQL | Relational database |
| Jinja2 | Server-side HTML templating |
| HTML5 | Page structure |
| CSS3 | Styling and responsive layouts |
| JWT | Authentication |
| Argon2 | Password hashing |
| python-dotenv | Environment variable management |

**Note:** This project uses server-side rendering with Jinja2 and does not require JavaScript.

## Main Features

### 1. Authentication and Authorization
- Secure employee and administrator login.
- Role-based access control.
- JWT-based authentication using HTTP-only cookies.
- Password hashing using Argon2.
- Protected routes for employee and administrator access.

### 2. Employee Management (Admin)
- Add new employees.
- View all registered employees.
- Edit employee information.
- Manage employee profile details.
- Prevent duplicate email registrations.

### 3. Employee Dashboard
- View personal dashboard.
- Check Casual, Sick, and Earned Leave balances.
- View total leave requests.
- Track Pending, Approved, and Rejected applications.
- View leave application history.

### 4. Leave Application
- Apply for different types of leave.
- Select leave start and end dates.
- Provide a reason for leave.
- Validate leave dates and available balances.
- Prevent overlapping Pending or Approved leave requests.
- Calculate working days automatically.
- Exclude weekends and registered holidays.
- Reject applications containing no working days.
- Restrict leave applications to the current calendar year.

### 5. Leave Approval and Rejection (Admin)
- View employee leave requests.
- Approve or reject pending applications.
- Prevent overlapping approved leave requests.
- Validate available leave balance before approval.
- Automatically deduct leave balance after approval.
- Maintain application status and history.
- Rejected applications do not deduct leave balance.

### 6. Leave Balance Management
- View employee leave balances.
- Update leave allocations.
- Maintain separate balances for each employee and leave type.
- Track total and used leave days.
- Prevent reducing allocations below already-used leave days.

### 7. Holiday Management
- Add public holidays and other registered holidays.
- View holiday records.
- Delete holiday records.
- Prevent duplicate holiday dates.
- Automatically exclude registered holidays from working-day calculations.

### 8. Unauthorized Absence Management
- Record employee unauthorized absences.
- Prevent duplicate absence records for the same employee and date.
- Prevent recording absences on weekends and registered holidays.
- Prevent recording absences during approved leave.
- Automatically deduct one day from the selected leave balance when sufficient balance is available.
- Maintain unauthorized absence history.

## Leave Calculation Rules

The system follows these rules when processing leave applications:

1. Saturdays and Sundays are excluded from working days.
2. Registered holidays are excluded from working days.
3. Leave requests must have valid start and end dates.
4. Leave requests cannot contain past dates.
5. Leave applications are restricted to the current calendar year.
6. Overlapping Pending or Approved leave requests are not permitted.
7. Leave applications with zero working days are rejected.
8. Leave balance is deducted only after administrator approval.

## Project Structure

```text
Employee-Leave-Management-System/
│
├── app/
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── admin.py
│   │   └── employee.py
│   │
│   ├── database.py
│   ├── models.py
│   └── security.py
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── admin_dashboard.html
│   ├── employee_dashboard.html
│   ├── add_employee.html
│   ├── all_emp.html
│   ├── edit_emp.html
│   ├── apply_leave.html
│   ├── admin_leave_balances.html
│   ├── manage_holidays.html
│   └── unauthorized_absence.html
│
├── main.py
├── update_db.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or later
- MySQL Server
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/basinaveen-off/Employee-Leave-Management-System.git
```

Navigate to the project directory:

```bash
cd Employee-Leave-Management-System
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure MySQL Database

Create a MySQL database:

```sql
CREATE DATABASE employee_leave;
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project root directory.

Add your own database connection details and JWT secret:

```env
DATABASE_URL=mysql+pymysql://YOUR_USERNAME:YOUR_PASSWORD@localhost/employee_leave

JWT_SECRET_KEY=YOUR_SECRET_KEY
```

**Important:** Never upload your `.env` file or expose database passwords and JWT secrets on GitHub.

### Step 6: Initialize or Update the Database

Run the database setup script:

```bash
python update_db.py
```

### Step 7: Start the Application

```bash
uvicorn main:app --reload
```

Open your browser and visit:

```text
http://127.0.0.1:8000
```

## User Roles

| Administrator | Employee |
|---|---|
| Manage employees | View personal dashboard |
| View leave requests | Apply for leave |
| Approve or reject leave | View leave balances |
| Update leave allocations | Track leave history |
| Manage holidays | View application status |
| Record unauthorized absences | — |

## Database Models

The application uses the following main database models:

- **Employee:** Stores employee details, login credentials, roles, and profile information.
- **LeaveRequest:** Stores employee leave applications, dates, reasons, and approval status.
- **LeaveBalance:** Maintains leave allocations and used leave days for each employee and leave type.
- **Holiday:** Stores registered holidays used in working-day calculations.
- **AttendanceRecord:** Maintains unauthorized absence records and related deduction information.

## Security

Security measures implemented in this project include:

- JWT-based authentication.
- HTTP-only authentication cookies.
- Argon2 password hashing.
- Role-based route protection.
- Environment variables for sensitive configuration.
- Server-side validation of submitted data.

## Future Enhancements

Potential improvements for future versions include:

- Email notifications for leave approvals and rejections.
- Employee profile picture upload improvements.
- Leave reports and analytics.
- Export leave records to Excel or PDF.
- Password reset functionality.

## Author

**Naveen**

GitHub: [basinaveen-off](https://github.com/basinaveen-off)

## License

This project is developed for educational and demonstration purposes. Add an open-source license if you intend to distribute it under specific reuse permissions.

---

**Employee Leave Management System (ELMS)**  
*Simplifying Employee Leave Management Through Automation.*
