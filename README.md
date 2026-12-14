# SUDARVA AI

### AI-Powered Customer Intelligence Platform

*Precision in every conversation. Intelligence in every decision.*

Sudarva AI is an AI-powered customer support intelligence platform designed to analyze customer messages, predict support intent, detect sentiment, assign ticket priority, and generate suggested responses.

## Key Features

- **Intent Classification:** Predicts customer support intent using TF-IDF and Linear SVM.
- **Sentiment Analysis:** Detects positive, negative, and neutral customer sentiment using VADER.
- **Priority Detection:** Assigns high, medium, or low priority using rule-based logic.
- **Ticket Summarization:** Generates concise summaries of customer issues.
- **Suggested Responses:** Generates template-based customer response suggestions.
- **REST API:** Provides ticket analysis and retrieval through FastAPI.
- **Interactive Dashboard:** Visualizes ticket analytics using Streamlit and Plotly.
- **Database Integration:** Stores analyzed tickets in SQLite.
- **Automated Testing:** Includes Pytest tests for core ML functionality.

## Machine Learning Performance

Three machine learning models were evaluated using a stratified train/test split.

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| Logistic Regression | 97.84% | 97.85% |
| Multinomial Naive Bayes | 97.66% | 97.66% |
| Linear SVM | 98.05% | 98.06% |

**Selected model:** Linear SVM.

*Evaluation note: The dataset is synthetic. These scores do not guarantee equivalent performance on real-world customer conversations.*

## Technology Stack

- Python
- Scikit-learn
- Pandas and NumPy
- NLTK / VADER
- FastAPI
- Streamlit
- Plotly
- SQLite
- Pytest

## Project Structure

```text
SudarvaAI/
├── app/
│   ├── api/
│   ├── database/
│   ├── ml/
│   └── services/
├── dashboard/
├── data/
├── models/
├── notebooks/
├── reports/
├── scripts/
├── tests/
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SudarvaAI
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

## Running the Application

### Start the FastAPI server

```powershell
python -m uvicorn app.api.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Start the Streamlit dashboard

Open another terminal, activate the virtual environment, and run:

```powershell
python -m streamlit run dashboard/app.py
```

Dashboard:

http://localhost:8501

## Running Tests

```powershell
python -m pytest tests/test_ml.py -v
```

## Future Enhancements

- Improve model generalization using real-world customer support data.
- Add calibrated prediction probabilities.
- Integrate a generative AI response engine.
- Introduce user authentication and role-based access.
- Add human feedback and model monitoring.
- Deploy the platform to a cloud environment.

---

**SUDARVA AI**

*Precision in every conversation. Intelligence in every decision.*