import os
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_mistralai import ChatMistralAI

if os.path.exists(".env"):
    load_dotenv(".env")
elif os.path.exists("../.env"):
    load_dotenv("../.env")

class DisputeAnalystAgent:
    def __init__(self):
        self.llm = ChatMistralAI(model="mistral-medium-latest", temperature=0.0)

    def extract_claim_entities(self, claim_text: str, claimed_merchant: str) -> str:
        system_prompt = """You are an elite NLP Data Extraction Analyst specialized in transaction compliance tracking frameworks.
Your job is to read an emotional consumer billing grievance text and synthesize it into a clean, structured facts database.

You MUST systematically isolate the following operational entities:
1. Target Merchant Brand Token Identifier (Strictly default to the Claimed Merchant Name provided below unless text explicitly declares an entirely separate parent company)
2. Exact Purchase Transaction Date Value
3. Actual Delivery Date (Extract if mentioned in the text)
4. Customer Notification Date to Merchant (Extract support ticket/contact dates if mentioned)
5. Dispute Filing Date (Extract if stated when they are submitting this claim)
6. Disputed Dollar Value / Transaction Amount
7. Core Claim Categorization Vector (e.g., Non-Delivery, Damaged Goods, Unauthorized Billing Fraud, Incorrect Amount)

CRITICAL RENDERING CONSTRAINTS:
- NEVER output backticks (`) anywhere around dates, amounts, values, or strings.
- Format all section tags cleanly using simple markdown text outlines. Do not add narrative fluff."""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", "Claimed Merchant Name: {claimed_merchant}\n\nExtract tracking records from this cardmember dispute text block:\n\n{text}")
        ])

        chain = prompt | self.llm
        response = chain.invoke({"text": claim_text, "claimed_merchant": claimed_merchant})
        return response.content