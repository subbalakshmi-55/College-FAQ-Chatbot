# College FAQ Chatbot

A beginner-friendly college FAQ chatbot built with Python, Streamlit, NLTK, and scikit-learn. It preprocesses questions, represents them with TF-IDF, and uses cosine similarity to select the closest FAQ answer. The FAQ data is stored locally in JSON, so the app does not need paid APIs, API keys, or an internet connection after its Python dependencies have been installed.

## Features

- Answers common questions about admissions, courses, fees, timings, exams, attendance, the library, scholarships, housing, and contact details.
- Matches alternative phrasings with TF-IDF and cosine similarity.
- Shows a friendly response when no FAQ is a suitable match.
- Keeps the current conversation visible, provides suggested questions, and includes a clear-chat button.
- Uses local NLTK tokenization and stemming without downloading language datasets.
- Validates the FAQ file and reports clear errors for missing or invalid data.

## Sample college information

`faqs.json` contains fictional Greenfield College information for demonstration. **Replace all sample college details, dates, fees, policies, and contact information with verified information from your actual college before sharing or using the chatbot.** Edit the questions, `variations`, and answers in `faqs.json`; keep it as a JSON list where each FAQ has a non-empty `question` and `answer`.

## Requirements

- Python 3.10 or later
- pip

## Installation

Open a terminal in this project folder and create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

```bash
# Windows
.venv\Scripts\activate

# macOS or Linux
source .venv/bin/activate
```

Install the project libraries:

```bash
python -m pip install -r requirements.txt
```

## Run the chatbot

From the project folder, run:

```bash
streamlit run app.py
```

Streamlit opens the chatbot in your browser. Type a college question or choose one of the suggested questions. The first dependency installation requires internet access; the chatbot itself uses local data and runs offline after installation.

## Run the tests

```bash
python -m unittest -v
```

## Project structure

```text
college-faq-chatbot/
├── .gitignore
├── README.md
├── app.py
├── chatbot.py
├── faqs.json
├── requirements.txt
└── test_chatbot.py
```

## Upload to GitHub

1. Create a new repository on GitHub (or open the repository where you want this project).
2. In a terminal, change to this project folder and initialize Git if needed:

   ```bash
   git init
   git add app.py chatbot.py faqs.json requirements.txt README.md .gitignore test_chatbot.py
   git commit -m "Add College FAQ Chatbot"
   ```

3. Add your repository as the remote and push the branch (replace the URL with your repository's URL):

   ```bash
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
   git push -u origin main
   ```

Do not upload your `.venv` folder. It is excluded by `.gitignore`.
