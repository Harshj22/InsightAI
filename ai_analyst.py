
import os
import time
import random
from pathlib import Path

from dotenv import load_dotenv
from google import genai


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def ask_gemini(question, data_context):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. Please check your .env file."
        )

    if not question or not question.strip():
        raise ValueError("Please enter a business question.")

    client = genai.Client(api_key=api_key)

    question_lower = question.lower()

    full_report_phrases = [
        "full analysis",
        "complete analysis",
        "complete report",
        "full report",
        "overall business analysis",
        "full business analysis",
        "detailed business analysis",
        "business analysis report",
        "comprehensive analysis",
        "overall analysis"
    ]

    is_full_report = any(
        phrase in question_lower
        for phrase in full_report_phrases
    )

    if is_full_report:
        response_instructions = """
FULL BUSINESS REPORT MODE:

The user has explicitly requested a complete business analysis.

Generate a comprehensive report using all relevant information
available in the supplied business data.

Include:
1. Executive Summary
2. Customer Analysis
3. Transaction and Revenue Analysis
4. Subscription Analysis
5. Product Analysis
6. Feature Usage Analysis
7. Customer Support Analysis
8. Key Business Findings
9. Business Risks and Opportunities
10. Actionable Recommendations

Use relevant numerical figures, percentages and tables.
Discuss only findings supported by the supplied data.
If a section has insufficient data, clearly mention that.
Do not refuse the report.
"""

    else:
        response_instructions = """
TARGETED QUESTION MODE:

Answer only the specific question asked by the user.

1. Keep the answer short and relevant.
2. Use a maximum of 3-5 bullet points for simple questions.
3. Use a Markdown table for category-wise numerical distributions.
4. Include counts and percentages wherever available.
5. Explain the meaning of important figures.
6. Do not discuss unrelated business areas.
7. Never invent figures or conclusions.
"""

    prompt = f"""
You are a professional Senior Data Analyst and Business Analyst.

Your task is to analyze business data accurately.

IMPORTANT:
Follow the response mode instructions below.
The supplied business data is your only source of facts.
Do not refuse a valid analytical request merely because it asks
for a complete report.

{response_instructions}

DATA ACCURACY RULES:

- Use only the supplied business data.
- Never combine USD, INR, and EUR amounts.
- Exclude failed and refunded transactions from successful revenue.
- Do not treat cancelled subscriptions as confirmed customer churn.
- Do not assume session duration proves customer satisfaction.
- Clearly identify missing or unavailable information.
- Do not fabricate metrics, percentages or recommendations.

TABLE FORMATTING RULES:

- Use meaningful column headings.
- Include count and percentage wherever applicable.
- Include a total row wherever applicable.
- Keep tables limited to relevant information.

BUSINESS DATA:
{data_context}

USER QUESTION:
{question}

Generate the answer according to the selected response mode.
"""

    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            if not response.text:
                raise RuntimeError("Gemini returned an empty response.")

            return response.text

        except Exception as e:

            error_message = str(e)

            if "503" not in error_message and "UNAVAILABLE" not in error_message:
                raise

            if attempt == 2:
                raise RuntimeError(
                    "Gemini service is still unavailable after 3 attempts. "
                    "Please try again later."
                ) from e

            wait_time = (2 ** (attempt + 1)) + random.uniform(0, 1)

            time.sleep(wait_time)
