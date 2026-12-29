# file_handling_practice.py
"""Parse a text log of AI tool usage and write a summary file."""

from pathlib import Path

BASE_DIR = Path(__file__).parent
LOG_FILE = BASE_DIR / "data" / "ai_usage_log.txt"
SUMMARY_FILE = BASE_DIR / "output" / "usage_summary.txt"


def parse_line(line):
    """
    Convert one log line into a dictionary.

    Raises:
    ValueError: If a field is missing or a token count is not an integer.
    """
    fields = [field.strip() for field in line.split("|")]
    if len(fields) != 5:
        raise ValueError(f"expected 5 fields, found {len(fields)}")

    date, model, task, input_tokens, output_tokens = fields
    return {
        "date": date,
        "model": model,
        "task": task,
        "input_tokens": int(input_tokens),
        "output_tokens": int(output_tokens),
    }


def read_log(path):
    """
    Read a log file, skipping blank lines and comments.

    Returns:
    tuple: (records, errors), where errors describes the invalid lines.
    """
    records = []
    errors = []
    with open(path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                records.append(parse_line(line))
            except ValueError as error:
                errors.append(f"Line {line_number}: {error}")
    return records, errors


def total_tokens_by_model(records):
    """Return a dictionary that maps each model to its total token count."""
    totals = {}
    for record in records:
        tokens = record["input_tokens"] + record["output_tokens"]
        totals[record["model"]] = totals.get(record["model"], 0) + tokens
    return totals


def write_summary(path, totals):
    """Write the totals to a text file, highest usage first."""
    path.parent.mkdir(exist_ok=True)
    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    with open(path, "w", encoding="utf-8") as file:
        file.write("Total tokens by model\n")
        for model, tokens in ranked:
            file.write(f"{model}: {tokens}\n")


def main():
    """Parse the sample log and display the generated summary."""
    records, errors = read_log(LOG_FILE)
    print(f"Valid records: {len(records)}")
    print(f"Invalid lines: {len(errors)}")
    for error in errors:
        print(f"  {error}")

    write_summary(SUMMARY_FILE, total_tokens_by_model(records))
    print(f"\n--- {SUMMARY_FILE.name} ---")
    print(SUMMARY_FILE.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
