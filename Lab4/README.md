# Student Grades

A Python script that reads student marks from `marks.csv`, calculates each
student's average, and assigns a letter grade.

## Requirements

- Python 3.11
- No third-party packages

## CSV format

Place `marks.csv` in the same directory as the script. Use a header row followed
by one row per student, with these six columns:

```csv
student_id,name,quiz,midterm,assignment,final
S001,Student Name,92,88,95,90
```

The four mark columns are used to calculate the average.

## Run

From the project directory, run:

```bash
python student_grades.py
```

For each valid student, the script prints their name, average to two decimal
places, and letter grade.

## Grade bands

| Average | Grade |
| --- | --- |
| 90 and above | A |
| 80 to below 90 | B |
| 70 to below 80 | C |
| 60 to below 70 | D |
| Below 60 | F |

## Input edge cases

- An empty file (or a file with no student records) prints a message indicating
  that no student records were found.
- A student with a missing mark is skipped with a warning.
- A student with any mark above 100 is rejected with a warning.
