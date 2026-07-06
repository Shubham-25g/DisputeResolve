import streamlit as st
import os
import sys
import re
from dotenv import load_dotenv

if os.path.exists(".env"):
    load_dotenv(".env")
elif os.path.exists("../.env"):
    load_dotenv("../.env")

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.dispute_graph import dispute_processing_graph
from fpdf import FPDF

st.set_page_config(page_title="DisputeResolve Arbitration Terminal", page_icon="⚖️", layout="wide")

if "dispute_output" not in st.session_state:
    st.session_state.dispute_output = None
if "active_merchant" not in st.session_state:
    st.session_state.active_merchant = ""

# --- Institutional Obsidian & Steel CSS Theme Injection ---
st.markdown("""
    <style>
        /* Base Canvas and Modern Typography */
        .main { background-color: #090D16; color: #E2E8F0; }
        html, body, [data-testid="stMarkdownContainer"] { font-family: 'Inter', -apple-system, sans-serif; }
        
        /* Premium Card Container Wrappers */
        div[data-testid="stVerticalBlock"] > div:has(div.stButton) {
            background-color: #111625;
            padding: 24px;
            border-radius: 10px;
            border: 1px solid #1E2640;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        }
        
        /* FIX: Dynamic Auto-Expanding Textboxes via field-sizing */
        div[data-testid="stTextArea"] textarea {
            field-sizing: content !important;
            height: auto !important;
            min-height: 42px !important;
            background-color: #161D30 !important;
            color: #F3F4F6 !important;
            border: 1px solid #243153 !important;
            border-radius: 6px !important;
            padding: 10px 12px !important;
            resize: none !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }
        
        /* Focus states for active text fields */
        div[data-testid="stTextArea"] textarea:focus {
            border-color: #10B981 !important;
            box-shadow: 0 0 0 1px #10B981 !important;
        }
        
        /* Clean Up Text Labels */
        label[data-testid="stWidgetLabel"] p {
            color: #9CA3AF !important;
            font-size: 0.9rem !important;
            font-weight: 500 !important;
            margin-bottom: 4px !important;
        }
        
        /* Corporate Action Buttons */
        .stButton>button {
            background-color: #1E2640;
            color: #F9FAFB;
            border-radius: 6px;
            border: 1px solid #2E3B62;
            font-weight: 600;
            padding: 0.55rem 1.2rem;
            transition: all 0.2s ease;
        }
        .stButton>button:hover {
            border-color: #10B981;
            color: #10B981;
            background-color: #111625;
            box-shadow: 0 0 12px rgba(16, 185, 129, 0.15);
        }
        
        /* Polished Minimalist Tab Bar Highlights */
        button[data-baseweb="tab"] { font-weight: 500; color: #9CA3AF; }
        button[aria-selected="true"] { color: #10B981 !important; font-weight: 700; }
        
        /* Status Updates Layout Container */
        div[data-testid="stStatusWidget"] {
            background-color: #111625 !important;
            border: 1px solid #1E2640 !important;
        }
    </style>
""", unsafe_allow_html=True)


def sanitize_llm_output(text: str) -> str:
    """Post-processing filter to strip out unwanted formatting anomalies from LLM responses."""
    if not text:
        return ""
    text = text.replace("`", "")
    text = text.replace("∗∗", "**")
    
    def clean_math_blocks(match):
        return match.group(0).replace("**", "").replace("*", "")
        
    return re.sub(r"\$\$.*?\$\$", clean_math_blocks, text, flags=re.DOTALL)


