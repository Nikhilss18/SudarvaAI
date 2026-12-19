
# SUDARVA AI
### AI-Powered Customer Intelligence Platform

**Precision in every conversation. Intelligence in every decision.**

SudarvaAI is an AI-powered customer support intelligence platform that analyzes customer messages and transforms them into structured support insights.

It combines machine learning, sentiment analysis, priority detection, ticket summarization, entity extraction and response suggestions through a FastAPI backend and an interactive Streamlit dashboard.

---

## Key Features

- **Intent Classification** — Predicts customer support intent using TF-IDF and Linear SVM.
- **Sentiment Analysis** — Identifies positive, negative and neutral sentiment using VADER.
- **Priority Detection** — Assigns high, medium or low priority using rule-based logic.
- **Ticket Summarization** — Generates concise summaries of customer issues.
- **Entity Extraction** — Extracts relevant information such as invoice numbers, order IDs, payment references, dates and amounts.
- **Suggested Responses** — Generates template-based customer response suggestions.
- **Clarification Handling** — Identifies cases where additional customer information is required.
- **REST API** — Exposes ticket analysis and ticket history through FastAPI.
- **Interactive Dashboard** — Displays ticket analytics, model intelligence, response evaluation and ticket history.
- **SQLite Integration** — Stores analyzed tickets locally.
- **Automated Testing** — Includes Pytest tests for core functionality.

---

## Application Screenshots

### Customer Support Dashboard

![SudarvaAI Dashboard](docs/images/dashboard-overview.png)

### Model and Response Intelligence

![SudarvaAI Model Intelligence](docs/images/model-response-intelligence.png)

## System Architecture

```mermaid
flowchart TD
    A[Customer Message] --> B[FastAPI]
    B --> C[Text Analysis Pipeline]
    C --> D[Intent Classification]
    C --> E[Sentiment Analysis]
    C --> F[Entity Extraction]
    D --> G[Priority Detection]
    E --> G
    F --> H[Ticket Summary]
    G --> H
    H --> I[Suggested Response]
    I --> J[SQLite Database]
    J --> K[Streamlit Dashboard]
```

---

## Machine Learning Performance

Three machine learning models were evaluated using a stratified train/test split.

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| Logistic Regression | 97.84% | 97.85% |
| Multinomial Naive Bayes | 97.66% | 97.66% |
| **Linear SVM** | **98.05%** | **98.06%** |

**Selected model:** Linear SVM

> **Evaluation note:** These results were obtained using a synthetic customer-support dataset. They should not be interpreted as a guarantee of performance on real-world customer conversations. Further validation on representative real-world data is required.

---

## Technology Stack

| Area | Technologies |
|---|---|
| Programming Language | Python |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF |
| Sentiment Analysis | VADER |
| Data Processing | Pandas, NumPy |
| Backend API | FastAPI, Pydantic |
| Dashboard | Streamlit, Plotly |
| Database | SQLite |
| Testing | Pytest |
| Dataset | Hugging Face Datasets |

---

## Project Structure

```text
SudarvaAI/
│
├── app/
│   ├── api/
│   │   └── main.py
│   ├── database/
│   │   └── db.py
│   ├── ml/
│   │   ├── analyze.py
│   │   ├── entities.py
│   │   ├── evaluate_responses.py
│   │   ├── predict.py
│   │   ├── priority.py
│   │   ├── response.py
│   │   ├── sentiment.py
│   │   └── train.py
│   └── services/
│
├── dashboard/
│   └── app.py
│
├── models/
│   └── intent_classifier.joblib
│
├── reports/
│   ├── eda/
│   ├── classification_report.csv
│   ├── confusion_matrix.csv
│   ├── model_comparison.csv
│   ├── response_evaluation.csv
│   └── response_evaluation_summary.csv
│
├── scripts/
│   ├── download_data.py
│   └── eda.py
│
├── tests/
│   ├── test_ml.py
│   └── test_response.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Nikhilss18/SudarvaAI.git
cd SudarvaAI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Download the training dataset

```bash
python scripts/download_data.py
```

The script downloads the Bitext customer-support dataset from Hugging Face and saves it as:

```text
data/customer_support.csv
```

The dataset and local database are excluded from the Git repository.

---

## Running the Application

### 1. Start the FastAPI backend

```bash
python -m uvicorn app.api.main:app --reload
```

API base URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 2. Available API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome information |
| GET | `/health` | Health check |
| POST | `/analyze` | Analyze a customer message |
| GET | `/tickets` | Retrieve saved tickets |

### 3. Test the analysis endpoint

Run this in PowerShell while the API server is running:

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/analyze" `
  -Method Post `
  -ContentType "application/json" `
  -Body (@{
    message = "I need help with my recent payment."
  } | ConvertTo-Json)
```

### 4. Start the Streamlit dashboard

Open a second terminal, activate the virtual environment and run:

```bash
python -m streamlit run dashboard/app.py
```

Dashboard URL:

```text
http://localhost:8501
```

Submit a ticket through the API first to populate the dashboard with ticket data.

---

## Running Tests

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

**Latest recorded test result:** 11 passed.

---

## Future Enhancements

- Validate model performance on representative real-world customer-support data.
- Improve model generalization and prediction calibration.
- Integrate a generative AI response engine.
- Introduce user authentication and role-based access.
- Add human feedback and model monitoring.
- Deploy the API and dashboard to a cloud environment.

---

## Project Status

SudarvaAI is an evolving portfolio project focused on applying machine learning and Python backend technologies to customer-support intelligence.

It is currently a local prototype and is not presented as a production-ready customer-support system.

---

## Author

**Nikhil S S**

GitHub: [@Nikhilss18](https://github.com/Nikhilss18)

Project Repository: [SudarvaAI](https://github.com/Nikhilss18/SudarvaAI)

---

**SUDARVA AI**

*Precision in every conversation. Intelligence in every decision.*
