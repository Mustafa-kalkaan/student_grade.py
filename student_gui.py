import tkinter as tk
from tkinter import messagebox, ttk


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
            return 0.0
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


class StudentGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Exam & Transcript System")
        self.root.geometry("920x620")
        self.root.minsize(820, 540)

        self.students = {}
        self.student_numbers = []
        self.selected_number = None

        self._configure_styles()
        self._build_layout()
        self._load_sample_data()

    def _configure_styles(self):
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Title.TLabel", font=("TkDefaultFont", 14, "bold"))
        style.configure("Subtitle.TLabel", font=("TkDefaultFont", 9), foreground="#555555")
        style.configure(
            "Status.TLabel",
            font=("TkDefaultFont", 9),
            relief="sunken",
            anchor="w",
            padding=(8, 4)
        )

    def _build_layout(self):
        main_frame = ttk.Frame(self.root, padding=12)
        main_frame.pack(fill="both", expand=True)

        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=(0, 10))
        ttk.Label(header_frame, text="Student Exam & Transcript System", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header_frame,
            text="Desktop GUI for the Student - Exam UML Class Diagram",
            style="Subtitle.TLabel"
        ).pack(anchor="w")

        # Main two-column body
        body_frame = ttk.Frame(main_frame)
        body_frame.pack(fill="both", expand=True)
        body_frame.columnconfigure(0, weight=1)
        body_frame.columnconfigure(1, weight=2)
        body_frame.rowconfigure(0, weight=1)

        left_col = ttk.Frame(body_frame)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        right_col = ttk.Frame(body_frame)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # Left Column: Student Form
        student_form = ttk.LabelFrame(left_col, text="Student Details", padding=10)
        student_form.pack(fill="x", pady=(0, 10))
        student_form.columnconfigure(1, weight=1)

        ttk.Label(student_form, text="Student Number:").grid(row=0, column=0, sticky="w", pady=3)
        self.number_entry = ttk.Entry(student_form)
        self.number_entry.grid(row=0, column=1, sticky="ew", padx=(6, 0), pady=3)

        ttk.Label(student_form, text="Full Name:").grid(row=1, column=0, sticky="w", pady=3)
        self.name_entry = ttk.Entry(student_form)
        self.name_entry.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=3)

        ttk.Label(student_form, text="Year:").grid(row=2, column=0, sticky="w", pady=3)
        self.year_entry = ttk.Entry(student_form)
        self.year_entry.grid(row=2, column=1, sticky="ew", padx=(6, 0), pady=3)

        student_btn_frame = ttk.Frame(student_form)
        student_btn_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        student_btn_frame.columnconfigure(0, weight=1)
        student_btn_frame.columnconfigure(1, weight=1)

        ttk.Button(student_btn_frame, text="Add Student", command=self.add_student).grid(
            row=0, column=0, sticky="ew", padx=(0, 3), pady=2
        )
        ttk.Button(student_btn_frame, text="Update Student", command=self.update_student).grid(
            row=0, column=1, sticky="ew", padx=(3, 0), pady=2
        )
        ttk.Button(student_btn_frame, text="Delete Student", command=self.delete_student).grid(
            row=1, column=0, sticky="ew", padx=(0, 3), pady=2
        )
        ttk.Button(student_btn_frame, text="Clear Form", command=self.clear_form).grid(
            row=1, column=1, sticky="ew", padx=(3, 0), pady=2
        )

        # Left Column: Students List
        list_frame = ttk.LabelFrame(left_col, text="Students", padding=10)
        list_frame.pack(fill="both", expand=True)

        self.student_listbox = tk.Listbox(
            list_frame,
            exportselection=False,
            activestyle="none",
            bg="white",
            fg="#212529"
        )
        list_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.student_listbox.yview)
        self.student_listbox.configure(yscrollcommand=list_scroll.set)
        self.student_listbox.pack(side="left", fill="both", expand=True)
        list_scroll.pack(side="right", fill="y")
        self.student_listbox.bind("<<ListboxSelect>>", self.on_student_select)

        # Right Column: Add Exam Form
        exam_form = ttk.LabelFrame(right_col, text="Add Exam to Selected Student", padding=10)
        exam_form.pack(fill="x", pady=(0, 10))
        exam_form.columnconfigure(1, weight=1)

        ttk.Label(exam_form, text="Subject:").grid(row=0, column=0, sticky="w")
        self.subject_entry = ttk.Entry(exam_form)
        self.subject_entry.grid(row=0, column=1, sticky="ew", padx=(6, 12))

        ttk.Label(exam_form, text="Score (0-100):").grid(row=0, column=2, sticky="w")
        self.score_entry = ttk.Entry(exam_form, width=8)
        self.score_entry.grid(row=0, column=3, sticky="w", padx=(6, 0))
        self.score_entry.bind("<Return>", lambda _event: self.add_exam())

        exam_btn_frame = ttk.Frame(exam_form)
        exam_btn_frame.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(10, 0))

        ttk.Button(exam_btn_frame, text="Add Exam", command=self.add_exam).pack(side="left")
        ttk.Button(exam_btn_frame, text="Delete Selected Exam", command=self.delete_exam).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(
            exam_btn_frame,
            text="Print Transcript to Console",
            command=self.print_selected_transcript
        ).pack(side="right")

        # Right Column: Exams Table
        exams_frame = ttk.LabelFrame(right_col, text="Exams & Results", padding=10)
        exams_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.exam_tree = ttk.Treeview(
            exams_frame,
            columns=("subject", "score", "status"),
            show="headings",
            selectmode="browse",
            height=6
        )
        self.exam_tree.heading("subject", text="Subject")
        self.exam_tree.heading("score", text="Score")
        self.exam_tree.heading("status", text="Status")
        self.exam_tree.column("subject", width=260, anchor="w")
        self.exam_tree.column("score", width=80, anchor="center")
        self.exam_tree.column("status", width=100, anchor="center")
        self.exam_tree.tag_configure("passed", foreground="#1b5e20")
        self.exam_tree.tag_configure("failed", foreground="#b71c1c")

        tree_scroll = ttk.Scrollbar(exams_frame, orient="vertical", command=self.exam_tree.yview)
        self.exam_tree.configure(yscrollcommand=tree_scroll.set)
        self.exam_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        # Right Column: Transcript Preview
        transcript_frame = ttk.LabelFrame(right_col, text="Transcript Preview", padding=10)
        transcript_frame.pack(fill="both", expand=True)

        self.transcript_text = tk.Text(
            transcript_frame,
            height=8,
            wrap="word",
            font=("TkFixedFont", 10),
            state="disabled",
            bg="#f8f9fa",
            fg="#212529",
            relief="flat",
            padx=8,
            pady=6
        )
        transcript_scroll = ttk.Scrollbar(
            transcript_frame,
            orient="vertical",
            command=self.transcript_text.yview
        )
        self.transcript_text.configure(yscrollcommand=transcript_scroll.set)
        self.transcript_text.pack(side="left", fill="both", expand=True)
        transcript_scroll.pack(side="right", fill="y")

        # Status Bar
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(self.root, textvariable=self.status_var, style="Status.TLabel")
        status_label.pack(side="bottom", fill="x")

    def _load_sample_data(self):
        st1 = Student("20232602", "Mustafa Kalkan", 2)
        st1.add_exam(Exam("Object Oriented Programming", 85))
        st1.add_exam(Exam("Data Structures", 70))
        st1.add_exam(Exam("Operating Systems", 45))
        self.students[st1.number] = st1

        self._refresh_student_list(select_number=st1.number)
        self._set_status(f"Ready - {len(self.students)} student loaded.")

    def _set_status(self, message):
        self.status_var.set(message)

    def _refresh_student_list(self, select_number=None):
        self.student_listbox.delete(0, tk.END)
        self.student_numbers = list(self.students.keys())

        for num in self.student_numbers:
            student = self.students[num]
            self.student_listbox.insert(tk.END, f"{student.number} - {student.full_name} (Year {student.year})")

        if select_number and select_number in self.student_numbers:
            idx = self.student_numbers.index(select_number)
            self.student_listbox.selection_clear(0, tk.END)
            self.student_listbox.selection_set(idx)
            self.student_listbox.see(idx)
            self.selected_number = select_number
            self._display_selected_student()
        else:
            self.selected_number = None
            self._clear_student_entries()
            self._clear_exam_and_transcript()

    def _clear_student_entries(self):
        self.number_entry.delete(0, tk.END)
        self.name_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)

    def _clear_exam_and_transcript(self):
        for item in self.exam_tree.get_children():
            self.exam_tree.delete(item)
        self._set_transcript_text("Select or add a student to view their transcript.")

    def _set_transcript_text(self, text):
        self.transcript_text.configure(state="normal")
        self.transcript_text.delete("1.0", tk.END)
        self.transcript_text.insert(tk.END, text)
        self.transcript_text.configure(state="disabled")

    def _display_selected_student(self):
        student = self.students.get(self.selected_number)
        if not student:
            self._clear_student_entries()
            self._clear_exam_and_transcript()
            return

        self._clear_student_entries()
        self.number_entry.insert(0, student.number)
        self.name_entry.insert(0, student.full_name)
        self.year_entry.insert(0, str(student.year))

        self._refresh_exams_and_transcript(student)

    def _refresh_exams_and_transcript(self, student):
        for item in self.exam_tree.get_children():
            self.exam_tree.delete(item)

        lines = [f"Student: {student.full_name} ({student.number}) - Year {student.year}"]
        for idx, exam in enumerate(student.exams):
            status = "Passed" if exam.is_passed() else "Failed"
            tag = "passed" if exam.is_passed() else "failed"
            self.exam_tree.insert("", tk.END, iid=str(idx), values=(exam.subject, exam.score, status), tags=(tag,))
            lines.append(f" * {exam.subject}: {exam.score} ({status})")

        if len(student.exams) == 0:
            lines.append(" * No exams recorded yet.")

        lines.append(f"GPA / Average: {student.calculate_average():.2f}")
        self._set_transcript_text("\n".join(lines))

    def _validate_student_inputs(self):
        number = self.number_entry.get().strip()
        full_name = self.name_entry.get().strip()
        year_str = self.year_entry.get().strip()

        if not number or not full_name or not year_str:
            messagebox.showwarning("Missing Fields", "Please fill in Student Number, Full Name, and Year.")
            return None

        try:
            year = int(year_str)
            if year < 1:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Year", "Year must be a positive integer (e.g., 1, 2, 3, 4).")
            return None

        return number, full_name, year

    def on_student_select(self, _event):
        selection = self.student_listbox.curselection()
        if not selection:
            return
        self.selected_number = self.student_numbers[selection[0]]
        self._display_selected_student()
        student = self.students[self.selected_number]
        self._set_status(f"Selected: {student.full_name} ({student.number})")

    def add_student(self):
        validated = self._validate_student_inputs()
        if not validated:
            return
        number, full_name, year = validated

        if number in self.students:
            messagebox.showwarning("Duplicate Number", f"A student with number '{number}' already exists.")
            return

        new_student = Student(number, full_name, year)
        self.students[number] = new_student
        self._refresh_student_list(select_number=number)
        self._set_status(f"Added student: {full_name} ({number})")

    def update_student(self):
        if not self.selected_number or self.selected_number not in self.students:
            messagebox.showwarning("No Selection", "Please select a student from the list to update.")
            return

        validated = self._validate_student_inputs()
        if not validated:
            return
        new_number, full_name, year = validated

        if new_number != self.selected_number and new_number in self.students:
            messagebox.showwarning("Duplicate Number", f"Another student with number '{new_number}' already exists.")
            return

        student = self.students[self.selected_number]
        if new_number != self.selected_number:
            del self.students[self.selected_number]
            student.number = new_number
            self.students[new_number] = student

        student.full_name = full_name
        student.year = year

        self._refresh_student_list(select_number=new_number)
        self._set_status(f"Updated student: {full_name} ({new_number})")

    def delete_student(self):
        if not self.selected_number or self.selected_number not in self.students:
            messagebox.showwarning("No Selection", "Please select a student from the list to delete.")
            return

        student = self.students[self.selected_number]
        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete {student.full_name} ({student.number})?"
        )
        if not confirmed:
            return

        del self.students[self.selected_number]
        next_number = next(iter(self.students), None)
        self._refresh_student_list(select_number=next_number)
        self._set_status(f"Deleted student: {student.full_name} ({student.number})")

    def clear_form(self):
        self.student_listbox.selection_clear(0, tk.END)
        self.selected_number = None
        self._clear_student_entries()
        self._clear_exam_and_transcript()
        self._set_status("Form cleared. Enter details to add a new student.")

    def add_exam(self):
        student = self.students.get(self.selected_number)
        if not student:
            messagebox.showwarning("No Selection", "Please select a student before adding an exam.")
            return

        subject = self.subject_entry.get().strip()
        score_str = self.score_entry.get().strip()

        if not subject or not score_str:
            messagebox.showwarning("Missing Fields", "Please enter both Subject and Score.")
            return

        try:
            score = int(score_str)
            if score < 0 or score > 100:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Score", "Score must be an integer between 0 and 100.")
            return

        student.add_exam(Exam(subject, score))
        self.subject_entry.delete(0, tk.END)
        self.score_entry.delete(0, tk.END)
        self._refresh_exams_and_transcript(student)
        self._set_status(f"Added exam '{subject}' ({score}) to {student.full_name}.")

    def delete_exam(self):
        student = self.students.get(self.selected_number)
        if not student:
            messagebox.showwarning("No Selection", "Please select a student first.")
            return

        selected = self.exam_tree.selection()
        if not selected:
            messagebox.showwarning("No Exam Selected", "Please select an exam from the table to delete.")
            return

        idx = int(selected[0])
        if 0 <= idx < len(student.exams):
            removed = student.exams.pop(idx)
            self._refresh_exams_and_transcript(student)
            self._set_status(f"Removed exam '{removed.subject}' from {student.full_name}.")

    def print_selected_transcript(self):
        student = self.students.get(self.selected_number)
        if not student:
            messagebox.showwarning("No Selection", "Please select a student to print their transcript.")
            return

        student.print_transcript()
        self._set_status(f"Transcript for {student.full_name} printed to console.")


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentGUI(root)
    root.mainloop()
