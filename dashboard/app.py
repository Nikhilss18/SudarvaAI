
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "supportiq.db"
REPORTS_DIR = BASE_DIR / "reports"

RESPONSE_SUMMARY_PATH = REPORTS_DIR / "response_evaluation_summary.csv"
RESPONSE_DETAILS_PATH = REPORTS_DIR / "response_evaluation.csv"

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Sudarva AI | Customer Intelligence",
    page_icon="🎯",
    layout="wide"
)

# ============================================================
# SUDARVA AI — PREMIUM DARK THEME
# ============================================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #0b1020;
    color: #e5e7eb;
}

/* Main content width and spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263248;
}

[data-testid="stSidebar"] h2 {
    color: #f8fafc;
    font-weight: 700;
}

/* Main headings */
h1, h2, h3 {
    color: #f8fafc !important;
    letter-spacing: -0.5px;
}

h1 {
    font-size: 2.5rem !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 1.65rem !important;
    font-weight: 700 !important;
}

/* Captions */
.stCaption, [data-testid="stCaptionContainer"] {
    color: #94a3b8 !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #172238, #111827);
    border: 1px solid #293750;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.18);
}

[data-testid="stMetricLabel"] {
    color: #a5b4fc !important;
    font-size: 0.9rem;
}

[data-testid="stMetricValue"] {
    color: #f8fafc !important;
    font-size: 2rem;
    font-weight: 750;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg, #4f46e5, #2563eb);
    color: white;
    border: none;
    border-radius: 9px;
    padding: 0.55rem 1.2rem;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border: 1px solid #818cf8;
    color: white;
    transform: translateY(-1px);
}

/* Input fields */
.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background: #172238;
    border-color: #334155;
    border-radius: 9px;
    color: #f8fafc;
}

