1. Purpose
Build a Python script that reads student marks from a CSV file, calculates each student's average, and assigns a letter grade.
2. Input
- Read data from `marks.csv`.
- Each row represents one student.
- Each student has 6 columns(id, name, and 4 grades).
3. Output
For each valid student, print:
- Student name.
- Average mark (two decimal places).
- Letter grade.
4. Grade Bands
- A: 90 and above.
- B: 80 to below 90.
- C: 70 to below 80.
- D: 60 to below 70.
- F: below 60.
5. Edge Cases
- Empty file: Print a message indicating that no student records were found.
- Missing mark: Skip the affected student and print a warning.
- Mark above 100: Reject the affected student and print a warning.
6. Checks
1. A student with an average of 95 receives grade A.
2. A student with an average of 85 receives grade B.
3. A student with an average of 75 receives grade C.
4. An empty CSV file produces an appropriate message.
6. A student with a missing mark or a mark above 100 is handled according to the specified rules.

7. Constraints
- Use synthetic data only.
- Do not use real student records.
- Do not use external libraries.
