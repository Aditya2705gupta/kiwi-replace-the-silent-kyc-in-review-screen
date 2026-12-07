# Tableau dashboard spec: stuck applications, for the bank-partnerships team

Not built yet (the product track doesn't need it). Aditya can publish it on Tableau Public from `data/applications.csv`.

- **Data source:** `data/applications.csv`. Calculated fields: `Review days` =
  `DATEDIFF('day', [vkyc_on], IFNULL([review_ended_on], #2026-12-07#))`; `Over 7 days` = `[Review days] > 7`.
- **Sheets:**
  - Review days by bank: box plot, columns `bank`, rows `Review days`.
  - Share over 7 days: bar, rows `bank`, columns `AVG(INT([Over 7 days]))`.
  - Open holds: table of `bank`, `true_action`, `COUNT(application_id)`, filter `outcome = hold`.
- **Layout:** the share over 7 days across all banks as the number at the top; the two charts side by side;
  the open-holds table below. Filter: application month.
- **Click steps:** connect to the CSV, add the two calculated fields, build the three sheets, drag them into a
  1200 x 800 dashboard, add the month filter to all sheets.
- **Published link:** paste here after publishing.
