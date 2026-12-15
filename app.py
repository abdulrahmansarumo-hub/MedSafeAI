import sys
from html import escape

import streamlit as st


# Educational demo data only; verify all entries with a qualified pharmacist.
# Sorting pair names makes lookups independent of input order.
INTERACTIONS = {
    ("aspirin", "warfarin"): (
        "Severe Risk",
        "Combining these medicines can increase bleeding risk.",
    ),
    ("ibuprofen", "warfarin"): (
        "Severe Risk",
        "This combination can increase the risk of serious bleeding.",
    ),
    ("nitroglycerin", "sildenafil"): (
        "Severe Risk",
        "This combination can cause a dangerous drop in blood pressure.",
    ),
    ("sertraline", "tramadol"): (
        "Severe Risk",
        "This combination may increase the risk of serotonin syndrome.",
    ),
    ("clarithromycin", "simvastatin"): (
        "Severe Risk",
        "This combination can increase the risk of muscle injury.",
    ),
    ("calcium carbonate", "levothyroxine"): (
        "Moderate Risk",
        "Calcium can reduce levothyroxine absorption. Ask a pharmacist about dose spacing.",
    ),
    ("calcium carbonate", "ciprofloxacin"): (
        "Moderate Risk",
        "Calcium can reduce ciprofloxacin absorption. Ask a pharmacist about dose spacing.",
    ),
    ("paracetamol", "vitamin c"): (
        "Safe",
        "No major interaction is listed in this demo database. This is not a guarantee of safety.",
    ),
    ("loratadine", "paracetamol"): (
        "Safe",
        "No major interaction is listed in this demo database. This is not a guarantee of safety.",
    ),
    ("amoxicillin", "paracetamol"): (
        "Safe",
        "No major interaction is listed in this demo database. This is not a guarantee of safety.",
    ),
}

ALIASES = {"acetaminophen": "paracetamol"}


def normalize_drug(name: str) -> str:
    """Normalize capitalization, whitespace, and supported name aliases."""
    normalized = " ".join(name.strip().lower().split())
    return ALIASES.get(normalized, normalized)


def check_interaction(drug_a: str, drug_b: str) -> dict[str, str | None]:
    """Return a known demo assessment, or Unknown when the pair is not listed."""
    a = normalize_drug(drug_a)
    b = normalize_drug(drug_b)

    if not a or not b:
        return {
            "risk": None,
            "explanation": "Enter both drug names to check a pair.",
        }
    if a == b:
        return {
            "risk": None,
            "explanation": "You entered the same drug twice. This demo checks pairs of different drugs.",
        }

    match = INTERACTIONS.get(tuple(sorted((a, b))))
    if match is None:
        return {
            "risk": None,
            "explanation": (
                "This pair is not in the demo database, so its interaction "
                "risk cannot be assessed here."
            ),
        }

    risk, explanation = match
    return {"risk": risk, "explanation": explanation}


TEST_CASES = [
    ("Warfarin", "Aspirin", "Severe Risk"),
    ("Ibuprofen", "Warfarin", "Severe Risk"),
    ("Sildenafil", "Nitroglycerin", "Severe Risk"),
    ("Sertraline", "Tramadol", "Severe Risk"),
    ("Simvastatin", "Clarithromycin", "Severe Risk"),
    ("Levothyroxine", "Calcium Carbonate", "Moderate Risk"),
    ("Ciprofloxacin", "Calcium Carbonate", "Moderate Risk"),
    ("Paracetamol", "Vitamin C", "Safe"),
    ("Loratadine", "Paracetamol", "Safe"),
    ("Amoxicillin", "Acetaminophen", "Safe"),
]


def run_evaluation() -> None:
    """Compare the lookup function with the expected labels for demo pairs."""
    passed = 0
    for drug_a, drug_b, expected in TEST_CASES:
        actual = check_interaction(drug_a, drug_b)["risk"]
        if actual == expected:
            passed += 1
        else:
            print(f"FAIL: {drug_a} + {drug_b}: expected {expected}, got {actual}")

    accuracy = passed / len(TEST_CASES) * 100
    print(f"Accuracy: {accuracy:.0f}% on {len(TEST_CASES)} test cases")
    print("This is a demo lookup test, not a measure of clinical accuracy.")


def main() -> None:
    st.set_page_config(page_title="MedSafe AI", page_icon="💊", layout="centered")
    st.markdown(
        """
        <style>
        .stApp { background: #10131b; color: #eef2f8; }
        [data-testid="stSidebar"] { background: #171c27; }
        .result-card {
            padding: 1.1rem 1.25rem;
            border-radius: 12px;
            border: 1px solid;
            margin-top: 1rem;
        }
        .result-title { font-size: 1.2rem; font-weight: 700; margin-bottom: .35rem; }
        .result-copy { margin: 0; line-height: 1.5; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("💊 MedSafe AI")
    st.caption("A quick drug-pair interaction demo")

    with st.sidebar:
        st.header("Important")
        st.warning(
            "Prototype only. The database is small and may be incomplete. "
            "An unlisted pair is not necessarily safe. Always consult a "
            "pharmacist or doctor before starting, stopping, or combining medicines."
        )

    drug_a = st.text_input("Drug A", placeholder="e.g., Warfarin")
    drug_b = st.text_input("Drug B", placeholder="e.g., Aspirin")

    if st.button("Check Interaction", type="primary", use_container_width=True):
        result = check_interaction(drug_a, drug_b)
        risk = result["risk"]
        styles = {
            "Severe Risk": ("#4a1f27", "#ff6878", "🔴"),
            "Moderate Risk": ("#493b1c", "#ffd166", "🟡"),
            "Safe": ("#183d32", "#62d6a5", "🟢"),
            None: ("#222b3a", "#b8c5d8", "ℹ️"),
        }
        background, accent, icon = styles[risk]
        title = risk or "Unable to assess"
        st.markdown(
            f"""
            <div class="result-card" style="background:{background}; border-color:{accent};">
                <div class="result-title" style="color:{accent};">{icon} {escape(title)}</div>
                <p class="result-copy">{escape(result["explanation"] or "")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.caption("MedSafe AI is an educational prototype, not a medical device.")


if __name__ == "__main__":
    if "--evaluate" in sys.argv[1:]:
        run_evaluation()
    else:
        main()
