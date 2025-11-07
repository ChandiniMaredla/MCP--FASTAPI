from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os

app = FastAPI(title="Employee API")

DATA_FILE = "employees.json"

# Define the data model
class Employee(BaseModel):
    id: int
    name: str
    gender: str

# Utility: Load data
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

# Utility: Save data
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# POST - insert new employee
@app.post("/employee")
def add_employee(emp: Employee):
    data = load_data()
    emp_id = str(emp.id)

    if emp_id in data:
        raise HTTPException(status_code=400, detail="Employee ID already exists")

    data[emp_id] = emp.dict()
    save_data(data)
    return {"message": "Employee added successfully", "employee": emp}

# GET - retrieve employee by ID
@app.get("/employee/{emp_id}")
def get_employee(emp_id: int):
    data = load_data()
    emp_id = str(emp_id)

    if emp_id not in data:
        raise HTTPException(status_code=404, detail="Employee not found")

    return data[emp_id]
