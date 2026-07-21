import argparse
import csv
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path


def normalize_vendor_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (value or "").lower())


def parse_date_to_yyyymmdd(value: str) -> str:
    text = (value or "").strip()
    formats = (
        "%m/%d/%Y",
        "%m/%d/%y",
        "%d-%b-%Y",
        "%d-%b-%y",
        "%Y/%m/%d",
        "%B %d, %Y",
        "%m.%d.%Y",
        "%Y-%m-%d",
    )
    for fmt in formats:
        try:
            dt = datetime.strptime(text, fmt)
            return dt.strftime("%Y%m%d")
        except ValueError:
            continue
    raise ValueError(f"Unable to parse date: {value!r}")


def parse_invoice_number(value: str) -> str:
    digits = "".join(ch for ch in (value or "") if ch.isdigit())
    if not digits:
        raise ValueError(f"Invoice number missing digits: {value!r}")
    return f"INV-{int(digits):04d}"


def parse_gl_account(value: str) -> str:
    digits = "".join(ch for ch in (value or "") if ch.isdigit())
    if len(digits) != 4:
        raise ValueError(f"GL account must be 4 digits after cleanup: {value!r}")
    return digits


def parse_cost_center(value: str) -> str:
    digits = "".join(ch for ch in (value or "") if ch.isdigit())
    if not digits:
        raise ValueError(f"Cost center missing digits: {value!r}")
    return f"CC-{int(digits):03d}"


def parse_amount(value: str) -> Decimal:
    text = (value or "").strip()
    negative = text.startswith("(") and text.endswith(")")
    cleaned = text.replace("$", "").replace(",", "").replace("(", "").replace(")", "").replace(" ", "")
    if not cleaned:
        raise ValueError("Amount is blank after cleanup")
    try:
        amount = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid amount: {value!r}") from exc
    return -amount if negative else amount


def load_vendor_master(path: Path) -> dict[str, tuple[str, str]]:
    mapping: dict[str, tuple[str, str]] = {}
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            canonical_name = (row.get("Vendor_Name") or "").strip()
            vendor_id = (row.get("Vendor_ID") or "").strip()
            if not canonical_name or not vendor_id:
                continue
            mapping[normalize_vendor_key(canonical_name)] = (canonical_name, vendor_id)
    return mapping


def find_source_header_row(rows: list[list[str]]) -> tuple[int, list[str]]:
    required = {"vendor", "invoice #", "date", "amount", "gl", "cost center", "currency"}
    for idx, row in enumerate(rows):
        normalized = {cell.strip().lower() for cell in row if cell.strip()}
        if required.issubset(normalized):
            return idx, row
    raise ValueError("Could not find source header row in raw invoice file")


def should_drop_raw_row(row: dict[str, str]) -> bool:
    note = (row.get("Notes") or "").strip().lower()
    vendor = (row.get("Vendor") or "").strip()
    invoice = (row.get("Invoice #") or "").strip()
    date = (row.get("Date") or "").strip()
    amount = (row.get("Amount") or "").strip()

    if "subtotal" in note or "end of file" in note:
        return True
    if not any([vendor, invoice, date, amount]):
        return True
    return False


def read_raw_records(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))

    header_idx, header_row = find_source_header_row(rows)
    data_rows = rows[header_idx + 1 :]

    records: list[dict[str, str]] = []
    for raw in data_rows:
        padded = raw + [""] * (len(header_row) - len(raw))
        record = {header_row[i].strip(): padded[i].strip() for i in range(len(header_row))}
        if should_drop_raw_row(record):
            continue
        records.append(record)
    return records


def load_template_headers(path: Path) -> list[str]:
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = next(reader, None)
    if not header:
        raise ValueError("Template file is empty")
    return header


def transform_records(
    raw_records: list[dict[str, str]],
    vendor_master: dict[str, tuple[str, str]],
) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    for row in raw_records:
        vendor_raw = row.get("Vendor", "")
        vendor_key = normalize_vendor_key(vendor_raw)
        if vendor_key not in vendor_master:
            raise ValueError(f"Vendor not found in master: {vendor_raw!r}")

        vendor_name, vendor_id = vendor_master[vendor_key]
        amount = parse_amount(row.get("Amount", ""))
        currency = (row.get("Currency") or "").strip().upper() or "USD"

        result.append(
            {
                "Vendor_ID": vendor_id,
                "Vendor_Name": vendor_name,
                "Invoice_Number": parse_invoice_number(row.get("Invoice #", "")),
                "Invoice_Date": parse_date_to_yyyymmdd(row.get("Date", "")),
                "GL_Account": parse_gl_account(row.get("GL", "")),
                "Cost_Center": parse_cost_center(row.get("Cost Center", "")),
                "Amount": f"{amount:.2f}",
                "Currency": currency,
            }
        )
    return result


def validate_output(rows: list[dict[str, str]], vendor_master_ids: set[str]) -> None:
    if len(rows) != 10:
        raise ValueError(f"Expected 10 rows, found {len(rows)}")

    total = sum(Decimal(row["Amount"]) for row in rows)
    if total != Decimal("19786.49"):
        raise ValueError(f"Amount total mismatch: expected 19786.49, got {total}")

    leftover_pattern = re.compile(r"[$(),]")
    for row in rows:
        if row["Vendor_ID"] not in vendor_master_ids:
            raise ValueError(f"Unknown Vendor_ID in output: {row['Vendor_ID']}")
        for field, value in row.items():
            if value != value.strip():
                raise ValueError(f"Leading/trailing spaces found in {field}: {value!r}")
            if leftover_pattern.search(value):
                raise ValueError(f"Leftover symbol found in {field}: {value!r}")


def write_output(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reshape vendor invoice CSV into ERP AP upload layout with validation."
    )
    parser.add_argument("--raw", required=True, help="Path to raw vendor invoice CSV")
    parser.add_argument("--template", required=True, help="Path to ERP upload template CSV")
    parser.add_argument("--vendor-master", required=True, help="Path to vendor master CSV")
    parser.add_argument("--output", required=True, help="Path for reshaped output CSV")
    args = parser.parse_args()

    raw_path = Path(args.raw)
    template_path = Path(args.template)
    vendor_master_path = Path(args.vendor_master)
    output_path = Path(args.output)

    vendor_master = load_vendor_master(vendor_master_path)
    vendor_master_ids = {vendor_id for _, vendor_id in vendor_master.values()}
    template_headers = load_template_headers(template_path)
    raw_records = read_raw_records(raw_path)
    transformed = transform_records(raw_records, vendor_master)
    validate_output(transformed, vendor_master_ids)
    write_output(output_path, template_headers, transformed)

    print(f"Wrote {len(transformed)} rows to {output_path}")
    print("Validation passed: rows=10, amount_total=19786.49, no leftover symbols")


if __name__ == "__main__":
    main()
