# Development Environment Setup Report

## AI-Assisted Software Development Internship

**Week 1 – Orientation and Environment Setup**

---

# Objective

The first stage of the internship focused on preparing a complete development environment required for AI-assisted software development. This involved installing essential software, configuring development tools, creating a version-controlled workspace, and verifying that all components worked together correctly.

The objective of this setup was to establish a clean, reproducible, and efficient development environment that will be used throughout the internship.

---

# System Information

| Component            | Value                               |
| -------------------- | ----------------------------------- |
| Operating System     | Windows 11                          |
| IDE                  | Visual Studio Code                  |
| Programming Language | Python 3.11                         |
| Version Control      | Git                                 |
| Remote Repository    | GitHub                              |
| Terminal             | Windows PowerShell / Command Prompt |
| AI Assistant         | ChatGPT                             |

---

# Development Tools Installation

## 1. Visual Studio Code

Visual Studio Code was selected as the primary integrated development environment (IDE) due to its lightweight architecture, extensive extension ecosystem, integrated terminal, and strong Python development support.

### Installed Extensions

* Python
* Pylance
* Jupyter
* GitLens
* Error Lens
* Material Icon Theme *(optional)*
* Prettier *(optional for formatting)*

These extensions improve code completion, syntax analysis, debugging, Git integration, notebook support, and overall development productivity.

---

## 2. Python Installation

Python was installed as the primary programming language for the internship.

After installation, the following commands were executed to verify the installation:

```bash
python --version
pip --version
```

The successful execution of these commands confirmed that Python and the package manager (pip) were correctly installed and added to the system PATH.

---

## 3. Git Installation

Git was installed to enable version control throughout the internship.

Installation was verified using:

```bash
git --version
```

Git user information was configured using:

```bash
git config --global user.name "Your Name"

git config --global user.email "your@email.com"
```

Configuration was verified with:

```bash
git config --list
```

---

# Workspace Preparation

A dedicated project directory was created to organize internship materials.

Example structure:

```text
AI-Software-Development-Internship/

│── README.md
│── week-01/
│── week-02/
│── docs/
│── src/
│── .gitignore
```

This structure separates documentation, source code, and weekly tasks to maintain an organized workflow.

---

# Virtual Environment Configuration

A dedicated Python virtual environment was created to isolate project dependencies from the global Python installation.

Creation command:

```bash
python -m venv .venv
```

Activation (Windows):

```bash
.venv\Scripts\activate
```

Once activated, installed packages remain isolated within the project environment, ensuring dependency consistency and preventing version conflicts.

---

# Dependency Management

The package installer was upgraded to the latest version.

```bash
python -m pip install --upgrade pip
```

Installed packages can be exported using:

```bash
pip freeze > requirements.txt
```

This enables the environment to be recreated easily on another machine.

---

# GitHub Repository Initialization

A GitHub repository was created to track project progress throughout the internship.

Repository initialization:

```bash
git init
```

Files were staged:

```bash
git add .
```

Initial commit:

```bash
git commit -m "Initial project setup"
```

Remote repository connection:

```bash
git remote add origin <repository-url>
```

Project uploaded:

```bash
git push -u origin main
```

Version control will be maintained throughout the internship using regular commits documenting completed tasks and milestones.

---

# Visual Studio Code Configuration

The following features were configured:

* Integrated terminal
* Python interpreter selection
* Automatic linting
* IntelliSense
* Syntax highlighting
* Source Control integration
* File Explorer organization

The integrated terminal enables development without switching between external applications, improving workflow efficiency.

---

# Initial Verification

Several tests were conducted to verify that the environment was functioning correctly.

Python verification:

```python
print("Development environment successfully configured.")
```

Git verification:

```bash
git status
```

Terminal verification:

```bash
python hello.py
```

All tests completed successfully, confirming that the environment was ready for software development activities.

---

# Development Workflow

The intended workflow during the internship is as follows:

1. Create or update project files.
2. Test the implementation locally.
3. Use ChatGPT to review, explain, optimize, or debug code when necessary.
4. Commit completed work to Git.
5. Push changes to the GitHub repository.
6. Document completed tasks and learning outcomes.

This workflow supports incremental development while maintaining proper version control and documentation.

---

# Learning Outcomes

By completing the environment setup, the following competencies were achieved:

* Installation and configuration of professional development tools.
* Python environment setup.
* Git installation and configuration.
* GitHub repository creation.
* Basic version control workflow.
* Virtual environment management.
* IDE customization for Python development.
* Workspace organization.
* Preparation for AI-assisted software development.

---

# Conclusion

The development environment has been successfully configured and verified. All essential software components, development tools, and version control systems are operational. The workspace is now prepared for subsequent internship activities, including AI-assisted programming, debugging, documentation, and collaborative software development.