/* Charts and dataframes */
[data-testid="stPlotlyChart"],
[data-testid="stDataFrame"] {
    background: #111827;
    border: 1px solid #263248;
    border-radius: 14px;
    padding: 10px;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #111827;
    border: 1px solid #293750;
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: #263248 !important;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Hide default Streamlit decoration */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# LOAD TICKETS
# ============================================================

@st.cache_data(ttl=5)
def load_tickets():

    if not DB_PATH.exists():
        return pd.DataFrame()

    with sqlite3.connect(DB_PATH) as connection:
        return pd.read_sql_query(
            "SELECT * FROM tickets ORDER BY created_at DESC, id DESC",
            connection
        )



# ============================================================
# PREMIUM DASHBOARD HEADER
# ============================================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:
    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #172554, #312e81, #172554);
        padding: 28px;
        border-radius: 18px;
        border: 1px solid #4338ca;
        margin-bottom: 20px;
    ">
        <div style="font-size: 13px; color: #a5b4fc;
                    letter-spacing: 2px; font-weight: 700;">
            AI CUSTOMER INTELLIGENCE
        </div>
        <h1 style="margin: 8px 0; color: white !important;">
            🎯 SUDARVA AI
        </h1>
        <p style="color: #c7d2fe; font-size: 16px; margin-bottom: 0;">
            Precision in every conversation.
            Intelligence in every decision.
        </p>
    </div>
    """, unsafe_allow_html=True)

with header_col2:
    st.write("")
    st.write("")
    if st.button("↻ Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# ============================================================
# LOAD TICKETS
# ============================================================

df = load_tickets()

if df.empty:
    st.info("No tickets found. Submit a ticket through the API first.")
    st.stop()
# ============================================================
# DATA PREPARATION
# ============================================================

for column in [
    "confidence",
    "probability_gap"
]:
    if column in df.columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

if "clarification_needed" in df.columns:
    df["clarification_needed"] = (
        pd.to_numeric(
            df["clarification_needed"],
            errors="coerce"
        )
        .fillna(0)
        .astype(bool)
    )
else:
    df["clarification_needed"] = False


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.title("Dashboard Filters")
st.sidebar.caption("Filter customer support tickets")

priority_options = ["All"] + sorted(
    df["priority"].dropna().unique().tolist()
)

selected_priority = st.sidebar.selectbox(
    "Ticket Priority",
    priority_options
)

sentiment_options = ["All"] + sorted(
    df["sentiment"].dropna().unique().tolist()
)

selected_sentiment = st.sidebar.selectbox(
    "Customer Sentiment",
    sentiment_options
)

intent_options = ["All"] + sorted(
    df["predicted_intent"].dropna().unique().tolist()
)

selected_intent = st.sidebar.selectbox(
    "Customer Intent",
    intent_options
)

search_query = st.sidebar.text_input(
    "Search Customer Messages",
    placeholder="Enter a keyword..."
)

clarification_filter = st.sidebar.selectbox(
    "Clarification Status",
    ["All", "Required", "Not Required"]
)


# ============================================================
# APPLY FILTERS
# ============================================================

filtered_df = df.copy()

if selected_priority != "All":
    filtered_df = filtered_df[
        filtered_df["priority"] == selected_priority
    ]

if selected_sentiment != "All":
    filtered_df = filtered_df[
        filtered_df["sentiment"] == selected_sentiment
    ]

if selected_intent != "All":
    filtered_df = filtered_df[
        filtered_df["predicted_intent"] == selected_intent
    ]

if search_query.strip():
    searchable_columns = [
        column for column in [
            "customer_message",
            "summary",
            "predicted_intent"
        ]
        if column in filtered_df.columns
    ]

    search_mask = pd.Series(
        False,
        index=filtered_df.index
    )

    for column in searchable_columns:
        search_mask |= filtered_df[column].fillna("").str.contains(
            search_query,
            case=False,
            regex=False
        )

    filtered_df = filtered_df[search_mask]

if clarification_filter == "Required":
    filtered_df = filtered_df[
        filtered_df["clarification_needed"]
    ]

elif clarification_filter == "Not Required":
    filtered_df = filtered_df[
        ~filtered_df["clarification_needed"]
    ]


# ============================================================
# OVERVIEW METRICS
# ============================================================

st.divider()
st.header("📊 Customer Support Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Tickets",
    len(filtered_df)
)

col2.metric(
    "High Priority",
    int((filtered_df["priority"] == "high").sum())
)

col3.metric(
    "Negative Sentiment",
    int((filtered_df["sentiment"] == "negative").sum())
)

col4.metric(
    "Clarification Required",
    int(filtered_df["clarification_needed"].sum())
)

st.caption(
    f"Displaying {len(filtered_df)} of {len(df)} saved tickets."
)


# ============================================================
# MODEL INTELLIGENCE
# ============================================================

st.divider()
st.header("🧠 Model Intelligence")

confidence_values = filtered_df["confidence"].dropna()

metric1, metric2, metric3 = st.columns(3)

metric1.metric(
    "Average Prediction Confidence",
    (
        f"{confidence_values.mean() * 100:.2f}%"
        if not confidence_values.empty
        else "N/A"
    )
)

metric2.metric(
    "Predictions with Confidence Data",
    len(confidence_values)
)

metric3.metric(
    "Clarification Rate",
    (
        f"{filtered_df['clarification_needed'].mean() * 100:.1f}%"
        if not filtered_df.empty
        else "N/A"
    )
)

if "model" in filtered_df.columns:
    models_used = (
        filtered_df["model"]
        .dropna()
        .unique()
        .tolist()
    )

    st.write(
        "**Models used:**",
        ", ".join(models_used) if models_used else "Not available"
    )

st.caption(
    "Prediction confidence is the model's calibrated probability estimate; "
    "it is not a guarantee that the predicted intent is correct."
)

# ============================================================
# RESPONSE INTELLIGENCE
# ============================================================

st.divider()
st.header("💬 Response Intelligence")

if not RESPONSE_SUMMARY_PATH.exists():
    st.warning(
        "Response evaluation report not found. "
        "Run: python -m app.ml.evaluate_responses"
    )

else:
    try:
        response_summary = pd.read_csv(
            RESPONSE_SUMMARY_PATH
        )

        summary_data = dict(
            zip(
                response_summary["metric"],
                response_summary["value"]
            )
        )

        def get_report_number(metric, default=0):
            try:
                return float(summary_data.get(metric, default))
            except (TypeError, ValueError):
                return default

        total_templates = int(
            get_report_number("total_templates")
        )

        valid_templates = int(
            get_report_number("valid_templates")
        )

        invalid_templates = int(
            get_report_number("invalid_templates")
        )

        duplicate_templates = int(
            get_report_number("duplicate_templates")
        )

        template_coverage = get_report_number(
            "template_coverage"
        )

        quality_score = get_report_number(
            "quality_score"
        )

        evaluation_status = str(
            summary_data.get("status", "UNKNOWN")
        ).upper()

        # Evaluation status
        if evaluation_status == "PASSED":
            st.success(
                f"Response Evaluation Status: {evaluation_status}"
            )
        else:
            st.warning(
                f"Response Evaluation Status: {evaluation_status}"
            )

        # Main metrics
        response_col1, response_col2, response_col3, response_col4 = (
            st.columns(4)
        )

        response_col1.metric(
            "Total Templates",
            total_templates
        )

        response_col2.metric(
            "Valid Templates",
            valid_templates
        )

        response_col3.metric(
            "Template Coverage",
            f"{template_coverage:.1f}%"
        )

        response_col4.metric(
            "Quality Score",
            f"{quality_score:.1f}%"
        )

        # Additional validation metrics
        validation_col1, validation_col2 = st.columns(2)

        validation_col1.metric(
            "Invalid Templates",
            invalid_templates
        )

        validation_col2.metric(
            "Duplicate Templates",
            duplicate_templates
        )

        # Quality checks
        st.subheader("Response Quality Checks")

        quality_checks = [
            ("All Templates Valid", "all_templates_valid"),
            ("No Duplicate Templates", "no_duplicate_templates"),
            ("Sentiment Handling", "sentiment_handling"),
            ("Priority Handling", "priority_handling")
        ]

        for check_label, check_key in quality_checks:

            check_value = str(
                summary_data.get(check_key, "False")
            ).strip().lower()

            passed = check_value in [
                "true", "1", "yes"
            ]

            if passed:
                st.write(f"✅ {check_label}")
            else:
                st.write(f"❌ {check_label}")

        # Detailed template evaluation
        if RESPONSE_DETAILS_PATH.exists():

            with st.expander(
                "View Individual Response Template Results"
            ):

                response_details = pd.read_csv(
                    RESPONSE_DETAILS_PATH
                )

                st.dataframe(
                    response_details,
                    use_container_width=True,
                    hide_index=True
                )

                response_csv = response_details.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Response Evaluation Details",
                    data=response_csv,
                    file_name="sudarva_ai_response_evaluation.csv",
                    mime="text/csv"
                )

        # Download summary report
        summary_csv = response_summary.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Response Evaluation Summary",
            data=summary_csv,
            file_name="sudarva_ai_response_summary.csv",
            mime="text/csv"
        )

        st.caption(
            "The quality score is based on the project's "
            "rule-based evaluation checks. It is not an "
            "independent measurement of real-world customer satisfaction."
        )

    except Exception as error:
        st.error(
            f"Unable to load response evaluation reports: {error}"
        )




# ============================================================
# TICKET ANALYTICS
# ============================================================

st.divider()
st.header("📈 Ticket Analytics")

if filtered_df.empty:
    st.info("No tickets match the selected filters.")

else:
    chart1, chart2 = st.columns(2)

    with chart1:

        priority_counts = (
            filtered_df["priority"]
            .value_counts()
            .rename_axis("Priority")
            .reset_index(name="Tickets")
        )

        fig_priority = px.bar(
            priority_counts,
            x="Priority",
            y="Tickets",
            title="Tickets by Priority",
            color="Priority"
        )

        st.plotly_chart(
            fig_priority,
            use_container_width=True
        )

    with chart2:

        sentiment_counts = (
            filtered_df["sentiment"]
            .value_counts()
            .rename_axis("Sentiment")
            .reset_index(name="Tickets")
        )

        fig_sentiment = px.pie(
            sentiment_counts,
            names="Sentiment",
            values="Tickets",
            title="Customer Sentiment Distribution",
            hole=0.4
        )

        st.plotly_chart(
            fig_sentiment,
            use_container_width=True
        )

    intent_counts = (
        filtered_df["predicted_intent"]
        .value_counts()
        .rename_axis("Intent")
        .reset_index(name="Tickets")
    )

    fig_intent = px.bar(
        intent_counts,
        x="Intent",
        y="Tickets",
        title="Customer Intent Distribution"
    )

    st.plotly_chart(
        fig_intent,
        use_container_width=True
    )


# ============================================================
# TICKET HISTORY
# ============================================================

st.divider()
st.header("📋 Ticket History")

if not filtered_df.empty:

    display_columns = [
        "id",
        "customer_message",
        "predicted_intent",
        "sentiment",
        "priority",
        "confidence",
        "clarification_needed",
        "created_at"
    ]

    available_columns = [
        column for column in display_columns
        if column in filtered_df.columns
    ]

    history_df = filtered_df[available_columns].copy()

    if "confidence" in history_df.columns:
        history_df["confidence"] = (
            history_df["confidence"] * 100
        ).round(2)

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# INDIVIDUAL TICKET DETAILS
# ============================================================

st.divider()
st.header("🔍 Ticket Details")

if not filtered_df.empty:

    ticket_ids = filtered_df["id"].tolist()

    selected_id = st.selectbox(
        "Select Ticket ID",
        ticket_ids
    )

    ticket = filtered_df[
        filtered_df["id"] == selected_id
    ].iloc[0]

    st.subheader(f"Ticket #{selected_id}")

    st.write("**Customer Message:**")
    st.write(ticket["customer_message"])

    detail1, detail2, detail3 = st.columns(3)

    detail1.write(
        f"**Intent:** {ticket['predicted_intent']}"
    )

    detail2.write(
        f"**Category:** {ticket['category']}"
    )

    detail3.write(
        f"**Priority:** {ticket['priority']}"
    )

    confidence = ticket.get("confidence")

    if pd.notna(confidence):
        st.metric(
            "Prediction Confidence",
            f"{confidence * 100:.2f}%"
        )
    else:
        st.write("**Prediction Confidence:** Not available")

    st.write(
        "**Probability Gap:**",
        (
            f"{ticket['probability_gap']:.4f}"
            if pd.notna(ticket.get("probability_gap"))
            else "Not available"
        )
    )

    st.write(
        "**Model:**",
        ticket.get("model") or "Not available"
    )

    st.write(
        "**Analysis Status:**",
        ticket.get("analysis_status") or "Not available"
    )

    if ticket["clarification_needed"]:
        st.warning("Clarification is required.")

        question = ticket.get("clarification_question")

        if pd.notna(question) and question:
            st.write("**Clarification Question:**", question)

    else:
        st.success("No clarification required for this prediction.")

    st.write("**Summary:**")
    st.write(ticket["summary"])

# ============================================================
# EXTRACTED CUSTOMER ENTITIES
# ============================================================

st.write("**Extracted Customer Information:**")

entities = ticket.get("entities", {})

if isinstance(entities, str):
    import json

    try:
        entities = json.loads(entities)
    except (json.JSONDecodeError, TypeError):
        entities = {}

if entities:

    entity_labels = {
        "invoice_number": "Invoice Number",
        "order_id": "Order ID",
        "payment_reference": "Payment Reference",
        "date": "Date",
        "amount": "Amount"
    }

    for entity_type, values in entities.items():

        label = entity_labels.get(
            entity_type,
            entity_type.replace("_", " ").title()
        )

        if not isinstance(values, list):
            values = [values]

        st.write(
            f"**{label}:** {', '.join(map(str, values))}"
        )

else:
    st.caption("No customer entities extracted for this ticket.")

# Suggested Response
st.write("**Suggested Response:**")
st.info(ticket["suggested_response"])


# ============================================================
# EXPORT TICKETS
# ============================================================

st.divider()
st.header("📥 Export Ticket Data")

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Tickets as CSV",
    data=csv_data,
    file_name="sudarva_ai_tickets.csv",
    mime="text/csv"
)