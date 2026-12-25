from fastapi import APIRouter, Request, Form, Depends, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates

from app.database import get_db
from app.models import Employee
from app.security import (
    verify_password,
    create_access_token
)

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )



@router.post("/")
def login(
    req: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.email == email
    ).first()

    if not employee:
        return templates.TemplateResponse(
            request=req,
            name="login.html",
            context={"error": "Invalid email or password"}
        )

    if not verify_password(password, employee.password):
        return templates.TemplateResponse(
            request=req,
            name="login.html",
            context={"error": "Invalid email or password"}
        )

    # Generate JWT token
    access_token = create_access_token(
        emp_id=employee.emp_id,
        role=employee.role
    )

    # Redirect after successful login
    response = RedirectResponse(
        url="/dashboard" if employee.role == "admin" else "/employee_dashboard",
        status_code=status.HTTP_303_SEE_OTHER
    )

    # Store JWT in HttpOnly cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,       # True when deployed with HTTPS
        samesite="lax",
        max_age=30 * 60,
        path="/"
    )

    return response




@router.get("/logout")
def logout():
    response = RedirectResponse(
        url="/",
        status_code=status.HTTP_303_SEE_OTHER
    )

    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        samesite="lax"
    )

    return response
