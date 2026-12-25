from fastapi import APIRouter, Request, Form, Depends, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Employee, LeaveRequest , LeaveBalance, AttendanceRecord , Holiday
from app.security import (
    get_current_admin,
    hash_password
)
from datetime import date , timedelta
from urllib.parse import quote

router = APIRouter()
templates = Jinja2Templates(directory="templates")


def calculate_working_days(start_date, end_date, db):

    holidays = {
        holiday_date
        for holiday_date, in db.query(Holiday.holiday_date).filter(
            Holiday.holiday_date >= start_date,
            Holiday.holiday_date <= end_date
        ).all()
    }

    working_days = 0
    current_date = start_date

    while current_date <= end_date:

        # Monday = 0, Sunday = 6
        if current_date.weekday() < 5 and current_date not in holidays:
            working_days += 1

        current_date += timedelta(days=1)

    return working_days



@router.get("/dashboard")
def dashboard(
    request: Request,
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    total_employees = db.query(Employee).filter(
        Employee.role == "employee"
    ).count()

    pending_requests = db.query(LeaveRequest).filter(
        LeaveRequest.status == "Pending"
    ).count()

    approved_requests = db.query(LeaveRequest).filter(
        LeaveRequest.status == "Approved"
    ).count()

    rejected_requests = db.query(LeaveRequest).filter(
        LeaveRequest.status == "Rejected"
    ).count()

    leave_requests = db.query(
    LeaveRequest, Employee
    ).join(
        Employee,
        LeaveRequest.emp_id == Employee.emp_id
    ).order_by(
        LeaveRequest.lv_id.desc()
    ).all()


    absence_records = db.query(
        AttendanceRecord, Employee
    ).join(
        Employee,
        AttendanceRecord.emp_id == Employee.emp_id
    ).order_by(
        AttendanceRecord.attendance_date.desc()
    ).all()


    return templates.TemplateResponse(
        request=request,
        name="admin_dashboard.html",
        context={
            "total_employees": total_employees,
            "pending_requests": pending_requests,
            "approved_requests": approved_requests,
            "rejected_requests": rejected_requests,
            "leave_requests": leave_requests,
            "absence_records": absence_records
        }
    )

@router.get("/add_emp")
def add_emp(
    req: Request,
    admin: Employee = Depends(get_current_admin)
):
    return templates.TemplateResponse(
        request=req,
        name="add_employee.html"
    )

@router.post("/add_emp")
def create_emp(
    req: Request,
    name: str = Form(...),
    email: str = Form(...),
    image: str = Form(""),
    password: str = Form(...),
    confirm_password: str = Form(...),
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    existing_employee = db.query(Employee).filter(
        Employee.email == email
    ).first()

    if existing_employee:
        return {"message": "Employee already exists"}

    if password != confirm_password:
        return {"message": "Passwords do not match!"}

    hashed_password = hash_password(password)

    new_emp = Employee(
        name=name,
        email=email,
        password=hashed_password,
        role="employee",
        image=image
    )

    db.add(new_emp)
    db.commit()

    return RedirectResponse(
        url="/dashboard",
        status_code=status.HTTP_303_SEE_OTHER
    )

@router.get("/all_emp")
def employees_page(
    req: Request,
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    employees = db.query(Employee).filter(
        Employee.role == "employee"
    ).all()

    return templates.TemplateResponse(
        request=req,
        name="all_emp.html",
        context={
            "employees": employees
        }
    )

@router.get("/edit_emp/{emp_id}")
def edit_employee_page(
    req: Request,
    emp_id: int,
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.emp_id == emp_id,
        Employee.role == "employee"
    ).first()

    if not employee:
        return {"message": "Employee not found!"}

    return templates.TemplateResponse(
        request=req,
        name="edit_emp.html",
        context={
            "employee": employee
        }
    )

@router.post("/edit-emp/{emp_id}")
def update_employee(
    request: Request,
    emp_id: int,
    name: str = Form(...),
    email: str = Form(...),
    image: str = Form(""),
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.emp_id == emp_id,
        Employee.role == "employee"
    ).first()

    if not employee:
        return {"message": "Employee not found!"}

    existing_employee = db.query(Employee).filter(
        Employee.email == email,
        Employee.emp_id != emp_id
    ).first()

    if existing_employee:
        return {"message": "Email already exists!"}

    employee.name = name
    employee.email = email
    employee.image = image.strip() or None

    db.commit()

    return RedirectResponse(
        url="/all_emp",
        status_code=status.HTTP_303_SEE_OTHER
    )

@router.get("/leave_requests")
def view_leave_requests(
    admin: Employee = Depends(get_current_admin)
):
    return RedirectResponse(
        url="/dashboard",
        status_code=status.HTTP_303_SEE_OTHER
    )



@router.post("/leave_requests/{lv_id}/approve")
def approve_leave_request(
    lv_id: int,
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    leave = db.query(LeaveRequest).filter(
        LeaveRequest.lv_id == lv_id
    ).with_for_update().first()

    if not leave:
        return RedirectResponse(
            url="/dashboard?message=Request+not+found",
            status_code=status.HTTP_303_SEE_OTHER
        )

    if leave.status != "Pending":
        return RedirectResponse(
            url="/dashboard?message=Request+already+processed",
            status_code=status.HTTP_303_SEE_OTHER
        )

    # Leave requests must be within one calendar year.
    if leave.start_date.year != leave.end_date.year:
        return RedirectResponse(
            url="/dashboard?message=Leave+must+be+within+one+year",
            status_code=status.HTTP_303_SEE_OTHER
        )
    # Only approve leave requests for the current calendar year.
    if leave.start_date.year != date.today().year:
        return RedirectResponse(
        url="/dashboard?message=Only+current+year+leave+requests+can+be+approved",
        status_code=status.HTTP_303_SEE_OTHER
    )

    # Prevent overlapping approved leave.
    overlapping_approved_leave = db.query(LeaveRequest).filter(
        LeaveRequest.emp_id == leave.emp_id,
        LeaveRequest.lv_id != leave.lv_id,
        LeaveRequest.status == "Approved",
        LeaveRequest.start_date <= leave.end_date,
        LeaveRequest.end_date >= leave.start_date
    ).first()

    if overlapping_approved_leave:
        return RedirectResponse(
            url="/dashboard?message=Overlapping+leave+already+approved",
            status_code=status.HTTP_303_SEE_OTHER
        )

    # Calculate working days.
    requested_days = calculate_working_days(
        leave.start_date,
        leave.end_date,
        db
    )

    # Deduct balance only when working days exist.
    if requested_days > 0:

        balance = db.query(LeaveBalance).filter(
            LeaveBalance.emp_id == leave.emp_id,
            LeaveBalance.lv_type == leave.lv_type,
            LeaveBalance.year == leave.start_date.year
        ).with_for_update().first()

        if not balance:
            return RedirectResponse(
                url="/dashboard?message=Leave+balance+not+found",
                status_code=status.HTTP_303_SEE_OTHER
            )

        available_days = balance.total_lvs - balance.used_lvs

        if requested_days > available_days:
            return RedirectResponse(
                url="/dashboard?message=Insufficient+leave+balance",
                status_code=status.HTTP_303_SEE_OTHER
            )

        balance.used_lvs += requested_days

    # Approval must happen outside the working-day condition.
    leave.status = "Approved"

    db.commit()

    return RedirectResponse(
        url="/dashboard?message=Request+approved",
        status_code=status.HTTP_303_SEE_OTHER
    )


@router.post("/leave_requests/{lv_id}/reject")
def reject_leave_request(
    lv_id: int,
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    leave = db.query(LeaveRequest).filter(
        LeaveRequest.lv_id == lv_id
    ).with_for_update().first()

    if not leave:
        return RedirectResponse(
            url="/dashboard?message=Request+not+found",
            status_code=status.HTTP_303_SEE_OTHER
        )

    if leave.status != "Pending":
        return RedirectResponse(
            url="/dashboard?message=Request+already+processed",
            status_code=status.HTTP_303_SEE_OTHER
        )

    leave.status = "Rejected"

    db.commit()

    return RedirectResponse(
        url="/dashboard?message=Request+rejected",
        status_code=status.HTTP_303_SEE_OTHER
    )

@router.get("/leave_balances")
def admin_leave_balances(
    request: Request,
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    from datetime import date

    current_year = date.today().year

    employees = db.query(Employee).filter(
        Employee.role == "employee"
    ).all()

    leave_balances = db.query(LeaveBalance).filter(
        LeaveBalance.year == current_year
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="admin_leave_balances.html",
        context={
            "employees": employees,
            "leave_balances": leave_balances,
            "current_year": current_year
        }
    )


@router.post("/update_leave_balance")
def update_leave_balance(
    emp_id: int = Form(...),
    lv_type: str = Form(...),
    total_lvs: int = Form(...),
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    from datetime import date

    current_year = date.today().year

    # Find the employee's leave balance
    balance = db.query(LeaveBalance).filter(
        LeaveBalance.emp_id == emp_id,
        LeaveBalance.lv_type == lv_type,
        LeaveBalance.year == current_year
    ).first()

    if not balance:
        return RedirectResponse(
            url="/leave_balances?message=Balance+not+found",
            status_code=303
        )

    # Do not allow total leave days below already-used days
    if total_lvs < balance.used_lvs or total_lvs < 0:
        return RedirectResponse(
            url="/leave_balances?message=Invalid+leave+allocation",
            status_code=303
        )

    balance.total_lvs = total_lvs

    db.commit()

    return RedirectResponse(
        url="/leave_balances?message=Balance+updated",
        status_code=303
    )


@router.get("/unauthorized_absence")
def unauthorized_absence_page(
    request: Request,
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    employees = db.query(Employee).filter(
        Employee.role == "employee"
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="unauthorized_absence.html",
        context={
            "employees": employees
        }
    )


@router.post("/unauthorized_absence")
def record_unauthorized_absence(
    emp_id: int = Form(...),
    attendance_date: date = Form(...),
    reason: str = Form(None),
    lv_type: str = Form(...),
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    from datetime import date as today_date

    # 1. Check whether employee exists
    employee = db.query(Employee).filter(
        Employee.emp_id == emp_id,
        Employee.role == "employee"
    ).first()

    if not employee:
        return RedirectResponse(
            url="/unauthorized_absence?message=Employee+not+found",
            status_code=303
        )

    # 2. Do not allow future absence dates
    if attendance_date > today_date.today():
        return RedirectResponse(
            url="/unauthorized_absence?message=Future+date+not+allowed",
            status_code=303
        )

    if attendance_date.weekday() >= 5:
        return RedirectResponse(
        url="/unauthorized_absence?msg=Weekends cannot be marked as unauthorized absence",
        status_code=303
    )

    holiday = db.query(Holiday).filter(
        Holiday.holiday_date == attendance_date
    ).first()

    if holiday:
        return RedirectResponse(
            url="/unauthorized_absence?msg=Registered holidays cannot be marked as unauthorized absence",
            status_code=303
        )
    # 3. Check for duplicate absence record
    existing_record = db.query(AttendanceRecord).filter(
        AttendanceRecord.emp_id == emp_id,
        AttendanceRecord.attendance_date == attendance_date
    ).first()

    if existing_record:
        return RedirectResponse(
            url="/unauthorized_absence?message=Absence+already+recorded",
            status_code=303
        )

    # 4. Check whether the employee already has approved leave
    approved_leave = db.query(LeaveRequest).filter(
        LeaveRequest.emp_id == emp_id,
        LeaveRequest.status == "Approved",
        LeaveRequest.start_date <= attendance_date,
        LeaveRequest.end_date >= attendance_date
    ).first()

    if approved_leave:
        return RedirectResponse(
            url="/unauthorized_absence?message=Employee+has+approved+leave",
            status_code=303
        )

    # 5. Find the employee's leave balance for the absence year
    balance = db.query(LeaveBalance).filter(
        LeaveBalance.emp_id == emp_id,
        LeaveBalance.lv_type == lv_type,
        LeaveBalance.year == attendance_date.year
    ).with_for_update().first()

    # 6. Deduct one day if balance is available
    deducted_type = None

    if balance and balance.total_lvs > balance.used_lvs:
        balance.used_lvs += 1
        deducted_type = lv_type

    # 7. Record the unauthorized absence
    absence = AttendanceRecord(
        emp_id=emp_id,
        attendance_date=attendance_date,
        status="Unauthorized",
        reason=reason,
        deducted_leave_type=deducted_type
    )

    db.add(absence)
    db.commit()

    if deducted_type:
        message = "Absence recorded and leave deducted"
    else:
        message = "Absence recorded but no leave balance available"

    return RedirectResponse(
        url=f"/unauthorized_absence?message={quote(message)}",
        status_code=303
    )

@router.get("/manage_holidays")
def manage_holidays(
        request: Request,
        admin: Employee = Depends(get_current_admin),
        db: Session = Depends(get_db)
    ):
        holidays = db.query(Holiday).order_by(
            Holiday.holiday_date.asc()
        ).all()

        return templates.TemplateResponse(
            request=request,
            name="manage_holidays.html",
            context={"holidays": holidays}
        )


@router.post("/add_holiday")
def add_holiday(
    holiday_name: str = Form(...),
    holiday_date: date = Form(...),
    holiday_type: str = Form(...),
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    if holiday_type not in ["Public", "Company"]:
        return RedirectResponse(
            url="/manage_holidays?message=Invalid+holiday+type",
            status_code=303
        )

    existing = db.query(Holiday).filter(
        Holiday.holiday_date == holiday_date
    ).first()

    if existing:
        return RedirectResponse(
            url="/manage_holidays?message=Holiday+already+exists",
            status_code=303
        )

    holiday = Holiday(
        holiday_name=holiday_name.strip(),
        holiday_date=holiday_date,
        holiday_type=holiday_type
    )

    db.add(holiday)
    db.commit()

    return RedirectResponse(
        url="/manage_holidays?message=Holiday+added",
        status_code=303
    )


@router.post("/delete_holiday/{holiday_id}")
def delete_holiday(
    holiday_id: int,
    admin: Employee = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    holiday = db.query(Holiday).filter(
        Holiday.holiday_id == holiday_id
    ).first()

    if not holiday:
        return RedirectResponse(
            url="/manage_holidays?message=Holiday+not+found",
            status_code=303
        )

    db.delete(holiday)
    db.commit()

    return RedirectResponse(
        url="/manage_holidays?message=Holiday+deleted",
        status_code=303
    )











