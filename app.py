
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components
import re

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from ai_analyst import ask_gemini
from io import BytesIO


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

st.set_page_config(
    page_title="InsightAI | Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. GLOBAL DESIGN
# ==================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root {
  --bg:#070B14; --sidebar:#0A1220; --panel:#0E1929; --panel2:#111F32;
  --border:#24364D; --blue:#579BFF; --cyan:#2DD4BF; --purple:#A78BFA;
  --text:#F3F6FC; --muted:#91A2B9;
}
html, body, [class*="css"] { font-family:'Inter',sans-serif !important; }
.stApp { background:var(--bg); color:var(--text); }
[data-testid="stHeader"] { background:rgba(7,11,20,.92); }
[data-testid="stToolbar"] { right:1rem; }
.block-container { max-width:1600px; padding:1.8rem 2.2rem 2.8rem; }
[data-testid="stSidebar"] { background:var(--sidebar); border-right:1px solid var(--border); }
[data-testid="stSidebar"] > div:first-child { background:var(--sidebar); }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  padding:10px 12px; border:1px solid transparent; border-radius:9px;
  color:#B8C6D9; font-size:13px; font-weight:600; transition:all .15s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  background:#13243A; border-color:#28415F; color:#fff;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] {
  background:#142A45; border-color:#28527D; color:#fff;
}
h1,h2,h3,h4 { color:var(--text) !important; font-weight:700 !important; letter-spacing:-.02em; }
h1 { font-size:30px !important; }
h2 { font-size:20px !important; }
h3 { font-size:15px !important; }
p,label,.stCaption { color:var(--muted); }
[data-testid="stMetric"] {
  position:relative; overflow:hidden; min-height:122px; padding:18px 19px;
  background:linear-gradient(145deg,#14243A,#0E1929);
  border:1px solid var(--border); border-radius:12px;
  box-shadow:0 8px 24px rgba(0,0,0,.20);
}
[data-testid="stMetric"]:before {
  content:""; position:absolute; left:0; top:0; height:3px; width:100%;
  background:linear-gradient(90deg,var(--blue),var(--cyan));
}
[data-testid="stMetricLabel"] { color:#A9B9CE !important; font-size:10px !important; font-weight:700 !important; letter-spacing:.08em; }
[data-testid="stMetricValue"] { color:#fff !important; font-size:27px !important; font-weight:800 !important; }
[data-testid="stMetricDelta"] { font-size:11px !important; }
[data-testid="stDataFrame"] { background:var(--panel) !important; border:1px solid var(--border); border-radius:11px; overflow:hidden; }
[data-testid="stPlotlyChart"] { background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:8px; }
[data-testid="stTextInput"] input {
  background:#101D30 !important; color:#F3F6FC !important;
  border:1px solid #314965 !important; border-radius:9px !important; min-height:42px;
}
[data-testid="stTextInput"] input:focus { border-color:var(--blue) !important; box-shadow:0 0 0 1px var(--blue) !important; }
[data-testid="stSelectbox"] > div > div { background:#101D30; color:#F3F6FC; border-color:var(--border); }
.stButton > button { background:#142A45; color:#EAF2FF; border:1px solid #31577F; border-radius:8px; font-weight:600; }
.stButton > button:hover { background:#1B3A5E; border-color:var(--blue); color:#fff; }
hr { border-color:var(--border); }
[data-testid="stAlert"] { background:#112239; border:1px solid #294766; color:#F3F6FC; }
[data-testid="stMarkdownContainer"] { color:#DCE6F4; }
.insight-eyebrow { color:var(--blue); font-size:10px; font-weight:800; letter-spacing:2px; text-transform:uppercase; }
.insight-subtitle { color:var(--muted); font-size:12px; margin-top:5px; }
.insight-panel-title { color:#EAF1FB; font-size:13px; font-weight:700; letter-spacing:.02em; margin:4px 0 10px; }
.insight-search-panel { background:linear-gradient(120deg,#10223A,#0D1929); border:1px solid #315477; border-left:3px solid #579BFF; border-radius:11px; padding:14px 16px; margin:4px 0 18px; }
.insight-count { color:#8FBFFF; font-size:11px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. DATABASE CONNECTION
# ==================================================


@st.cache_resource
def get_engine():

    def get_setting(key, default=None):
        try:
            return st.secrets[key]
        except Exception:
            return os.getenv(key, default)

    db_host = get_setting("DB_HOST")

    connection_url = URL.create(
        "mysql+pymysql",
        username=get_setting("DB_USER"),
        password=get_setting("DB_PASSWORD"),
        host=db_host,
        port=int(get_setting("DB_PORT", "3306")),
        database=get_setting("DB_NAME"),
        query={
            "ssl_verify_cert": "true",
            "ssl_verify_identity": "true"
        } if db_host and "tidbcloud.com" in db_host else {}
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
        pool_recycle=300
    )



@st.cache_data(ttl=300)
def load_table(table_name):

    with engine.connect() as connection:
        return pd.read_sql(
            text(f"SELECT * FROM `{table_name}`"),
            connection
        )


def find_column(data, possible_names):

    for name in possible_names:
        for column in data.columns:
            if column.lower() == name.lower():
                return column

    return None


try:

    engine = get_engine()

    table_names = [
        "customers",
        "transactions",
        "usage_logs",
        "support_tickets",
        "products",
        "subscriptions"
    ]

    data = {
        table: load_table(table)
        for table in table_names
    }

except Exception as error:

    st.error("Unable to connect to the InsightAI database.")
    st.code(str(error))
    st.stop()


# ==================================================
# 4. DATA TABLES
# ==================================================

customers = data["customers"]
transactions = data["transactions"]
usage = data["usage_logs"]
support = data["support_tickets"]
products = data["products"]
subscriptions = data["subscriptions"]


# ==================================================
# 4A. AI BUSINESS DATA CONTEXT
# ==================================================


# ==================================================
# 4A. AI BUSINESS DATA CONTEXT
# ==================================================

def build_data_context(question=None):

    lines = []

    question_text = (question or "").lower()

    full_report_keywords = [
    "full analysis",
    "complete analysis",
    "complete report",
    "full report",
    "overall business analysis",
    "full business analysis",
    "detailed business analysis",
    "business analysis report"
    ]

    if any(word in question_text for word in full_report_keywords):
        selected_tables = [
            "CUSTOMERS",
            "TRANSACTIONS",
            "USAGE LOGS",
            "SUPPORT TICKETS",
            "PRODUCTS",
            "SUBSCRIPTIONS"
        ]

    elif any(word in question_text for word in ["city", "cities", "gender", "age", "customer", "customers", "demographic"]):
        selected_tables = ["CUSTOMERS"]

    elif any(word in question_text for word in ["payment", "transaction", "failed", "success", "refund"]):
        selected_tables = ["TRANSACTIONS"]

    elif any(word in question_text for word in ["revenue", "currency", "income", "sales"]):
        selected_tables = ["CUSTOMERS", "TRANSACTIONS"]

    elif any(word in question_text for word in ["support", "ticket", "resolution", "satisfaction", "issue"]):
        selected_tables = ["SUPPORT TICKETS"]

    elif any(word in question_text for word in ["feature", "usage", "session", "engagement"]):
        selected_tables = ["USAGE LOGS"]

    elif any(word in question_text for word in ["product", "category", "price"]):
        selected_tables = ["PRODUCTS"]

    elif any(word in question_text for word in ["subscription", "plan", "churn", "cancelled"]):
        selected_tables = ["SUBSCRIPTIONS"]

    else:
        selected_tables = [
            "CUSTOMERS",
            "TRANSACTIONS",
            "USAGE LOGS",
            "SUPPORT TICKETS",
            "PRODUCTS",
            "SUBSCRIPTIONS"
        ]

    table_summaries = [
        ("CUSTOMERS", customers,
         ["gender", "city", "currency"],
         ["age"], ["signup_date"]),

        ("TRANSACTIONS", transactions,
         ["payment_status", "payment_method"],
         ["amount"], ["transaction_date"]),

        ("USAGE LOGS", usage,
         ["feature_used"],
         ["session_minutes"], ["usage_date"]),

        ("SUPPORT TICKETS", support,
         ["issue_type", "priority", "status"],
         ["resolution_hours", "satisfaction_score"],
         ["ticket_date"]),

        ("PRODUCTS", products,
         ["category"],
         ["monthly_price"], []),

        ("SUBSCRIPTIONS", subscriptions,
         ["plan", "status"],
         [], ["start_date"])
    ]

    lines.append("INSIGHTAI BUSINESS DATABASE SUMMARY")
    lines.append("Total database tables: 6")
    lines.append("Analysis is based on actual MySQL data.")
    lines.append("")

    for table_name, df, categories, numeric_columns, date_columns in table_summaries:

        if table_name not in selected_tables:
            continue

        lines.append(f"\n--- {table_name} ---")
        lines.append(f"Total records: {len(df):,}")

        missing = df.isna().sum()
        missing = missing[missing > 0]

        if not missing.empty:
            lines.append("Missing values:")
            for column, count in missing.items():
                lines.append(f"{column}: {count:,}")
        else:
            lines.append("Missing values: None")

        for column in categories:
            if column in df.columns:

                counts = (
                    df[column]
                    .fillna("Unknown")
                    .astype(str)
                    .value_counts()
                    .head(10)
                )

                lines.append(f"\n{column} distribution:")

                for value, count in counts.items():
                    lines.append(f"{value}: {count:,}")

        for column in numeric_columns:
            if column in df.columns:

                values = pd.to_numeric(
                    df[column],
                    errors="coerce"
                ).dropna()

                if not values.empty:
                    lines.append(f"\n{column} statistics:")
                    lines.append(f"Count: {len(values):,}")
                    lines.append(f"Total: {values.sum():,.2f}")
                    lines.append(f"Average: {values.mean():,.2f}")
                    lines.append(f"Minimum: {values.min():,.2f}")
                    lines.append(f"Maximum: {values.max():,.2f}")

        for column in date_columns:
            if column in df.columns:

                dates = pd.to_datetime(
                    df[column],
                    errors="coerce"
                ).dropna()

                if not dates.empty:
                    lines.append(f"\n{column} range:")
                    lines.append(f"Start: {dates.min()}")
                    lines.append(f"End: {dates.max()}")

    # SUCCESSFUL REVENUE BY CURRENCY

    if (
        "TRANSACTIONS" in selected_tables
        and "CUSTOMERS" in selected_tables
        and "customer_id" in transactions.columns
        and "amount" in transactions.columns
        and "payment_status" in transactions.columns
        and "customer_id" in customers.columns
        and "currency" in customers.columns
    ):

        transaction_data = transactions.copy()

        transaction_data["amount"] = pd.to_numeric(
            transaction_data["amount"],
            errors="coerce"
        )

        successful = transaction_data[
            transaction_data["payment_status"]
            .astype("string")
            .str.strip()
            .str.lower()
            .eq("success")
        ]

        revenue_data = successful.merge(
            customers[["customer_id", "currency"]],
            on="customer_id",
            how="left"
        )

        revenue_summary = (
            revenue_data.groupby("currency", dropna=False)["amount"]
            .agg(["count", "sum"])
            .reset_index()
        )

        lines.append("\n--- SUCCESSFUL REVENUE BY CURRENCY ---")

        for _, row in revenue_summary.iterrows():
            lines.append(
                f"Currency: {row['currency']} | "
                f"Transactions: {row['count']:,} | "
                f"Revenue: {row['sum']:,.2f}"
            )

    # SUPPORT PERFORMANCE

    if (
    "SUPPORT TICKETS" in selected_tables
    and "status" in support.columns
    ):

        resolved = (
            support["status"]
            .astype("string")
            .str.strip()
            .str.lower()
            .eq("resolved")
            .sum()
        )

        total_tickets = len(support)

        resolution_rate = (
            resolved / total_tickets * 100
            if total_tickets else 0
        )

        lines.append("\n--- SUPPORT PERFORMANCE ---")
        lines.append(f"Total tickets: {total_tickets:,}")
        lines.append(f"Resolved tickets: {resolved:,}")
        lines.append(f"Resolution rate: {resolution_rate:.2f}%")

    # FEATURE ENGAGEMENT

    if (
         "USAGE LOGS" in selected_tables
        and "feature_used" in usage.columns
        and "session_minutes" in usage.columns
    ):

        feature_data = usage.copy()

        feature_data["session_minutes"] = pd.to_numeric(
            feature_data["session_minutes"],
            errors="coerce"
        )

        feature_summary = (
            feature_data.groupby("feature_used", dropna=False)
            .agg(
                total_sessions=("feature_used", "count"),
                average_session_minutes=("session_minutes", "mean")
            )
            .reset_index()
        )

        lines.append("\n--- FEATURE ENGAGEMENT ---")

        for _, row in feature_summary.iterrows():
            lines.append(
                f"Feature: {row['feature_used']} | "
                f"Sessions: {row['total_sessions']:,} | "
                f"Average session minutes: "
                f"{row['average_session_minutes']:.2f}"
            )

    return "\n".join(lines)


# ==================================================
# 4B. GEMINI RESPONSE CACHE
# ==================================================

@st.cache_data(ttl=3600, show_spinner=False)
def cached_gemini_analysis(question, data_context, cache_version):

    return ask_gemini(
        question,
        data_context
    )

# ==================================================


def create_pdf_report(answer, question):

    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        PageBreak,
        Table,
        TableStyle
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.colors import HexColor
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER
    from datetime import datetime
    from xml.sax.saxutils import escape
    import re

    pdf_buffer = BytesIO()

    def add_page_number(canvas, doc):

        canvas.saveState()

        page_width, page_height = A4

        canvas.setStrokeColor(HexColor("#D9E2EC"))
        canvas.line(50, 40, page_width - 50, 40)

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(HexColor("#666666"))

        canvas.drawString(
            50,
            27,
            "InsightAI | Business Analyst Report"
        )

        canvas.drawRightString(
            page_width - 50,
            27,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=65,
        bottomMargin=55,
        title="InsightAI Business Analyst Report",
        author="InsightAI",
        onPage=add_page_number
    )

    styles = getSampleStyleSheet()

    cover_title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Title"],
        fontSize=30,
        leading=38,
        textColor=HexColor("#1A3A5C"),
        alignment=TA_CENTER,
        spaceAfter=20
    )

    cover_subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontSize=13,
        textColor=HexColor("#007F86"),
        alignment=TA_CENTER,
        spaceAfter=15
    )

    cover_date_style = ParagraphStyle(
        "CoverDate",
        parent=styles["Normal"],
        fontSize=10,
        textColor=HexColor("#666666"),
        alignment=TA_CENTER
    )

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=HexColor("#1A3A5C"),
        fontSize=22,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=HexColor("#007F86"),
        spaceBefore=12,
        spaceAfter=7
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=7
    )

    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=body_style,
        fontName="Helvetica-Bold",
        fontSize=8,
        textColor=HexColor("#FFFFFF"),
        leading=11
    )

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=body_style,
        fontSize=8,
        leading=11,
        spaceAfter=0
    )

    def format_cell(value, bold=False):

        value = escape(value.strip())

        value = re.sub(
            r"\*\*(.*?)\*\*",
            r"<b>\1</b>",
            value
        )

        value = re.sub(
            r"(?<!\*)\*([^*]+)\*(?!\*)",
            r"<i>\1</i>",
            value
        )

        if bold:
            value = f"<b>{value}</b>"

        return value

    def is_table_row(line):

        line = line.strip()

        return (
            line.startswith("|")
            and line.endswith("|")
            and line.count("|") >= 2
        )

    def parse_table_row(line):

        return [
            cell.strip()
            for cell in line.strip().strip("|").split("|")
        ]

    def is_separator_row(line):

        cells = parse_table_row(line)

        return bool(cells) and all(
            re.fullmatch(r":?-{3,}:?", cell.replace(" ", ""))
            for cell in cells
        )

    story = []

    story.append(Spacer(1, 2 * inch))

    story.append(Paragraph(
        "InsightAI",
        cover_title_style
    ))

    story.append(Paragraph(
        "BUSINESS ANALYST REPORT",
        cover_subtitle_style
    ))

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "AI-Powered Business Intelligence",
        cover_subtitle_style
    ))

    story.append(Spacer(1, 30))

    story.append(Paragraph(
        "Generated on: " + datetime.now().strftime("%d %B %Y"),
        cover_date_style
    ))

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "Prepared by InsightAI Analytics Platform",
        cover_date_style
    ))

    story.append(PageBreak())

    story.append(Paragraph(
        "InsightAI Business Analyst Report",
        title_style
    ))

    story.append(Paragraph(
        "AI-Powered Business Intelligence Report",
        body_style
    ))

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "Business Question",
        heading_style
    ))

    story.append(Paragraph(
        escape(question).replace("\n", "<br/>"),
        body_style
    ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "Dataset Overview",
        heading_style
    ))

    kpi_data = [
        ["Business Dataset", "Total Records"],
        ["Customers", "50,000"],
        ["Transactions", "120,000"],
        ["Subscriptions", "65,000"],
        ["Usage Logs", "50,000"],
        ["Support Tickets", "15,000"],
        ["Products", "500"]
    ]

    kpi_table = Table(
        kpi_data,
        colWidths=[250, 180],
        repeatRows=1
    )

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1A3A5C")),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#D9E2EC")),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(kpi_table)
    story.append(Spacer(1, 15))

    lines = answer.splitlines()
    i = 0

    while i < len(lines):

        line = lines[i].strip()

        if not line:
            story.append(Spacer(1, 5))
            i += 1
            continue

        # MARKDOWN TABLE DETECTION
        if (
            is_table_row(line)
            and i + 1 < len(lines)
            and is_table_row(lines[i + 1])
            and is_separator_row(lines[i + 1])
        ):

            header = parse_table_row(line)
            table_rows = [header]

            i += 2

            while i < len(lines) and is_table_row(lines[i].strip()):

                row = parse_table_row(lines[i].strip())

                if not is_separator_row(lines[i].strip()):
                    table_rows.append(row)

                i += 1

            column_count = len(header)

            formatted_data = []

            for row_index, row in enumerate(table_rows):

                row = row[:column_count]

                while len(row) < column_count:
                    row.append("")

                formatted_row = []

                for cell in row:

                    if row_index == 0:
                        formatted_row.append(
                            Paragraph(
                                format_cell(cell),
                                table_header_style
                            )
                        )

                    else:
                        formatted_row.append(
                            Paragraph(
                                format_cell(cell),
                                table_cell_style
                            )
                        )

                formatted_data.append(formatted_row)

            available_width = A4[0] - 100
            column_width = available_width / column_count

            pdf_table = Table(
                formatted_data,
                colWidths=[column_width] * column_count,
                repeatRows=1,
                hAlign="LEFT"
            )

            table_style = [
                ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1A3A5C")),
                ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
                ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#D9E2EC")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
            ]

            for row_index in range(1, len(formatted_data)):

                if row_index % 2 == 0:
                    table_style.append(
                        (
                            "BACKGROUND",
                            (0, row_index),
                            (-1, row_index),
                            HexColor("#F2F6FA")
                        )
                    )

                first_cell = table_rows[row_index][0].strip().lower()

                if first_cell == "total" or first_cell.startswith("total "):

                    table_style.append(
                        (
                            "FONTNAME",
                            (0, row_index),
                            (-1, row_index),
                            "Helvetica-Bold"
                        )
                    )

                    table_style.append(
                        (
                            "BACKGROUND",
                            (0, row_index),
                            (-1, row_index),
                            HexColor("#DCE8F2")
                        )
                    )

            pdf_table.setStyle(TableStyle(table_style))

            story.append(pdf_table)
            story.append(Spacer(1, 12))

            continue

        # HEADINGS
        if line.startswith("### "):

            story.append(Paragraph(
                escape(line[4:]),
                heading_style
            ))

        elif line.startswith("## "):

            story.append(Paragraph(
                escape(line[3:]),
                heading_style
            ))

        elif line.startswith("# "):

            story.append(Paragraph(
                escape(line[2:]),
                heading_style
            ))

        else:

            line = escape(line)

            line = re.sub(
                r"\*\*(.*?)\*\*",
                r"<b>\1</b>",
                line
            )

            line = re.sub(
                r"(?<!\*)\*([^*]+)\*(?!\*)",
                r"<i>\1</i>",
                line
            )

            line = re.sub(
                r"(?<!\*)\* ",
                "&#8226; ",
                line
            )

            story.append(Paragraph(
                line,
                body_style
            ))

        i += 1

    while story and isinstance(story[-1], PageBreak):
        story.pop()

    document.build(story)

    pdf_buffer.seek(0)

    return pdf_buffer


