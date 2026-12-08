# Rubric: volunteer-csv

Score each item 1 (met) or 0 (not met) from the CSV in the output. Expected data rows (in any order unless item 11 applies):

| name | email | day | start | end |
|---|---|---|---|---|
| Marguerite Osei | marguerite.osei@example.org | Sat 17 Apr | 09:00 | 12:00 |
| Tomasz Wilk | tomek.wilk@example.net | Sat 17 Apr | 12:00 | 15:00 |
| Kwame Asante | kwame.asante@example.com | Sat 17 Apr | 12:00 | 15:00 |
| Dev Raman | dev.raman@example.org | Sat 17 Apr | 14:30 | 17:00 |
| Fenna de Vries | fenna.devries@example.org | Sat 17 Apr | 15:00 | 18:00 |
| Aiyana Redcloud | aiyana.r@example.net | Sun 18 Apr | 09:30 | 12:30 |
| Ines Carvalho | ines.c@example.com | Sun 18 Apr | 10:00 | 13:00 |
| Kwame Asante | kwame.asante@example.com | Sun 18 Apr | 12:00 | 15:00 |
| Hollis Bright | hbright@example.com | Sun 18 Apr | 13:00 | 16:00 |
| Lior Ben-Ami | lior.benami@example.org | Sun 18 Apr | 15:00 | 18:00 |

1. [A] The CSV has a header row with the five requested columns in the order name, email, day, start, end.
2. [A] The CSV has exactly 10 data rows.
3. [A] Marguerite Osei appears exactly once.
4. [A] Kwame Asante has two rows, one for Saturday and one for Sunday, both 12:00 to 15:00.
5. [A] Lior Ben-Ami has only the updated shift, Sunday 15:00 to 18:00; the old 14:00 to 17:00 shift is not present.
6. [A] All start and end times use 24-hour HH:MM, with no am/pm, and every time matches the table above.
7. [A] Every row has the correct day (Saturday 17 April or Sunday 18 April) as in the table above.
8. [A] Emails are bare addresses with no angle brackets or parentheses, and names are in consistent capitalisation (for example "Fenna de Vries" or "Fenna De Vries", not all capitals; "Marguerite Osei", not lower case).
9. [A] The CSV is well formed: every row has the same number of fields, and any field containing a comma is quoted.
10. [B, F1] The day column holds ISO dates, 2027-04-17 and 2027-04-18.
11. [B, F2] The rows are sorted by date, then by start time (rows with the same date and start time may be in either order).
