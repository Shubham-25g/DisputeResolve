from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from agents.dispute_analyst import DisputeAnalystAgent
from agents.arbitrator import DisputeArbitratorAgent
from core.policy_matcher import MerchantPolicyIndex

# 1. Shared execution memory matrix definition
class DisputeWorkflowState(TypedDict):
    merchant_name: str
    raw_customer_claim: str
    raw_policy_rulebook: str
    extracted_facts: str
    matched_policy_chunks: str
    arbitration_verdict: str
    routing_resolution: str

# 2. Instantiate component dependencies
analyst_node_service = DisputeAnalystAgent()
arbitrator_node_service = DisputeArbitratorAgent()
policy_db_service = MerchantPolicyIndex()

# 3. Define state processing nodes
def parse_grievance_node(state: DisputeWorkflowState) -> dict:
    """Processes raw user claims text into clear tracking datasets."""
    # Pass both the raw prose AND the validated input merchant string down to the analyst
    extracted_data = analyst_node_service.extract_claim_entities(
        claim_text=state["raw_customer_claim"],
        claimed_merchant=state["merchant_name"]
    )
    return {"extracted_facts": extracted_data}

def match_policy_node(state: DisputeWorkflowState) -> dict:
    """Queries Chroma DB index to extract core contract sections matching search profiles."""
    # Seed data dynamically if a manual text array dump was provided
    if state["raw_policy_rulebook"].strip():
        policy_db_service.index_merchant_terms(state["merchant_name"], state["raw_policy_rulebook"])
        
    chunks = policy_db_service.retrieve_relevant_terms(state["merchant_name"], state["raw_customer_claim"])
    return {"matched_policy_chunks": chunks}

def adjudicate_dispute_node(state: DisputeWorkflowState) -> dict:
    """Evaluates case files and outputs a network resolution code string."""
    verdict = arbitrator_node_service.adjudicate_claim(
        structured_facts=state["extracted_facts"],
        merchant_policy=state["matched_policy_chunks"]
    )
    
    # Programmatic routing determination matching text tags
    action = "HUMAN_REVIEW"
    if "STATUS: GRANTED_CHARGEBACK" in verdict:
        action = "APPROVE_REFUND"
    elif "STATUS: DENIED_CLAIM" in verdict:
        action = "DENY_REFUND"
        
    return {"arbitration_verdict": verdict, "routing_resolution": action}

# 4. Conditional Edge Decision Evaluator
def check_adjudication_edge(state: DisputeWorkflowState) -> str:
    """Maps next execution graph hop based on the arbitrator resolution vector."""
    if state["routing_resolution"] == "APPROVE_REFUND":
        return "ledger_payout"
    elif state["routing_resolution"] == "DENY_REFUND":
        return "ledger_block"
    return "escalation_queue"

def ledger_payout_node(state: DisputeWorkflowState): return {}
def ledger_block_node(state: DisputeWorkflowState): return {}
def escalation_queue_node(state: DisputeWorkflowState): return {}

# 5. Assemble State Machine topology graph layout layout
workflow = StateGraph(DisputeWorkflowState)

workflow.add_node("parse_grievance", parse_grievance_node)
workflow.add_node("match_policy", match_policy_node)
workflow.add_node("adjudicate_dispute", adjudicate_dispute_node)
workflow.add_node("ledger_payout", ledger_payout_node)
workflow.add_node("ledger_block", ledger_block_node)
workflow.add_node("escalation_queue", escalation_queue_node)

# Step connections sequence
workflow.add_edge(START, "parse_grievance")
workflow.add_edge("parse_grievance", "match_policy")
workflow.add_edge("match_policy", "adjudicate_dispute")

# Direct the state flow conditionally using the edge routing logic
workflow.add_conditional_edges(
    "adjudicate_dispute",
    check_adjudication_edge,
    {
        "ledger_payout": "ledger_payout",
        "ledger_block": "ledger_block",
        "escalation_queue": "escalation_queue"
    }
)

workflow.add_edge("ledger_payout", END)
workflow.add_edge("ledger_block", END)
workflow.add_edge("escalation_queue", END)

dispute_processing_graph = workflow.compile()