# ==================================================
# 5. CHART DESIGN FUNCTION
# ==================================================

def style_chart(fig, height=340):

    fig.update_layout(
        template="plotly_dark"
    )

    return fig

# ==================================================
# 5. CHART DESIGN FUNCTION
# ==================================================

def style_chart(fig, height=340):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111C2E",
        plot_bgcolor="#111C2E",
        font=dict(
            family="Inter",
            color="#DCE5F1",
            size=12
        ),
        title=dict(
            font=dict(
                color="#F1F5F9",
                size=16
            )
        ),
        margin=dict(l=25, r=25, t=55, b=35),
        height=height,
        hoverlabel=dict(
            bgcolor="#1A2A40",
            bordercolor="#579BFF",
            font=dict(color="#FFFFFF")
        ),
        xaxis=dict(
            gridcolor="#26364D",
            linecolor="#26364D",
            zerolinecolor="#26364D"
        ),
        yaxis=dict(
            gridcolor="#26364D",
            linecolor="#26364D",
            zerolinecolor="#26364D"
        ),
        legend=dict(
            font=dict(color="#DCE5F1")
        )
    )

    return fig


# ==================================================
# 6. TABLE DESIGN FUNCTION
# ==================================================


def search_table(df, query):
    """Case-insensitive literal search across every column."""
    if df is None or df.empty:
        return df.copy() if df is not None else pd.DataFrame()

    query = str(query or "").strip()
    if not query:
        return df.copy()

    searchable = df.astype("string").fillna("")
    mask = searchable.apply(
        lambda column: column.str.contains(
            query, case=False, regex=False, na=False
        )
    ).any(axis=1)
    return df.loc[mask].copy()


