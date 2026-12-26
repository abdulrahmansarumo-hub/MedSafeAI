import sys

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field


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


class InteractionRequest(BaseModel):
    drug_a: str = Field(max_length=100)
    drug_b: str = Field(max_length=100)


app = FastAPI(title="MedSafe AI", docs_url=None, redoc_url=None)


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return PAGE


@app.post("/api/check")
def api_check(request: InteractionRequest) -> dict[str, str | None]:
    return check_interaction(request.drug_a, request.drug_b)


PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#10131b">
  <title>MedSafe AI | Drug Interaction Checker</title>
  <style>
    :root {
      color-scheme: dark;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
      background: #10131b;
      color: #eef2f8;
      font-synthesis: none;
    }
    * { box-sizing: border-box; }
    body {
      min-height: 100vh;
      margin: 0;
      padding: 48px 20px;
      background: radial-gradient(ellipse at 50% 0%, #202c40 0, #10131b 54%);
    }
    main { width: min(100%, 620px); margin: 0 auto; }
    header { margin-bottom: 28px; text-align: center; }
    .brand {
      display: inline-grid;
      width: 52px;
      height: 52px;
      place-items: center;
      border: 1px solid #33425a;
      border-radius: 16px;
      background: #1b2535;
      font-size: 26px;
    }
    h1 { margin: 14px 0 6px; font-size: clamp(2rem, 8vw, 2.7rem); letter-spacing: -.05em; }
    .subtitle { margin: 0; color: #a7b3c5; }
    .panel {
      padding: clamp(20px, 5vw, 32px);
      border: 1px solid #2b3545;
      border-radius: 20px;
      background: rgb(23 28 39 / 94%);
      box-shadow: 0 20px 70px rgb(0 0 0 / 24%);
    }
    .form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    label { display: block; margin-bottom: 8px; color: #d9e1ec; font-size: .92rem; font-weight: 650; }
    input {
      width: 100%;
      min-height: 48px;
      padding: 0 13px;
      border: 1px solid #3a4659;
      border-radius: 10px;
      outline: none;
      background: #111722;
      color: #f3f6fb;
      font: inherit;
    }
    input::placeholder { color: #7e8ba0; }
    input:focus { border-color: #80a9ff; box-shadow: 0 0 0 3px rgb(91 141 239 / 20%); }
    button {
      width: 100%;
      min-height: 50px;
      margin-top: 22px;
      border: 0;
      border-radius: 11px;
      background: #79a2ff;
      color: #101727;
      cursor: pointer;
      font: inherit;
      font-weight: 750;
    }
    button:hover { background: #94b5ff; }
    button:disabled { cursor: wait; opacity: .7; }
    .result {
      margin-top: 18px;
      padding: 16px;
      border: 1px solid #3a4659;
      border-radius: 12px;
      background: #222b3a;
    }
    .result[hidden] { display: none; }
    .result h2 { margin: 0 0 6px; font-size: 1.05rem; }
    .result p { margin: 0; line-height: 1.55; color: #e6ebf2; }
    .result.severe { border-color: #ff6878; background: #4a1f27; }
    .result.severe h2 { color: #ff8793; }
    .result.moderate { border-color: #ffd166; background: #493b1c; }
    .result.moderate h2 { color: #ffdc8d; }
    .result.safe { border-color: #62d6a5; background: #183d32; }
    .result.safe h2 { color: #7ce0b7; }
    .disclaimer {
      margin-top: 18px;
      padding: 15px 17px;
      border: 1px solid #55472b;
      border-radius: 12px;
      background: #242117;
      color: #e8d7a8;
      font-size: .9rem;
      line-height: 1.55;
    }
    .footer { margin: 20px 0 0; color: #8996a9; text-align: center; font-size: .8rem; }
    @media (max-width: 520px) {
      body { padding: 32px 16px; }
      .form-grid { grid-template-columns: 1fr; gap: 13px; }
    }
  </style>
</head>
<body>
  <main>
    <header>
      <div class="brand" aria-hidden="true">💊</div>
      <h1>MedSafe AI</h1>
      <p class="subtitle">A quick drug-pair interaction demo</p>
    </header>
    <section class="panel" aria-label="Interaction checker">
      <form id="checker">
        <div class="form-grid">
          <div>
            <label for="drug-a">Drug A</label>
            <input id="drug-a" name="drug_a" maxlength="100" placeholder="e.g., Warfarin" autocomplete="off">
          </div>
          <div>
            <label for="drug-b">Drug B</label>
            <input id="drug-b" name="drug_b" maxlength="100" placeholder="e.g., Aspirin" autocomplete="off">
          </div>
        </div>
        <button id="submit" type="submit">Check Interaction</button>
      </form>
      <div id="result" class="result" role="status" aria-live="polite" hidden>
        <h2 id="risk"></h2>
        <p id="explanation"></p>
      </div>
      <aside class="disclaimer">
        <strong>Important:</strong> Prototype only. The database is small and may be incomplete.
        An unlisted pair is not necessarily safe. Always consult a pharmacist or doctor before
        starting, stopping, or combining medicines.
      </aside>
    </section>
    <p class="footer">Educational prototype only; not a medical device or a substitute for professional advice.</p>
  </main>
  <script>
    const form = document.querySelector("#checker");
    const button = document.querySelector("#submit");
    const result = document.querySelector("#result");
    const riskText = document.querySelector("#risk");
    const explanationText = document.querySelector("#explanation");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      button.disabled = true;
      button.textContent = "Checking…";
      result.hidden = true;

      try {
        const response = await fetch("/api/check", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            drug_a: form.elements.drug_a.value,
            drug_b: form.elements.drug_b.value,
          }),
        });
        if (!response.ok) throw new Error("The interaction check could not be completed.");

        const data = await response.json();
        const title = data.risk || "Unable to assess";
        const className = data.risk === "Severe Risk" ? "severe"
          : data.risk === "Moderate Risk" ? "moderate"
          : data.risk === "Safe" ? "safe" : "";
        result.className = `result ${className}`;
        riskText.textContent = title;
        explanationText.textContent = data.explanation;
        result.hidden = false;
      } catch (error) {
        result.className = "result";
        riskText.textContent = "Check failed";
        explanationText.textContent = error.message;
        result.hidden = false;
      } finally {
        button.disabled = false;
        button.textContent = "Check Interaction";
      }
    });
  </script>
</body>
</html>
"""


if __name__ == "__main__" and "--evaluate" in sys.argv[1:]:
    run_evaluation()
