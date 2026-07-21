# Exercise 2 — ERP "AP Upload" Field Specification
## The exact layout the upload accepts (hand this to participants with the template)

The ERP accounts-payable loader rejects the whole file if the columns are out of order, renamed,
or wrongly formatted. Reproduce this **exactly**. Column order matters; header spelling matters;
the formats below are literal.

| # | Column (header text) | Required | Format | Example | Rule / notes |
|---|---|---|---|---|---|
| 1 | `Vendor_ID` | Yes | Text, `V####` | `V1001` | **Looked up** from `Exercise2_Vendor_Master.csv` by the cleaned vendor name. Never invented. |
| 2 | `Vendor_Name` | Yes | Text, Title Case, trimmed | `Acme Corp` | Canonical spelling from the vendor master. Collapse case/spacing/punctuation variants to one name. |
| 3 | `Invoice_Number` | Yes | Text, `INV-####` | `INV-0093` | Strip any prefix/symbol, then zero-pad the number to **4 digits** and prefix `INV-`. |
| 4 | `Invoice_Date` | Yes | Text, `YYYYMMDD` | `20260603` | 8 digits, no separators. Parse whatever format the source used. 2-digit years are `20YY`. |
| 5 | `GL_Account` | Yes | Text, 4 digits | `6010` | Strip any `GL`/space prefix. Digits only. |
| 6 | `Cost_Center` | Yes | Text, `CC-###` | `CC-100` | Normalize `100`, `cc 100`, `CC-100` → `CC-100`. |
| 7 | `Amount` | Yes | Number, 2 decimals, no symbols | `1200.00` | Remove `$`, spaces, thousands commas. A value in **parentheses is a credit** → negative (`(45.00)` → `-45.00`). |
| 8 | `Currency` | Yes | Text, 3-letter ISO | `USD` | Default blank → `USD`; upper-case any existing value. |

## Hard rules the loader enforces
- **Header row exactly once, spelled exactly as above**, in this order.
- **No title rows, no blank rows, no subtotal/total rows, no notes column** — data rows only.
- **Every required field populated.** If a value truly cannot be derived from the source, stop
  and flag it — do **not** guess. (In this exercise every field *is* derivable, so a blank in
  your output means you missed a transformation.)
- **One row per invoice.** 10 source invoices → 10 upload rows.

## Validation before you upload
- Row count = **10**.
- `Amount` column sums to **19,786.49** (the one credit of −45.00 is already netted in).
- No `$`, commas, parentheses, or stray spaces anywhere in the file.
- Every `Vendor_ID` exists in the vendor master.

## The reusable prompt we hand the group
> *"Reshape `Exercise2_Vendor_Invoices_RAW_June.csv` into the exact layout in
> `Exercise2_ERP_AP_Upload_TEMPLATE.csv`, following `Exercise2_ERP_Field_Spec.md`. Look up
> `Vendor_ID` from `Exercise2_Vendor_Master.csv`. Drop the title, blank, subtotal, and junk
> rows. Convert every date to YYYYMMDD, strip currency symbols and commas from Amount, treat
> parentheses as a negative, and default blank Currency to USD. Then validate: 10 rows, Amount
> total 19,786.49, and no leftover symbols."*