def show_table(df, query="", height=350):
    """Render a table and highlight cells containing the search term."""
    if df is None or df.empty:
        st.info("No matching records found. Try another keyword or clear the search.")
        return

    display_df = df.copy()
    if query and str(query).strip():
        term = str(query).strip().casefold()

        def highlight_match(value):
            if term in str(value).casefold():
                return "background-color: #25466A; color: #FFFFFF; font-weight: 700;"
            return ""

        styled_df = display_df.style.map(highlight_match)
        st.dataframe(styled_df, width="stretch", hide_index=True, height=height)
    else:
        st.dataframe(display_df, width="stretch", hide_index=True, height=height)


# ==================================================
# 7. SIDEBAR
# ==================================================

st.sidebar.markdown("""
<div style="padding:12px 5px 20px 5px;">
    <div style="font-size:27px;font-weight:800;color:#FFFFFF;">
        ◈ Insight<span style="color:#579BFF;">AI</span>
    </div>
    <div style="font-size:10px;color:#91A0B5;
                letter-spacing:2px;margin-top:5px;">
        BUSINESS INTELLIGENCE
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

st.sidebar.markdown(
    "<div style='color:#71839D;font-size:10px;"
    "font-weight:700;letter-spacing:1.5px;'>MAIN MENU</div>",
    unsafe_allow_html=True
)

pages = {
    "📊  Overview": "Overview",
    "📈  Feature Analytics": "Feature Analytics",
    "👥  Customer Analytics": "Customer Analytics",
    "🎧  Support Analytics": "Support Analytics",
    "📦  Products & Subscriptions": "Products & Subscriptions",
    "✦  AI Business Analyst": "AI Business Analyst"
}

selected = st.sidebar.radio(
    "Navigation",
    list(pages.keys()),
    label_visibility="collapsed"
)

page = pages[selected]

# Clear the page-level search whenever the user navigates to another section.
_previous_page = st.session_state.get("_insightai_active_page")
if _previous_page != page:
    st.session_state["global_search"] = ""
    st.session_state["_insightai_active_page"] = page

    components.html(
        """
        <script>
        window.parent.document
            .querySelector('[data-testid="stAppViewContainer"]')
            ?.scrollTo({top: 0, behavior: 'instant'});
        </script>
        """,
        height=0
    )

st.sidebar.divider()

st.sidebar.markdown("""
<div style="background:#112B29;border:1px solid #17665D;
            padding:13px;border-radius:11px;">
    <div style="color:#2DD4BF;font-weight:700;font-size:12px;">
        ● SYSTEM ONLINE
    </div>
    <div style="color:#A7B5C8;font-size:11px;margin-top:5px;">
        MySQL Database Connected
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="color:#64748B;font-size:11px;
            padding-top:25px;line-height:1.8;">
    INSIGHTAI VERSION 1.0<br>
    BUSINESS ANALYTICS PLATFORM
</div>
""", unsafe_allow_html=True)


# ==================================================
# 8. HEADER, PAGE SEARCH AND TOP RESULTS
# ==================================================

header_col, search_col = st.columns([2.25, 1], vertical_alignment="center")

with header_col:
    st.markdown('<div class="insight-eyebrow">Business Intelligence Platform</div>', unsafe_allow_html=True)
    st.markdown(f"<h1 style='margin:5px 0 0 0'>{page}</h1>", unsafe_allow_html=True)
    st.markdown('<div class="insight-subtitle">Monitor performance. Discover insights. Make smarter decisions.</div>', unsafe_allow_html=True)

with search_col:
    search_query = st.text_input(
        "Search current page",
        placeholder="Search records, IDs, status, city...",
        label_visibility="collapsed",
        key="global_search"
    )
    st.caption("Search is limited to the selected section and resets when you navigate.")

st.divider()

# Prepare the same datasets that each page exposes in its record tables.
overview_search_summary = pd.DataFrame({
    "Table": table_names,
    "Total Records": [len(data[table]) for table in table_names]
})

search_sources = {
    "Overview": {"Database Records": overview_search_summary},
    "Feature Analytics": {"Feature Usage Records": usage},
    "Customer Analytics": {"Customer Records": customers},
    "Support Analytics": {"Support Ticket Records": support},
    "Products & Subscriptions": {
        "Products": products,
        "Subscriptions": subscriptions
    }
}

if search_query.strip():
    page_sources = search_sources.get(page, {})
    matched_sources = {
        label: search_table(frame, search_query)
        for label, frame in page_sources.items()
    }
    total_matches = sum(len(frame) for frame in matched_sources.values())

    count_col, clear_col = st.columns([4, 1], vertical_alignment="center")
    with count_col:
        st.markdown('<div class="insight-count">Search results</div>', unsafe_allow_html=True)
        st.markdown(
            f"**{total_matches:,} matching records** for `{search_query.strip()}`",
            help="Results are searched across all columns in the current section."
        )
    with clear_col:
        st.button(
            "Clear search",
            key="clear_global_search",
            width="stretch",
            on_click=lambda: st.session_state.__setitem__("global_search", "")
        )

    if not matched_sources:
        st.info("Search is not available in this section because it contains a report rather than a record table.")
    elif total_matches == 0:
        st.warning("No matching records found on this page. Try a different keyword.")
    else:
        for result_title, result_frame in matched_sources.items():
            if not result_frame.empty:
                st.markdown(f'<div class="insight-panel-title">{result_title} · {len(result_frame):,} matches</div>', unsafe_allow_html=True)
                show_table(result_frame.head(100), query=search_query, height=260)
        st.caption("Showing up to 100 matching rows per table. Matching cells are highlighted.")
    st.divider()


# ==================================================
# 9. OVERVIEW PAGE
# ==================================================

if page == "Overview":

    st.subheader("Business Performance")

    customer_id = find_column(customers, ["customer_id"])
    transaction_id = find_column(transactions, ["transaction_id"])
    status_col = find_column(transactions, ["payment_status"])

    successful = transactions.copy()

    if status_col:
        successful = successful[
            successful[status_col].astype(str).str.lower() == "success"
        ]

    total_customers = (
        customers[customer_id].nunique()
        if customer_id else len(customers)
    )

    total_transactions = (
        successful[transaction_id].nunique()
        if transaction_id else len(successful)
    )

    total_sessions = len(usage)
    total_tickets = len(support)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("TOTAL CUSTOMERS", f"{total_customers:,}")
    c2.metric("SUCCESSFUL TRANSACTIONS", f"{total_transactions:,}")
    c3.metric("FEATURE SESSIONS", f"{total_sessions:,}")
    c4.metric("SUPPORT TICKETS", f"{total_tickets:,}")

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Revenue by Currency")

        amount_col = find_column(transactions, ["amount"])
        currency_col = find_column(customers, ["currency"])
        customer_key = find_column(customers, ["customer_id"])
        transaction_customer = find_column(
            transactions, ["customer_id"]
        )

        if all([
            amount_col,
            currency_col,
            customer_key,
            transaction_customer
        ]):

            revenue_data = successful.merge(
                customers[[customer_key, currency_col]],
                left_on=transaction_customer,
                right_on=customer_key,
                how="left"
            )

            revenue_data[amount_col] = pd.to_numeric(
                revenue_data[amount_col],
                errors="coerce"
            )

            revenue_summary = (
                revenue_data.groupby(currency_col)[amount_col]
                .sum()
                .reset_index()
            )

            fig = px.bar(
                revenue_summary,
                x=currency_col,
                y=amount_col,
                color=currency_col,
                color_discrete_sequence=[
                    "#579BFF", "#2DD4BF",
                    "#A78BFA", "#F59E0B"
                ],
                title="Successful Revenue Distribution"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

        else:
            st.info("Revenue columns could not be identified.")

    with right:

        st.subheader("Support Status")

        ticket_status = find_column(support, ["status"])

        if ticket_status:

            status_data = (
                support[ticket_status]
                .value_counts()
                .reset_index()
            )

            status_data.columns = ["Status", "Tickets"]

            fig = px.pie(
                status_data,
                names="Status",
                values="Tickets",
                hole=0.65,
                color_discrete_sequence=[
                    "#2DD4BF", "#579BFF", "#F59E0B"
                ],
                title="Support Ticket Distribution"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

    st.divider()

    st.subheader("Database Records")

    show_table(
        search_table(overview_search_summary, search_query),
        query=search_query
    )


# ==================================================
# 10. FEATURE ANALYTICS
# ==================================================

elif page == "Feature Analytics":

    st.subheader("Feature Engagement Analysis")

    feature_col = find_column(usage, ["feature_used"])
    usage_id = find_column(usage, ["usage_id"])
    user_col = find_column(usage, ["customer_id"])
    session_col = find_column(usage, ["session_minutes"])

    if feature_col:

        feature_summary = usage.groupby(feature_col).agg(
            Total_Sessions=(
                usage_id if usage_id else feature_col,
                "count"
            ),
            Unique_Customers=(
                user_col if user_col else feature_col,
                "nunique"
            )
        ).reset_index()

        left, right = st.columns(2)

        with left:

            fig = px.bar(
                feature_summary,
                x=feature_col,
                y="Total_Sessions",
                color=feature_col,
                title="Total Sessions by Feature",
                color_discrete_sequence=[
                    "#579BFF", "#2DD4BF",
                    "#A78BFA", "#F59E0B"
                ]
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

        with right:

            fig = px.bar(
                feature_summary,
                x=feature_col,
                y="Unique_Customers",
                color=feature_col,
                title="Unique Customers by Feature"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

        if session_col:

            usage_copy = usage.copy()

            usage_copy[session_col] = pd.to_numeric(
                usage_copy[session_col],
                errors="coerce"
            )

            avg_session = (
                usage_copy.groupby(feature_col)[session_col]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                avg_session,
                x=feature_col,
                y=session_col,
                color=feature_col,
                title="Average Session Duration"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

        st.subheader("Feature Performance Table")

        show_table(search_table(feature_summary, search_query), query=search_query)

    else:
        st.warning("Feature column not found.")


# ==================================================
# 11. CUSTOMER ANALYTICS
# ==================================================

elif page == "Customer Analytics":

    st.subheader("Customer Overview")

    age_col = find_column(customers, ["age"])
    city_col = find_column(customers, ["city"])
    currency_col = find_column(customers, ["currency"])

    c1, c2, c3 = st.columns(3)

    c1.metric("TOTAL CUSTOMERS", f"{len(customers):,}")

    if city_col:
        c2.metric(
            "TOTAL CITIES",
            customers[city_col].nunique()
        )

    if currency_col:
        c3.metric(
            "CURRENCY CATEGORIES",
            customers[currency_col].nunique()
        )

    left, right = st.columns(2)

    with left:

        if city_col:

            city_data = (
                customers[city_col]
                .fillna("Unknown")
                .value_counts()
                .head(10)
                .reset_index()
            )

            city_data.columns = ["City", "Customers"]

            fig = px.bar(
                city_data,
                x="City",
                y="Customers",
                color="Customers",
                title="Top 10 Customer Cities",
                color_continuous_scale=[
                    "#163B64", "#579BFF"
                ]
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

    with right:

        if age_col:

            age_data = customers.copy()

            age_data[age_col] = pd.to_numeric(
                age_data[age_col],
                errors="coerce"
            )

            fig = px.histogram(
                age_data,
                x=age_col,
                nbins=20,
                title="Customer Age Distribution",
                color_discrete_sequence=["#2DD4BF"]
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

    st.subheader("Customer Records")

    show_table(search_table(customers, search_query), query=search_query)


# ==================================================
# 12. SUPPORT ANALYTICS
# ==================================================

elif page == "Support Analytics":

    st.subheader("Customer Support Performance")

    status_col = find_column(support, ["status"])
    resolution_col = find_column(
        support, ["resolution_hours"]
    )
    satisfaction_col = find_column(
        support, ["satisfaction_score"]
    )
    issue_col = find_column(support, ["issue_type"])
    priority_col = find_column(support, ["priority"])

    resolved = 0

    if status_col:
        resolved = support[status_col].astype(str).str.lower().eq(
            "resolved"
        ).sum()

    resolution_rate = (
        resolved / len(support) * 100
        if len(support) else 0
    )

    avg_resolution = (
        pd.to_numeric(
            support[resolution_col], errors="coerce"
        ).mean()
        if resolution_col else None
    )

    avg_satisfaction = (
        pd.to_numeric(
            support[satisfaction_col], errors="coerce"
        ).mean()
        if satisfaction_col else None
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("TOTAL TICKETS", f"{len(support):,}")
    c2.metric("RESOLVED TICKETS", f"{resolved:,}")
    c3.metric("RESOLUTION RATE", f"{resolution_rate:.2f}%")
    c4.metric(
        "AVG SATISFACTION",
        f"{avg_satisfaction:.2f}/5"
        if avg_satisfaction is not None else "N/A"
    )

    left, right = st.columns(2)

    with left:

        if status_col:

            status_data = support[status_col].value_counts().reset_index()
            status_data.columns = ["Status", "Tickets"]

            fig = px.bar(
                status_data,
                x="Status",
                y="Tickets",
                color="Status",
                title="Tickets by Status"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

    with right:

        if issue_col:

            issue_data = support[issue_col].value_counts().reset_index()
            issue_data.columns = ["Issue", "Tickets"]

            fig = px.pie(
                issue_data,
                names="Issue",
                values="Tickets",
                hole=0.6,
                title="Support Issue Categories"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

    if priority_col:

        priority_data = support[priority_col].value_counts().reset_index()
        priority_data.columns = ["Priority", "Tickets"]

        fig = px.bar(
            priority_data,
            x="Priority",
            y="Tickets",
            color="Priority",
            title="Tickets by Priority"
        )

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )

    st.subheader("Support Ticket Records")

    show_table(search_table(support, search_query), query=search_query)


# ==================================================
# 13. PRODUCTS & SUBSCRIPTIONS
# ==================================================

elif page == "Products & Subscriptions":

    st.subheader("Product and Subscription Overview")

    c1, c2 = st.columns(2)

    c1.metric("TOTAL PRODUCTS", f"{len(products):,}")
    c2.metric("TOTAL SUBSCRIPTIONS", f"{len(subscriptions):,}")

    left, right = st.columns(2)

    with left:

        st.subheader("Products")

        show_table(
            search_table(products, search_query).head(100),
            query=search_query
        )

    with right:

        st.subheader("Subscriptions")

        show_table(
            search_table(subscriptions, search_query).head(100),
            query=search_query
        )


# ==================================================
# 14. AI BUSINESS ANALYST
# ==================================================


elif page == "AI Business Analyst":

    st.subheader("AI-Powered Business Intelligence")

    with st.expander("Database Schema Check"):

        for table_name, df in data.items():

            st.write(f"Table: {table_name}")
            st.write(f"Total Records: {len(df):,}")
            st.write("Columns:", df.columns.tolist())
            st.divider()

    st.markdown("### Ask Your AI Business Analyst")


    st.caption("InsightAI automatically selects relevant data based on your question.")

    question = st.text_area(
        "Enter your business question",
        placeholder="Example: What are the major business insights?",
        height=100
    )

    if st.button("Generate AI Analysis", type="primary"):

        if question.strip():

            with st.spinner("Gemini is analyzing your question..."):

                try:

                    
                    data_context = build_data_context(question)

                    with st.expander("View Actual Business Data Context"):
                        st.code(data_context)

                    answer = cached_gemini_analysis(
                        question,
                        data_context,
                        "prompt_v3"
                    )

                    st.markdown("### AI Analysis")

                    st.markdown(answer)

                    pdf_buffer = create_pdf_report(
                        answer,
                        question
                    )

                    st.download_button(
                        label="Download AI Analysis as PDF",
                        data=pdf_buffer.getvalue(),
                        file_name="InsightAI_Business_Analyst_Report.pdf",
                        mime="application/pdf"
                    )

                except Exception as e:

                    st.error(f"Gemini Error: {e}")

        else:

            st.warning("Please enter a business question.")

    st.divider()

    st.markdown("### Business Analyst Report")

    report_path = (
        BASE_DIR / "Reports" /
        "InsightAI_Business_Analyst_Report.md"
    )

    if report_path.exists():

        report_text = report_path.read_text(
            encoding="utf-8"
        )

        with st.container(border=True):
            st.markdown(report_text)

    else:

        st.warning("AI Business Analyst report not found.")



# ==================================================
# 15. FOOTER
# ==================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:15px;
            color:#8293AA;font-size:11px;">
    ◈ INSIGHTAI &nbsp; | &nbsp;
    BUSINESS INTELLIGENCE PLATFORM &nbsp; | &nbsp; 2026
</div>
""", unsafe_allow_html=True)
