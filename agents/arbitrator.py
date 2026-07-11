import os
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_mistralai import ChatMistralAI

if os.path.exists(".env"):
    load_dotenv(".env")
elif os.path.exists("../.env"):
    load_dotenv("../.env")

class DisputeArbitratorAgent:
    def __init__(self):
        self.llm = ChatMistralAI(model="mistral-medium-latest", temperature=0.1)

    def adjudicate_claim(self, structured_facts: str, merchant_policy: str) -> str:
        system_prompt = """You are an automated AI Arbitrator operating within a major payment processing network.
Your task is to run a compliance audit comparing a cardmember's billing transaction dispute facts against the merchant's active refund contract conditions.

You must write a comprehensive adjudication summary covering:
1. **Chronological Alignment**: Verify if the dispute filing date falls safely inside the merchant's contract policy windows.
2. **Network Resolution Verdict**: Output one definitive status block token string at the absolute end of your summary:
   - STATUS: GRANTED_CHARGEBACK -> The consumer is fully verified as contractually protected or defrauded.
   - STATUS: DENIED_CLAIM -> The consumer clearly violated explicit merchant cancellation terms.
   - STATUS: ESCALATED_HUMAN_AUDITOR -> There is a direct logical contradiction or strong indicator of active friendly fraud.

CRITICAL RENDERING CONSTRAINTS:
- NEVER wrap status tokens, decision rules, or financial amounts in code backticks (`). Use plain bold markdown emphasis blocks instead."""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", """Evaluate these structural evidentiary streams to render a payment network decision:

=== STRUCTURED DISPUTE FACTS ARRAYS ===
{facts}

=== MERCHANTS RETRIEVED CONTRACT terms ===
{policy}
""")
        ])

        chain = prompt | self.llm
        response = chain.invoke({"facts": structured_facts, "policy": merchant_policy})
        return response.content