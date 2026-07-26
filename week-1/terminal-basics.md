# Terminal Basics Report

## AI-Assisted Software Development Internship

**Week 1 – Introduction to Terminal and Basic Command-Line Operations**

---

# Objective

The objective of this activity was to become familiar with the command-line interface (CLI) and learn the fundamental terminal commands used in software development workflows. Although modern Integrated Development Environments (IDEs) provide graphical interfaces, many development tasks—including project management, version control, package installation, and automation—are performed through the terminal.

Developing confidence in using terminal commands is an essential skill for efficient software development.

---

# Introduction to the Terminal

A terminal (or command-line interface) allows users to interact directly with the operating system by executing text-based commands.

Unlike graphical interfaces, terminal commands provide precise control over file systems, development tools, and automation processes. Throughout the internship, the integrated terminal within Visual Studio Code was used alongside Windows PowerShell.

The terminal will continue to serve as the primary interface for executing Python programs, managing Git repositories, installing dependencies, and navigating project directories.

---

# Working Directory Navigation

Understanding directory navigation is fundamental before creating or managing software projects.

The following commands were practiced:

## Display Current Directory

```bash
pwd
```

Displays the current working directory.

---

## List Directory Contents

```bash
ls
```

Displays all files and folders located in the current directory.

Common options:

```bash
ls -a
ls -l
```

* **-a** displays hidden files.
* **-l** displays detailed file information.

---

## Change Directory

```bash
cd folder_name
```

Moves into another directory.

Examples:

```bash
cd Documents
cd ..
cd .
```

* `..` moves to the parent directory.
* `.` refers to the current directory.

---

# File and Directory Management

Several commands were practiced for creating and organizing project files.

## Create Directory

```bash
mkdir project-name
```

Creates a new folder.

Example:

```bash
mkdir week-01
```

---

## Create File

```bash
touch notes.md
```

Creates an empty file.

*(On Windows PowerShell, similar results can be achieved using `New-Item`.)*

Example:

```powershell
New-Item notes.md -ItemType File
```

---

## Copy Files

```bash
cp source.txt destination.txt
```

Duplicates an existing file.

---

## Move or Rename Files

```bash
mv oldname.py newname.py
```

Moves or renames a file.

---

## Delete Files

```bash
rm filename.txt
```

Removes a file.

Directories can be removed using:

```bash
rm -r folder_name
```

These commands should be used carefully because deleted files cannot always be recovered.

---

# Python Execution from Terminal

Python programs were executed directly from the command line.

Example:

```bash
python hello.py
```

Interactive Python mode can also be started using:

```bash
python
```

This launches the Python interpreter, allowing immediate execution of Python statements.

Example:

```python
>>> print("Hello World")
```

Exit using:

```python
exit()
```

or

```bash
Ctrl + Z
```

on Windows.

---

# Package Management

Python packages were managed using **pip**.

Installed packages:

```bash
pip list
```

Install a package:

```bash
pip install package-name
```

Upgrade a package:

```bash
pip install --upgrade package-name
```

Remove a package:

```bash
pip uninstall package-name
```

These commands are essential for maintaining project dependencies throughout the internship.

---

# Git Commands Practiced

Since Git is heavily terminal-based, several version control commands were introduced.

Repository status:

```bash
git status
```

Initialize repository:

```bash
git init
```

Stage files:

```bash
git add .
```

Commit changes:

```bash
git commit -m "Initial commit"
```

View commit history:

```bash
git log
```

Display configured remotes:

```bash
git remote -v
```

Push repository:

```bash
git push
```

These commands establish the foundation for collaborative software development and source code management.

---

# Terminal Productivity

Several useful shortcuts were introduced during practice.

| Shortcut                 | Description                           |
| ------------------------ | ------------------------------------- |
| ↑ / ↓                    | Browse command history                |
| Tab                      | Auto-complete file or directory names |
| Ctrl + C                 | Stop the currently running process    |
| Ctrl + L *(Linux/macOS)* | Clear terminal screen                 |
| cls *(Windows)*          | Clear PowerShell or Command Prompt    |

These shortcuts significantly improve efficiency during daily development.

---

# Practical Exercise

A simple workflow was performed to reinforce the learned commands.

Example sequence:

```bash
mkdir terminal-practice

cd terminal-practice

python -m venv .venv

git init

touch README.md

git status
```

This exercise demonstrated how terminal commands are combined to initialize a new software project.

---

# Learning Outcomes

Upon completing this activity, the following competencies were acquired:

* Navigating the file system using terminal commands.
* Creating, renaming, copying, moving, and deleting files and directories.
* Executing Python scripts from the command line.
* Managing Python packages using pip.
* Performing basic Git operations through the terminal.
* Using terminal shortcuts to improve productivity.
* Understanding the role of the command-line interface within the software development lifecycle.

---

# Conclusion

This activity provided practical experience with essential terminal commands required in modern software development. Familiarity with command-line tools improves efficiency, supports automation, and enables seamless interaction with development environments, programming languages, and version control systems. These foundational skills will be applied throughout the remaining stages of the internship.