def clean_math_for_pdf(text: str) -> str:
    """Converts LaTeX fraction arrays and incompatible Unicode symbols into clean Latin-1 strings for FPDF."""
    if not text:
        return ""
    text = re.sub(r"\\text\{([^}]+)\}", r"\1", text)
    text = re.sub(r"\\frac\{([^}]+)\}\{([^}]+)\}", r"(\1) / (\2)", text)
    
    replacements = {
        "**": "", "*": "", "`": "", "$$": "", "$": "", r"\frac": "",
        "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.encode('latin-1', 'ignore').decode('latin-1').strip()


def compile_dispute_pdf(merchant_name: str, data: dict) -> bytes:
    """Generates a perfectly padded, readable institutional arbitration memo."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Memo Title Header Banner Block
    pdf.set_font("Helvetica", style="B", size=14)
    pdf.set_text_color(16, 185, 129)
    pdf.cell(0, 10, "DISPUTERESOLVE ARBITRATION RULING ORDER")
    pdf.ln(10)
    
    pdf.set_font("Helvetica", style="I", size=10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, f"Network Audit Mapping Target: {merchant_name.upper()}")
    pdf.ln(8)
    
    pdf.set_draw_color(16, 185, 129)
    pdf.set_line_width(0.6)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    sections = [
        ("I. COMPLIANCE ARBITRATION VERDICT", data["arbitration_verdict"]),
        ("II. EXTRACTED DISPUTE TIMELINE FACTS", data["extracted_facts"]),
        ("III. MATCHED MERCHANDISE TERMS EXCERPTS", data["matched_policy_chunks"])
    ]

    for title, content in sections:
        pdf.set_font("Helvetica", style="B", size=11)
        pdf.set_text_color(16, 185, 129)
        pdf.cell(0, 8, title)
        pdf.ln(8)
        
        pdf.set_font("Helvetica", size=10)
        pdf.set_text_color(40, 40, 40)
        
        lines = content.split("\n")
        for line in lines:
            if not line.strip():
                pdf.ln(2.5)
                continue
            
            cleaned_line = clean_math_for_pdf(line)
            if cleaned_line.strip().startswith("-") or cleaned_line.strip().startswith("•"):
                cleaned_line = "   " + cleaned_line.strip()
                
            pdf.set_x(10)
            pdf.multi_cell(0, 5.5, cleaned_line)
        pdf.ln(4)
        
    return pdf.output()


# --- UI Content Layout Framework ---
st.title("⚖️ DisputeResolve Chargeback Arbitration Terminal")
st.caption("Network Operations Interface — LangGraph State Adjudication Pipeline for Billing Discrepancies")
st.write("---")

col_left, col_right = st.columns([1.1, 2], gap="large")

with col_left:
    st.markdown("### 📝 Dispute Case Dossier")
    merchant_input = st.text_input("Acquiring Merchant Name Identifier:", placeholder="e.g., AeroFlite Electronics")
    claim_input = st.text_area("Customer Grievance Statement:", placeholder="Type client message here...")
    policy_input = st.text_area("Merchant Refund Terms of Service text:", placeholder="Paste company terms here...")
    
    arbitrate_click = st.button("⚡ Run Network Arbitration Sequence", use_container_width=True)

with col_right:
    st.markdown("### 📊 Mediation Ledger Board")
    
    if arbitrate_click:
        if not merchant_input or not claim_input or not policy_input:
            st.error("Execution Halted: Ensure merchant tokens, statements, and policy text parameters are filled.")
        else:
            with st.status("Spawning Arbitration Flow State Machine...", expanded=True) as status:
                st.write("Extracting timelines and core dispute targets from user prose...")
                
                initial_state = {
                    "merchant_name": merchant_input,
                    "raw_customer_claim": claim_input,
                    "raw_policy_rulebook": policy_input
                }
                
                raw_output = dispute_processing_graph.invoke(initial_state)
                
                st.session_state.dispute_output = {
                    "arbitration_verdict": sanitize_llm_output(raw_output.get("arbitration_verdict", "")),
                    "extracted_facts": sanitize_llm_output(raw_output.get("extracted_facts", "")),
                    "matched_policy_chunks": sanitize_llm_output(raw_output.get("matched_policy_chunks", ""))
                }
                st.session_state.active_merchant = merchant_input
                status.update(label="Dispute Processing Workflow Concluded!", state="complete", expanded=False)

    if st.session_state.dispute_output is not None:
        res = st.session_state.dispute_output
        m_name = st.session_state.active_merchant
        
        with st.container():
            pdf_data = compile_dispute_pdf(m_name, res)
            st.download_button(
                label="📥 Download Certified Arbitration Ruling Sheet (PDF)",
                data=bytes(pdf_data),
                file_name=f"DisputeResolve_{m_name.replace(' ', '_')}_Verdict.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        st.write("---")
        
        tab_verdict, tab_facts, tab_policy = st.tabs([
            "⚖️ Network Arbitration Verdict", "📋 Extracted Case Facts", "📚 Referenced Policy Terms"
        ])
        
        with tab_verdict:
            st.markdown(res["arbitration_verdict"])
        with tab_facts:
            st.markdown(res["extracted_facts"])
        with tab_policy:
            st.markdown(res["matched_policy_chunks"])
    else:
        st.info("Awaiting structural dispute case entries to initialize network resolution nodes.")