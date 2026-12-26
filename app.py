import os
import sys

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from supabase import AuthApiError, create_client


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
bearer_scheme = HTTPBearer(auto_error=False)


def get_authenticated_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Sign in to check drug interactions.")

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_ANON_KEY")
    if not supabase_url or not supabase_key:
        raise HTTPException(
            status_code=503,
            detail="Authentication is not configured. Add the Supabase environment variables.",
        )

    client = create_client(supabase_url, supabase_key)
    try:
        user = client.auth.get_user(credentials.credentials).user
    except AuthApiError as error:
        raise HTTPException(
            status_code=401,
            detail="Your sign-in has expired. Please sign in again.",
        ) from error

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Your sign-in is invalid. Please sign in again.",
        )
    return user.id


@app.get("/api/config")
def public_auth_config() -> dict[str, str]:
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_ANON_KEY")
    if not supabase_url or not supabase_key:
        raise HTTPException(
            status_code=503,
            detail="Authentication setup is incomplete. Configure Supabase in Vercel.",
        )
    return {"supabase_url": supabase_url, "supabase_anon_key": supabase_key}


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return PAGE


@app.post("/api/check")
def api_check(
    request: InteractionRequest,
    _user_id: str = Depends(get_authenticated_user),
) -> dict[str, str | None]:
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
    .auth-panel { width: min(100%, 440px); margin: 0 auto; }
    .auth-panel h2 { margin: 0 0 8px; font-size: 1.35rem; }
    .auth-copy, .auth-message { color: #a7b3c5; line-height: 1.5; }
    .auth-message { min-height: 1.5em; margin: 12px 0 0; }
    .auth-switch {
      display: block;
      width: auto;
      min-height: 0;
      margin: 14px auto 0;
      padding: 5px;
      background: transparent;
      color: #9db8ff;
      font-weight: 600;
    }
    .auth-switch:hover { background: transparent; color: #c1d0ff; }
    .account-row {
      display: flex;
      align-items: center;
      justify-content: flex-end;
      gap: 12px;
      margin-bottom: 18px;
      color: #a7b3c5;
      font-size: .9rem;
    }
    .account-email { margin-right: auto; overflow-wrap: anywhere; }
    .session-message { color: #ffb6bd; }
    .signout {
      width: auto;
      min-height: 36px;
      margin: 0;
      padding: 0 12px;
      border: 1px solid #3a4659;
      background: #222b3a;
      color: #eef2f8;
      font-size: .85rem;
    }
    .signout:hover { background: #2d394b; }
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
    <section id="auth-panel" class="panel auth-panel" aria-label="Sign in">
      <h2 id="auth-title">Sign in</h2>
      <p id="auth-copy" class="auth-copy">Sign in to check a drug pair.</p>
      <form id="auth-form">
        <div>
          <label for="auth-email">Email</label>
          <input id="auth-email" name="email" type="email" maxlength="254" autocomplete="email" required>
        </div>
        <div style="margin-top:16px">
          <label for="auth-password">Password</label>
          <input id="auth-password" name="password" type="password" minlength="6"
                 autocomplete="current-password" required>
        </div>
        <button id="auth-submit" type="submit" disabled>Sign in</button>
      </form>
      <button id="auth-switch" class="auth-switch" type="button" disabled>Create an account</button>
      <p id="auth-message" class="auth-message" role="status" aria-live="polite">Loading sign-in…</p>
    </section>
    <section id="checker-panel" class="panel" aria-label="Interaction checker" hidden>
      <div class="account-row">
        <span id="account-email" class="account-email"></span>
        <span id="session-message" class="session-message" role="status" aria-live="polite"></span>
        <button id="signout" class="signout" type="button">Sign out</button>
      </div>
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
  <script type="module">
    import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

    const authPanel = document.querySelector("#auth-panel");
    const checkerPanel = document.querySelector("#checker-panel");
    const authForm = document.querySelector("#auth-form");
    const authTitle = document.querySelector("#auth-title");
    const authCopy = document.querySelector("#auth-copy");
    const authSubmit = document.querySelector("#auth-submit");
    const authSwitch = document.querySelector("#auth-switch");
    const authMessage = document.querySelector("#auth-message");
    const accountEmail = document.querySelector("#account-email");
    const sessionMessage = document.querySelector("#session-message");
    let supabase;
    let isSignUp = false;

    const form = document.querySelector("#checker");
    const button = document.querySelector("#submit");
    const result = document.querySelector("#result");
    const riskText = document.querySelector("#risk");
    const explanationText = document.querySelector("#explanation");

    function showSession(session) {
      const signedIn = Boolean(session);
      authPanel.hidden = signedIn;
      checkerPanel.hidden = !signedIn;
      accountEmail.textContent = signedIn ? session.user.email : "";
      if (!signedIn) result.hidden = true;
    }

    function showAuthMode() {
      authTitle.textContent = isSignUp ? "Create your account" : "Sign in";
      authCopy.textContent = isSignUp
        ? "Create an account to check drug interactions."
        : "Sign in to check a drug pair.";
      authSubmit.textContent = isSignUp ? "Create account" : "Sign in";
      authSwitch.textContent = isSignUp
        ? "Already have an account? Sign in"
        : "New here? Create an account";
      document.querySelector("#auth-password").autocomplete =
        isSignUp ? "new-password" : "current-password";
    }

    authSwitch.addEventListener("click", () => {
      isSignUp = !isSignUp;
      authMessage.textContent = "";
      showAuthMode();
    });

    authForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      authSubmit.disabled = true;
      authMessage.textContent = "";
      const email = authForm.elements.email.value.trim();
      const password = authForm.elements.password.value;

      try {
        const { data, error } = isSignUp
          ? await supabase.auth.signUp({ email, password })
          : await supabase.auth.signInWithPassword({ email, password });
        if (error) throw error;

        if (isSignUp && !data.session) {
          authMessage.textContent =
            "Account created. Check your email to confirm it, then sign in.";
        }
      } catch (error) {
        authMessage.textContent = error.message || "Authentication failed. Please try again.";
      } finally {
        authSubmit.disabled = false;
      }
    });

    document.querySelector("#signout").addEventListener("click", async () => {
      const { error } = await supabase.auth.signOut();
      sessionMessage.textContent = error ? error.message : "";
    });

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      button.disabled = true;
      button.textContent = "Checking…";
      result.hidden = true;

      try {
        const { data: { session } } = await supabase.auth.getSession();
        if (!session) {
          showSession(null);
          throw new Error("Please sign in again to check interactions.");
        }
        const response = await fetch("/api/check", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${session.access_token}`,
          },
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

    async function initializeAuth() {
      const response = await fetch("/api/config");
      if (!response.ok) {
        throw new Error("Authentication is not configured yet. Add SUPABASE_URL and SUPABASE_ANON_KEY in Vercel.");
      }
      const config = await response.json();
      supabase = createClient(config.supabase_url, config.supabase_anon_key);
      const { data: { session }, error } = await supabase.auth.getSession();
      if (error) throw error;
      showSession(session);
      authSubmit.disabled = false;
      authSwitch.disabled = false;
      authMessage.textContent = "";
      supabase.auth.onAuthStateChange((_event, updatedSession) => {
        showSession(updatedSession);
      });
    }

    initializeAuth().catch((error) => {
      authPanel.hidden = false;
      checkerPanel.hidden = true;
      authMessage.textContent = error.message || "Could not load sign-in. Please refresh the page.";
    });
  </script>
</body>
</html>
"""


if __name__ == "__main__" and "--evaluate" in sys.argv[1:]:
    run_evaluation()
