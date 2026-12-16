import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse


class Exam:
    def __init__(self, subject, score):
        self.subject = subject
        self.score = score

    def is_passed(self):
        return self.score >= 50

    def to_dict(self):
        return {
            "subject": self.subject,
            "score": self.score,
            "status": "Passed" if self.is_passed() else "Failed"
        }


class Student:
    def __init__(self, number, full_name, year):
        self.number = number
        self.full_name = full_name
        self.year = year
        self.exams = []

    def add_exam(self, exam):
        self.exams.append(exam)

    def calculate_average(self):
        if len(self.exams) == 0:
            return 0
        total = sum(e.score for e in self.exams)
        return round(total / len(self.exams), 2)

    def print_transcript(self):
        print(f"Student: {self.full_name} ({self.number}) - Year {self.year}")
        for e in self.exams:
            status = "Passed" if e.is_passed() else "Failed"
            print(f" * {e.subject}: {e.score} ({status})")
        print(f"GPA / Average: {self.calculate_average():.2f}")

    def to_dict(self):
        return {
            "number": self.number,
            "full_name": self.full_name,
            "year": self.year,
            "exams": [e.to_dict() for e in self.exams],
            "gpa_average": self.calculate_average()
        }


# In-memory database initialized with sample data
students_db = {}

st1 = Student("20232602", "Mustafa Kalkan", 2)
st1.add_exam(Exam("Object Oriented Programming", 85))
st1.add_exam(Exam("Data Structures", 70))
st1.add_exam(Exam("Operating Systems", 45))
students_db[st1.number] = st1


class StudentAPIHandler(BaseHTTPRequestHandler):
    def _send_response(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload, indent=4).encode("utf-8"))

    def _read_json_body(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            return {}
        raw_data = self.rfile.read(content_length).decode("utf-8")
        return json.loads(raw_data)

    # GET: Retrieve all students or a specific student by student number
    def do_GET(self):
        parsed_path = urlparse(self.path).path.strip("/").split("/")

        if parsed_path == ["students"]:
            all_students = [s.to_dict() for s in students_db.values()]
            self._send_response(200, {"students": all_students})

        elif len(parsed_path) == 2 and parsed_path[0] == "students":
            student_number = parsed_path[1]
            student = students_db.get(student_number)
            if student:
                self._send_response(200, student.to_dict())
            else:
                self._send_response(404, {"error": "Student not found"})

        else:
            self._send_response(404, {"error": "Endpoint not found"})

    # POST: Create a new student or add an exam to an existing student
    def do_POST(self):
        parsed_path = urlparse(self.path).path.strip("/").split("/")

        try:
            data = self._read_json_body()
        except json.JSONDecodeError:
            self._send_response(400, {"error": "Invalid JSON format"})
            return

        # POST /students -> Create a new student
        if parsed_path == ["students"]:
            number = data.get("number")
            full_name = data.get("full_name")
            year = data.get("year")

            if not number or not full_name or year is None:
                self._send_response(400, {"error": "Missing required fields: number, full_name, year"})
                return

            if number in students_db:
                self._send_response(409, {"error": "Student with this number already exists"})
                return

            new_student = Student(str(number), full_name, int(year))
            students_db[new_student.number] = new_student
            self._send_response(201, {"message": "Student created", "student": new_student.to_dict()})

        # POST /students/<number>/exams -> Add an exam to a student
        elif len(parsed_path) == 3 and parsed_path[0] == "students" and parsed_path[2] == "exams":
            student_number = parsed_path[1]
            student = students_db.get(student_number)

            if not student:
                self._send_response(404, {"error": "Student not found"})
                return

            subject = data.get("subject")
            score = data.get("score")

            if not subject or score is None:
                self._send_response(400, {"error": "Missing required fields: subject, score"})
                return

            new_exam = Exam(subject, int(score))
            student.add_exam(new_exam)
            self._send_response(201, {"message": "Exam added", "student": student.to_dict()})

        else:
            self._send_response(404, {"error": "Endpoint not found"})

    # PUT: Update an existing student's information
    def do_PUT(self):
        parsed_path = urlparse(self.path).path.strip("/").split("/")

        if len(parsed_path) == 2 and parsed_path[0] == "students":
            student_number = parsed_path[1]
            student = students_db.get(student_number)

            if not student:
                self._send_response(404, {"error": "Student not found"})
                return

            try:
                data = self._read_json_body()
            except json.JSONDecodeError:
                self._send_response(400, {"error": "Invalid JSON format"})
                return

            if "full_name" in data:
                student.full_name = data["full_name"]
            if "year" in data:
                student.year = int(data["year"])

            self._send_response(200, {"message": "Student updated", "student": student.to_dict()})

        else:
            self._send_response(404, {"error": "Endpoint not found"})

    # DELETE: Remove a student by student number
    def do_DELETE(self):
        parsed_path = urlparse(self.path).path.strip("/").split("/")

        if len(parsed_path) == 2 and parsed_path[0] == "students":
            student_number = parsed_path[1]
            if student_number in students_db:
                deleted_student = students_db.pop(student_number)
                self._send_response(200, {"message": "Student deleted", "student": deleted_student.to_dict()})
            else:
                self._send_response(404, {"error": "Student not found"})

        else:
            self._send_response(404, {"error": "Endpoint not found"})


def run_server(host="127.0.0.1", port=8000):
    server_address = (host, port)
    httpd = HTTPServer(server_address, StudentAPIHandler)
    print(f"Student API Server running at http://{host}:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    # Print initial transcript to console to verify class functionality
    st1.print_transcript()
    print("-" * 45)
    # Start HTTP API server
    run_server()
