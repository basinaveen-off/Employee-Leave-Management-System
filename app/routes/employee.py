
from fastapi import APIRouter, Request, Depends, Form, status
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date , datetime

from app.database import get_db
from app.models import Employee, LeaveRequest, LeaveBalance
from app.security import get_current_employee

from fastapi.responses import RedirectResponse
from app.routes.admin import calculate_working_days
router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/employee_dashboard")
def employee_dashboard(
    request: Request,
    employee: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db)
):

    current_year = date.today().year

    leave_balances = db.query(LeaveBalance).filter(
        LeaveBalance.emp_id == employee.emp_id,
        LeaveBalance.year == current_year
    ).all()

    leave_requests = db.query(LeaveRequest).filter(
        LeaveRequest.emp_id == employee.emp_id
    ).order_by(
        LeaveRequest.lv_id.desc()
    ).all()

    total_requests = len(leave_requests)

    pending_requests = sum(
        1 for leave in leave_requests
        if leave.status.lower() == "pending"
    )

    approved_requests = sum(
        1 for leave in leave_requests
        if leave.status.lower() == "approved"
    )

    rejected_requests = sum(
        1 for leave in leave_requests
        if leave.status.lower() == "rejected"
    )

    return templates.TemplateResponse(
        request=request,
        name="employee_dashboard.html",
        context={
            "employee": employee,
            "leave_balances": leave_balances,
            "leave_requests": leave_requests,
            "total_requests": total_requests,
            "pending_requests": pending_requests,
            "approved_requests": approved_requests,
            "rejected_requests": rejected_requests,
            "current_year": current_year
        }
    )


@router.get("/apply_leave")
def apply_leave_page(
    request: Request,
    employee: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db)
):
    current_year = date.today().year

    leave_balances = db.query(LeaveBalance).filter(
        LeaveBalance.emp_id == employee.emp_id,
        LeaveBalance.year == current_year
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="apply_leave.html",
        context={
            "employee": employee,
            "leave_balances": leave_balances
        }
    )



@router.post("/apply_leave")
def submit_leave_request(
    request: Request,
    lv_type: str = Form(...),
    start_date: str = Form(...),
    end_date: str = Form(...),
    reason: str = Form(...),
    employee: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db)
):

    current_date = date.today()
    current_year = current_date.year

    try:
        start = datetime.strptime(
            start_date, "%Y-%m-%d"
        ).date()

        end = datetime.strptime(
            end_date, "%Y-%m-%d"
        ).date()

        # 1. Validate date order
        if start > end:
            error = "End date cannot be before start date."

        # 2. Allow current-year leave applications only
        elif start.year != current_year or end.year != current_year:
            error = (
                f"Leave can only be applied for the current "
                f"calendar year ({current_year})."
            )

        # 3. Prevent past-date applications
        elif start < current_date:
            error = "Past dates cannot be selected."

        else:

            # 4. Prevent overlapping Pending or Approved requests
            overlapping_leave = db.query(LeaveRequest).filter(
                LeaveRequest.emp_id == employee.emp_id,
                LeaveRequest.status.in_(["Pending", "Approved"]),
                LeaveRequest.start_date <= end,
                LeaveRequest.end_date >= start
            ).first()

            if overlapping_leave:

                error = (
                    "You already have a pending or approved "
                    "leave request for these dates."
                )

            else:

                # 5. Calculate working days
                requested_days = calculate_working_days(
                    start, end, db
                )

                if requested_days == 0:

                    error = (
                        "Leave cannot be applied on weekends "
                        "or registered holidays."
                    )

                else:

                    # 6. Find the current-year leave balance
                    balance = db.query(LeaveBalance).filter(
                        LeaveBalance.emp_id == employee.emp_id,
                        LeaveBalance.lv_type == lv_type,
                        LeaveBalance.year == current_year
                    ).first()

                    if not balance:

                        error = (
                            "Leave balance not found for "
                            "this leave type."
                        )

                    else:

                        available_days = (
                            balance.total_lvs - balance.used_lvs
                        )

                        # 7. Check available leave balance
                        if requested_days > available_days:

                            error = (
                                f"Insufficient leave balance! "
                                f"Available: {available_days} days, "
                                f"Requested: {requested_days} days."
                            )

                        else:

                            # 8. Create leave request
                            new_request = LeaveRequest(
                                emp_id=employee.emp_id,
                                lv_type=lv_type,
                                start_date=start,
                                end_date=end,
                                reason=reason,
                                status="Pending"
                            )

                            db.add(new_request)
                            db.commit()

                            return RedirectResponse(
                                url="/employee_dashboard",
                                status_code=status.HTTP_303_SEE_OTHER
                            )

    except ValueError:
        error = "Please enter valid dates."

    # 9. Reload leave balances after validation errors
    leave_balances = db.query(LeaveBalance).filter(
        LeaveBalance.emp_id == employee.emp_id,
        LeaveBalance.year == current_year
    ).all()

    # 10. Display error on employee application page
    return templates.TemplateResponse(
        request=request,
        name="apply_leave.html",
        context={
            "employee": employee,
            "leave_balances": leave_balances,
            "error": error
        }
    )


