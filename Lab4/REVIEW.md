1. Silent Assumption About CSV Header
- What: The code always skips the first row, assuming it contains column headers.
- Why it matters: If the CSV file has no header, the first student's record will be skipped.
- How I checked: I tested a CSV file without a header and found that the first student's record was ignored

2. Silent Assumptions About Missing Student Information
- What:The AI made decisions about missing student information without asking for clarification. It replaced a missing student name with "Unknown student" and continued processing the record. When the student ID was missing, it simply ignored the missing field and processed the record without any warning.
- Why it matters: These behaviors were not defined in the specification. The AI made assumptions about how incomplete student records should be handled instead of identifying the ambiguity and asking for clarification or suggesting possible handling options.
- How I checked: I tested two records: one with a missing student name and another with a missing ID. The program processed both records, replacing the missing name with "Unknown student" in the first case and displaying no warning for the missing ID in the second.

3. Incorrect Intermediate Implementation
- What: During the second implementation step, the AI postponed handling edge cases because they were planned for the next step. As a result, the intermediate version printed some student records but raised a ValueError when it encountered a blank mark.
- Why it matters: The AI focused on the current implementation step without ensuring that the intermediate code could safely handle data that was already identified as an edge case in the project specification.
- How I checked: I tested the intermediate version with a CSV file containing a blank mark. The program printed some records and then raised a ValueError. This issue was addressed in the following implementation step.