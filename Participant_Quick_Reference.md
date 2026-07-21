# Participant Quick Reference — Git & GitHub for Finance Ops
*Keep this open during the session. You do not need to memorize anything.*

## Where things happen (two places, no code editor)
- **The GitHub website (github.com)** in your browser — files, history, and commits.
- **The new GitHub Copilot app** — describe a task in plain English, review what it does, and let
  it land the result back in the repo. Then flip to the website to see the commit appear.

## The 6 words that explain Git
| Word | Plain-English meaning | The finance analogy |
|---|---|---|
| **Repository (repo)** | The project folder Git is watching | The binder that holds one close process |
| **Commit** | A saved snapshot with a note | Initialing and dating a worksheet |
| **Message** | The note on a commit | "June POS-to-GL tie-out, 8 exceptions" |
| **History** | The list of every commit | Your audit trail |
| **Branch** | A safe copy to try changes on | A scratch tab before you touch the real one |
| **Fork** | Your own copy of the repo on GitHub, made with one button | Your personal photocopy of the shared binder |
| **Clone** | A copy on your own computer (developer path — not used today) | Downloading the shared workbook |

**Why this beats `Reconciliation_FINAL_v3_reallyFINAL.xlsx`:** one file, one history, every version
recoverable, and a note explaining *why* each change happened.

## The GitHub tour — what you're looking at
- **Code tab** → the files. Click any file to view it.
- **History / Commits** → who changed what, when, and why.
- **Fork** → the button, top-right, that makes your own copy of a repo under your account.
- **Commit a change** → edit a file in the browser → write a short message → Commit.
- **Branch** → the dropdown that says `main`; make a branch to experiment safely.

## Fork your own copy (we'll do this together)
1. On the repo page, click **Fork** (top-right).
2. GitHub makes you your own complete copy — in your account, nothing to install.
3. From here on you work in **your** copy, so there's nothing you can break.

## Exercise 2 — The Tie-Out (if we run this one)
**Goal:** find every line where POS and the GL disagree, and by how much.
- **Match on:** `Invoice` **+** `Store` **+** `SKU` (all three together).
- **Ask for three buckets:** amount mismatches / in POS-not-GL / in GL-not-POS.
- **Done when:** the exceptions add back to the total variance.
- **Prompt to try (paste into the Copilot app):** *"Match these two files on Invoice + Store + SKU.
  Show every row that doesn't tie and by how much, grouped into amount mismatches, POS-only, and
  GL-only. Give me the total variance and confirm the exceptions sum to it."*

## Exercise 2 — The Reformatter (if we run this one)
**Goal:** turn the messy file into the exact upload layout.
- **Reorder** to the template's 8 columns, **drop** title/blank/subtotal/junk rows.
- **Dates →** `YYYYMMDD`. **Amounts →** no `$`/commas; `(45.00)` is a **negative**.
- **Vendor_ID** comes from the vendor master lookup. **Blank Currency →** `USD`.
- **Done when:** 10 rows, Amount total = **19,786.49**, no stray symbols.
- **Prompt to try (paste into the Copilot app):** *"Reshape the raw file into the template layout
  using the field spec. Look up Vendor_ID from the vendor master. Drop non-data rows, fix the dates
  and amounts, then validate 10 rows and a total of 19,786.49."*

## Finish on your own later (take-home — if we run short on time)
You forked your own copy, so you can redo the whole exercise anytime:
1. Open **your fork** on github.com (it's under your account).
2. Open the **GitHub Copilot app** and connect it to your fork.
3. Paste the exercise prompt from above and let it work.
4. Let the app **land the result as a commit**, then check your fork's **History** on the website.

## Golden rules while you follow along
1. **Read the output before you trust it.** The app is fast, not infallible — spot-check.
2. **Commit small, commit often,** with a message a teammate would understand.
3. **When something breaks, you can always go back** — that's the whole point of Git.
