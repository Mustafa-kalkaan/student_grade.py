# Student Exam & Transcript System - Mapping Design to Code & HTTP API

This repository contains a Python Object-Oriented Programming (OOP) implementation mapped from a **Student - Exam UML Class Diagram**, extended with a RESTful HTTP API using Python's built-in `http.server` module.

## UML Class Diagram

```text
+-----------------------------------+        +-----------------------------------+
|              Student              |        |               Exam                |
+-----------------------------------+        +-----------------------------------+
| - number: String                  |        | - subject: String                 |
| - full_name: String               |        | - score: int                      |
| - year: int                       | 1    * |                                   |
| - exams: List                     |--------|                                   |
+-----------------------------------+        +-----------------------------------+
| + add_exam(exam)                  |        | + is_passed(): bool               |
| + calculate_average(): float      |        | + to_dict(): dict                 |
| + print_transcript()              |        |                                   |
| + to_dict(): dict                 |        |                                   |
+-----------------------------------+        +-----------------------------------+
```

## Files

* **`student_grade.py`**: Contains the base `Student` and `Exam` classes along with an example console transcript calculation.
* **`student_api.py`**: Implements a lightweight HTTP API server (`127.0.0.1:8000`) supporting `GET`, `POST`, `PUT`, and `DELETE` methods for managing students and their exam scores.

## API Endpoints

| HTTP Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/students` | Retrieve all students and their GPA averages |
| `GET` | `/students/<number>` | Retrieve a specific student's transcript by student number |
| `POST` | `/students` | Create a new student (`number`, `full_name`, `year`) |
| `POST` | `/students/<number>/exams` | Add a new exam (`subject`, `score`) to an existing student |
| `PUT` | `/students/<number>` | Update an existing student's `full_name` or `year` |
| `DELETE` | `/students/<number>` | Delete a student record by student number |

## How to Run

```bash
python student_api.py
```
