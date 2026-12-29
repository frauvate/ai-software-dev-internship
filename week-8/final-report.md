# Final Internship Report

## AI-Assisted Software Development Internship

**Week 8 – Capstone Project & Wrap-up: Final Report**

---

# Objective

This report summarizes the results of the 8-week internship program and reviews them against the learning agreement.

---

# Weekly Results

| Week | Topic | Result |
| ---- | ----- | ------ |
| 1 | Development environment | Git repository, virtual environment, and setup reports |
| 2 | Python fundamentals | Scripts for input, control flow, and functions |
| 3 | Data structures, files, and exceptions | Model catalog, log parser, and settings validation |
| 4 | Object-oriented programming | Task manager with JSON storage |
| 5 | Prompt engineering and LLM APIs | API client with three prompt techniques |
| 6 | Databases and SQL | Task manager with SQLite |
| 7 | FastAPI | REST API with validation and documentation |
| 8 | Capstone project | Web application with AI suggestions and 93 automated tests |

The task manager connects the second half of the program. It started as a group of classes in Week 4, received a database in Week 6 and an API in Week 7, and became a complete application in Week 8.

---

# Capstone Project

The **Internship Task Assistant** is a local web application for managing internship tasks. An AI model can suggest steps, but only a person can add them to a task. AI-assisted tasks must be reviewed before they can be completed.

![Task list with accepted suggestions and a completed review](images/reviewed.png)

More information:

* [Architecture report](architecture.md)
* [Testing report](testing.md)
* [Installation and usage](../src/week-8/README.md)
* [Final presentation](presentation.pptx)

---

# Review of the Success Criteria

| Criterion | Evidence |
| --------- | -------- |
| Code quality | Separate modules, docstrings, PEP 8 line length, and specific exceptions |
| Commit discipline | Each topic is saved in a separate commit with a clear description |
| Documentation quality | Reports for every week and a README for the capstone project |
| Problem solving | Documented errors and their solutions, such as the AI timeout in Week 5 |
| Capstone delivery | Working application, API documentation, unit tests, and API tests |

---

# Problems and Solutions

| Problem | Solution |
| ------- | -------- |
| An edited JSON file could bypass the review rule (Week 4) | The rule was added to the constructor and later to the database |
| No free access to Claude or GPT through an API (Week 5) | The free tier of the Gemini API was used |
| The AI model was overloaded (Week 5) | Retries were added, and a second model in the capstone project |
| Invalid Unicode input caused a server error (Week 7) | A custom error handler and a test were added in Week 8 |

---

# Use of AI Tools

AI assistants were used for explanations, code, debugging, and documentation, as allowed by the learning agreement. The following rules apply:

* The intern remains responsible for all committed code and must review and understand it first.
* Suggestions are checked by running the code and its tests.
* API keys are stored only in the `.env` file, which Git ignores.

The work with real model answers in Week 5 showed why these rules are necessary. The model presented some assumptions like facts, although the prompt asked it to mark them.

---

# Possible Improvements

1. Add editing and searching to the web page.
2. Add user accounts, so that a review records who performed it.
3. Evaluate the AI suggestions with a fixed set of example tasks.
4. Run the tests automatically after every push with GitHub Actions.

---

# Conclusion

The internship program led from basic terminal commands to a tested web application with a database and an AI service. The most important lesson is that using AI in software is mainly a question of control: external services can fail, answers can be wrong, and a person must be able to make the final decision.
