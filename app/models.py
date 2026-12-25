
from sqlalchemy import Column, Integer, String, ForeignKey, Date, UniqueConstraint,Text
from app.database import Base


# Employee Model
class Employee(Base):
    __tablename__ = "employees"

    emp_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(20), default="employee", nullable=False)
    image = Column(Text, nullable=True)


# Leave Request Model
class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    lv_id = Column(Integer, primary_key=True, index=True)

    emp_id = Column(
        Integer,
        ForeignKey("employees.emp_id"),
        nullable=False
    )

    lv_type = Column(String(50), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(String(255), nullable=False)
    status = Column(String(20), default="Pending", nullable=False)


# Leave Balance Model
class LeaveBalance(Base):
    __tablename__ = "leave_balances"

    __table_args__ = (
        UniqueConstraint(
            "emp_id",
            "lv_type",
            "year",
            name="unique_employee_leave_year"
        ),
    )

    bal_id = Column(Integer, primary_key=True, index=True)

    emp_id = Column(
        Integer,
        ForeignKey("employees.emp_id"),
        nullable=False
    )

    lv_type = Column(String(50), nullable=False)
    total_lvs = Column(Integer, nullable=False)
    used_lvs = Column(Integer, default=0, nullable=False)
    year = Column(Integer, nullable=False)

class AttendanceRecord(Base):
    __tablename__="attendance_records"

    __table_args__ =(
    UniqueConstraint(
        "emp_id",
        "attendance_date",
        name="unique_employee_attendance_date"
        ),
    )

    att_id = Column(Integer, primary_key=True, index=True)
    emp_id = Column(Integer, ForeignKey("employees.emp_id"), nullable=False)
    attendance_date = Column(Date, nullable=False)
    status = Column(String(30), nullable=False)
    reason = Column(String(255), nullable=True)
    deducted_leave_type = Column(String(50), nullable=True)


class Holiday(Base):
    __tablename__ = "holidays"

    holiday_id = Column(Integer, primary_key=True, index=True)
    holiday_name = Column(String(100), nullable=False)
    holiday_date = Column(Date, unique=True, nullable=False)
    holiday_type = Column(String(30), nullable=False)

