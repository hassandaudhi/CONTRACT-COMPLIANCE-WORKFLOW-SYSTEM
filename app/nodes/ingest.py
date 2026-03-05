from app.state import ContractState


def ingest_node(state: ContractState) -> ContractState:
    """Validate that raw contract text is present."""
    raw_text = state.get("raw_text", "").strip()
    errors = list(state.get("errors", []))

    if not raw_text:
        errors.append("No contract text provided.")
        print("[ingest] ⚠ No text found in state.")
    else:
        print(f"[ingest] Text loaded — {len(raw_text):,} characters")

    return {**state, "raw_text": raw_text, "errors": errors}
