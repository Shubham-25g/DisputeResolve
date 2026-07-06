# DisputeResolve: Chargeback Arbitration Engine

An automated payment network cardmember dispute mediation terminal running on a conditional state machine topology. Built with **LangGraph**, **Chroma DB**, and **Streamlit**.

## 🏗️ Architecture Design
* **Conditional Edge State Machine:** Programmatically reads case summaries and dynamically routes state data to automated settlement branches (`APPROVE_REFUND` / `DENY_REFUND`) or diverts edge cases to manual review queues.
* **Semantic Policy Retrieval:** Interfaces with a local vectorized Chroma DB instance to scan merchant terms of service and find cancellation timelines.
* **Dynamic Content UI Layout:** Implements customized CSS injections (`field-sizing: content`) to deliver an auto-expanding user form space.

## ⚡ Quickstart
```bash
# Sync environment
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
uv pip install -r requirements.txt

# Run server
streamlit run app.py