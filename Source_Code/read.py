import csv
import sys
from pathlib import Path


DATA_FILE = Path(__file__).resolve().parent / "data_test.csv"
TABLE_COLUMNS = ("TC ID", "Test Case", "Status")


def read_test_cases():
    with DATA_FILE.open(encoding="utf-8-sig", newline="") as csv_file:
        rows = list(csv.reader(csv_file))

    header_index = next(
        (index for index, row in enumerate(rows)
         if row and row[0].strip() == "TC ID"),
        None,
    )
    if header_index is None:
        raise ValueError(f"Could not find the 'TC ID' header in {DATA_FILE}")

    headers = [header.strip() for header in rows[header_index]]
    cases = []
    for row in rows[header_index + 1:]:
        if not row or not row[0].strip().startswith("TC_LOGIN_"):
            continue
        case = dict(zip(headers, row))
        cases.append([
            case.get(column, "").strip() or ("Not run yet" if column == "Status" else "")
            for column in TABLE_COLUMNS
        ])
    return cases


def print_table(headers, rows):
    widths = [
        max([len(header)] + [len(row[index]) for row in rows])
        for index, header in enumerate(headers)
    ]
    separator = "  ".join("-" * width for width in widths)

    print("  ".join(header.ljust(width) for header, width in zip(headers, widths)))
    print(separator)
    for row in rows:
        print("  ".join(value.ljust(width) for value, width in zip(row, widths)))
        print(separator)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    cases = read_test_cases()
    print("Bảng Test Case")
    print_table(TABLE_COLUMNS, cases)


if __name__ == "__main__":
    main()
