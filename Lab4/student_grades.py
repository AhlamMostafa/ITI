import csv

MARKS_FILE = "marks.csv"


def assign_letter_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def read_student_marks(filename=MARKS_FILE):
    """Read student marks, calculate their averages, and assign grades."""
    student_records_found = False

    with open(filename, "r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.reader(csv_file)

        for row_number, row in enumerate(reader, start=1):
            if not row or all(not value.strip() for value in row):
                continue

            if row_number == 1:
                continue

            student_records_found = True
            student_name = row[1].strip() if len(row) > 1 else ""
            if not student_name:
                student_name = "Unknown student"

            if len(row) < 6 or any(not mark.strip() for mark in row[2:6]):
                print(f"Warning: Student {student_name} skipped - missing mark.")
                continue

            marks = [float(mark) for mark in row[2:6]]
            if any(mark > 100 for mark in marks):
                print(f"Warning: Student {student_name} rejected - mark above 100.")
                continue

            average = sum(marks) / len(marks)
            grade = assign_letter_grade(average)
            print(f"{student_name}: Average {average:.2f}, Grade {grade}")

    if not student_records_found:
        print("No student records found.")


def main():
    read_student_marks()


if __name__ == "__main__":
    main()