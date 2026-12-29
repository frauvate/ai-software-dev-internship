# File Handling Report

## AI-Assisted Software Development Internship

**Week 3 – Advanced Python & Core Data Structures: File Input/Output**

---

# Objective

The objective of this activity was to read data from text files, convert it into Python data structures, and write results back to disk. Variables disappear when a program ends, while files keep data between executions.

This report covers the `open()` function, file modes, the `with` statement, file paths, and a parser for a structured text log.

---

# Opening Files

The built-in `open()` function returns a file object. The mode defines what can be done with it:

| Mode | Purpose | If the File Exists | If the File Is Missing |
| ---- | ------- | ------------------ | ---------------------- |
| `"r"` | Read (default) | Reads from the start | Raises `FileNotFoundError` |
| `"w"` | Write | **Erases existing content** | Creates the file |
| `"a"` | Append | Adds to the end | Creates the file |
| `"x"` | Exclusive creation | Raises `FileExistsError` | Creates the file |

Adding `"b"` to a mode, as in `"rb"`, opens the file in binary mode for data such as images.

## The `with` Statement

A file should be closed after use. The `with` statement closes it automatically, even if an error occurs inside the block:

```python
with open("notes.txt", "w", encoding="utf-8") as file:
    file.write("First line\n")
    file.write("Second line\n")
```

`write()` does not add a line break, so `\n` must be included.

## Text Encoding

The default encoding can depend on the operating system and Python version. Setting `encoding="utf-8"` makes programs behave the same way on different computers and handles characters such as `ı`, `ş`, and `ł` correctly.

---

# Reading Files

| Approach | Result |
| -------- | ------ |
| `file.read()` | The whole file as one string |
| `file.readline()` | The next line |
| `file.readlines()` | A list of all lines |
| `for line in file` | One line at a time |

Iterating over the file is usually the best choice for large files because the whole content is not loaded into memory:

```python
with open("notes.txt", "r", encoding="utf-8") as file:
    for line_number, line in enumerate(file, start=1):
        print(f"{line_number}: {line.strip()}")
```

Each line includes its line break, which `strip()` removes along with other surrounding whitespace.

---

# Working with Paths

A relative path such as `"data/log.txt"` is resolved from the directory where the command is run, not from the location of the script. The `pathlib` module can build a path based on the script itself:

```python
from pathlib import Path

base_dir = Path(__file__).parent
log_file = base_dir / "data" / "ai_usage_log.txt"
```

---

# Hands-On Practice Script

The practice task was to parse a log of AI tool usage. Its fields are separated by the `|` character. The entries are sample data written for this exercise, not real API usage, and two lines are invalid on purpose.

Input file: `src/week-3/data/ai_usage_log.txt`

```text
# Sample data written for this exercise (not real API usage)
# date | model | task | input tokens | output tokens
2026-07-27 | claude-opus-5 | debugging | 1250 | 640
2026-07-27 | gpt-5.6-terra | explanation | 480 | 910
2026-07-28 | claude-sonnet-5 | refactoring | 2100 | 1875

2026-07-28 | gpt-5.6-luna | explanation | 300 | not-a-number
2026-07-29 | claude-opus-5 | documentation | 890 | 1320
2026-07-29 | gpt-5.6-sol | debugging
2026-07-30 | gpt-5.6-terra | refactoring | 1600 | 1450
```

Location of the script: `src/week-3/file_handling_practice.py`

```python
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
```

Execution of the script from the repository root:

```bash
python src/week-3/file_handling_practice.py
```

Output:

```text
Valid records: 5
Invalid lines: 2
  Line 7: invalid literal for int() with base 10: 'not-a-number'
  Line 9: expected 5 fields, found 3

--- usage_summary.txt ---
Total tokens by model
gpt-5.6-terra: 4440
claude-opus-5: 4100
claude-sonnet-5: 3975
```

## How the Parser Works

1. `read_log()` reads the file line by line and skips blank lines and comments.
2. `parse_line()` splits a line into five fields and converts the token counts to integers.
3. An invalid line raises a `ValueError`. The error is stored with its line number, and parsing continues.
4. `total_tokens_by_model()` adds up the tokens for each model in a dictionary.
5. `write_summary()` sorts the totals and writes them to `src/week-3/output/usage_summary.txt`.

Reporting invalid lines is important because silently skipping them would make the totals look complete when they are not.

The `output` folder is listed in `.gitignore` because its content can be generated again at any time.

---

# Learning Outcomes

This activity covered the following skills:

* Selecting the correct file mode and avoiding accidental overwriting.
* Closing files reliably using the `with` statement.
* Setting the text encoding explicitly.
* Reading files line by line.
* Building paths that do not depend on the current directory.
* Converting structured text into dictionaries.
* Reporting invalid input with line numbers.

---

# Conclusion

File handling connects a program to data that exists outside of it. Because external data can be incomplete or incorrect, a parser needs to handle invalid input as well as valid input. The next report examines exceptions in more detail.

---

# References

* [Python Tutorial: Reading and Writing Files](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files)
* [Python Documentation: pathlib](https://docs.python.org/3/library/pathlib.html)
