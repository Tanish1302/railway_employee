from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DECIMAL
from sqlalchemy.orm import declarative_base, sessionmaker

# =========================
# DATABASE CONFIGURATION
# =========================

import os

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# =========================
# TABLE MODEL
# =========================

class EmployeeDB(Base):
    __tablename__ = "employee"

    emp_id = Column(Integer, primary_key=True, index=True)
    emp_name = Column(String(50))
    age = Column(Integer)
    salary = Column(DECIMAL(10, 2))
    designation = Column(String(50))

Base.metadata.create_all(bind=engine)

# =========================
# PYDANTIC MODEL
# =========================

class Employee(BaseModel):
    emp_id: int
    emp_name: str
    age: int
    salary: float
    designation: str


# =========================
# FASTAPI APP
# =========================

app = FastAPI(
    title="Employee CRUD API",
    version="1.0"
)

# =========================
# HOME
# =========================

@app.get("/")
def home():
    return {"message": "Employee CRUD API Running"}

# =========================
# CREATE
# =========================

@app.post("/employees")
def create_employee(employee: Employee):

    db = SessionLocal()

    new_employee = EmployeeDB(
         emp_id=employee.emp_id,
        emp_name=employee.emp_name,
        age=employee.age,
        salary=employee.salary,
        designation=employee.designation
    )

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    db.close()

    return {
        "message": "Employee Created",
        "data": new_employee.emp_id
    }

# =========================
# READ ALL
# =========================

@app.get("/employees")
def get_all_employees():

    db = SessionLocal()

    employees = db.query(EmployeeDB).all()

    result = []

    for emp in employees:
        result.append({
            "emp_id": emp.emp_id,
            "emp_name": emp.emp_name,
            "age": emp.age,
            "salary": float(emp.salary),
            "designation": emp.designation
        })

    db.close()

    return result

# =========================
# READ BY ID
# =========================

@app.get("/employees/{emp_id}")
def get_employee(emp_id: int):

    db = SessionLocal()

    employee = db.query(EmployeeDB).filter(
        EmployeeDB.emp_id == emp_id
    ).first()

    db.close()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee Not Found"
        )

    return {
        "emp_id": employee.emp_id,
        "emp_name": employee.emp_name,
        "age": employee.age,
        "salary": float(employee.salary),
        "designation": employee.designation
    }

# =========================
# UPDATE
# =========================

@app.put("/employees/{emp_id}")
def update_employee(
    emp_id: int,
    employee: Employee
):

    db = SessionLocal()

    db_employee = db.query(EmployeeDB).filter(
        EmployeeDB.emp_id == emp_id
    ).first()

    if not db_employee:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Employee Not Found"
        )

    db_employee.emp_name = employee.emp_name
    db_employee.age = employee.age
    db_employee.salary = employee.salary
    db_employee.designation = employee.designation

    db.commit()
    db.refresh(db_employee)

    db.close()

    return {
        "message": "Employee Updated"
    }

# =========================
# DELETE
# =========================

@app.delete("/employees/{emp_id}")
def delete_employee(emp_id: int):

    db = SessionLocal()

    employee = db.query(EmployeeDB).filter(
        EmployeeDB.emp_id == emp_id
    ).first()

    if not employee:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Employee Not Found"
        )

    db.delete(employee)
    db.commit()

    db.close()

    return {
        "message": "Employee Deleted"
    }
