import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from datetime import datetime
import re

load_dotenv()
# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Redvocate AI", page_icon="🧠", layout="wide")

# ---------------- HEAVY INVESTOR CSS ----------------
# ---------------- ULTRA HEAVY INVESTOR CSS ----------------
st.markdown("""
<style>

/* ================= GLOBAL RESET ================= */
header {visibility:hidden;}
footer {visibility:hidden;}
#MainMenu {visibility:hidden;}

html, body, .stApp {
    background: linear-gradient(-45deg, #0f172a, #111827, #1e1b4b, #0d1117);
    background-size: 400% 400%;
    animation: gradientBG 18s ease infinite;
    color:#e6edf3;
    font-family:'Inter',sans-serif;
}

@keyframes gradientBG {
    0% {background-position:0% 50%;}
    50% {background-position:100% 50%;}
    100% {background-position:0% 50%;}
}

/* ================= SIDEBAR ================= */
[data-testid="stSidebar"] {
    background: rgba(17,24,39,0.85);
    backdrop-filter: blur(25px);
    border-right:1px solid rgba(255,255,255,0.08);
}

[data-testid="stSidebar"] * {
    color:#f1f5f9;
}

/* Sidebar buttons hover glow */
[data-testid="stSidebar"] button:hover {
    box-shadow:0 0 15px rgba(147,51,234,0.6);
}

/* ================= GLASS CARDS ================= */
.metric-card {
    background: rgba(255,255,255,0.06);
    backdrop-filter: blur(30px);
    border:1px solid rgba(255,255,255,0.1);
    border-radius:22px;
    padding:28px;
    text-align:center;
    box-shadow:0 15px 50px rgba(0,0,0,0.7);
    transition:all 0.25s ease;
}

.metric-card:hover {
    transform:translateY(-6px);
    box-shadow:0 20px 60px rgba(147,51,234,0.5);
}

/* ================= CHAT ================= */
.stChatMessage {
    border-radius:22px !important;
    padding:20px !important;
    background:rgba(255,255,255,0.05);
    backdrop-filter:blur(20px);
    border:1px solid rgba(255,255,255,0.08);
    box-shadow:0 10px 40px rgba(0,0,0,0.6);
    transition:0.2s ease-in-out;
}

.stChatMessage:hover {
    transform:translateY(-4px);
}

/* ================= THREAT BAR ================= */
.threat-bar {
    height:16px;
    border-radius:12px;
    background:#1f2937;
    overflow:hidden;
    margin-top:12px;
    box-shadow:inset 0 0 10px rgba(0,0,0,0.6);
}

.threat-fill-low {
    background:linear-gradient(90deg,#3b82f6,#60a5fa);
    height:100%;
    width:33%;
    box-shadow:0 0 15px #3b82f6;
}

.threat-fill-medium {
    background:linear-gradient(90deg,#facc15,#fde047);
    height:100%;
    width:66%;
    box-shadow:0 0 20px #facc15;
}

.threat-fill-high {
    background:linear-gradient(90deg,#ef4444,#f87171);
    height:100%;
    width:100%;
    box-shadow:0 0 25px #ef4444;
}

/* ================= CERTAINTY GAUGE ================= */
.gauge {
    font-size:44px;
    font-weight:bold;
    text-shadow:0 0 12px currentColor;
}

/* ================= BUTTONS ================= */
.stButton > button {
    background:linear-gradient(90deg,#ff4d6d,#9333ea,#3b82f6);
    background-size:200% auto;
    border:none;
    border-radius:16px;
    padding:12px 26px;
    font-weight:600;
    color:white;
    transition:0.3s ease;
}

.stButton > button:hover {
    background-position:right center;
    transform:scale(1.06);
    box-shadow:0 10px 30px rgba(147,51,234,0.6);
}

/* ================= INPUT ================= */
textarea, input {
    border-radius:16px !important;
    background:rgba(30,41,59,0.85) !important;
    color:white !important;
    border:1px solid rgba(255,255,255,0.1) !important;
}

/* ================= SCROLLBAR ================= */
::-webkit-scrollbar {
    width:8px;
}
::-webkit-scrollbar-thumb {
    background:linear-gradient(#9333ea,#3b82f6);
    border-radius:10px;
}

/* ================= THREAT COLORS ================= */
.low-threat {color:#60a5fa;font-weight:bold;text-shadow:0 0 10px #3b82f6;}
.medium-threat {color:#fde047;font-weight:bold;text-shadow:0 0 12px #facc15;}
.high-threat {color:#f87171;font-weight:bold;text-shadow:0 0 14px #ef4444;}

/* ================= CERT COLORS ================= */
.cert-low {color:#f87171;font-weight:bold;text-shadow:0 0 14px #ef4444;}
.cert-mid {color:#fde047;font-weight:bold;text-shadow:0 0 12px #facc15;}
.cert-high {color:#60a5fa;font-weight:bold;text-shadow:0 0 12px #3b82f6;}

</style>
""", unsafe_allow_html=True)


# ---------------- GROQ ----------------
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """
You are Devil’s Advocate AI.

Your job is to critically stress-test ideas.

You MUST follow this structure EXACTLY.
Do not change formatting.
Do not add extra symbols.
Do not use bullet points before section titles.

Output format:

### Core Assumption
(analysis text)

### Logic Integrity Scan
(analysis text)

### Economic Viability
(analysis text)

### Regulatory Risk
(analysis text)

### Downside Scenario
(analysis text)

### Cognitive Bias Detection
(analysis text)

### Threat Level
Low | Medium | High
(Write ONLY one word on the line above. No colon. No explanation on same line.)

### Certainty Signal
XX%
(Write ONLY the number with % on the line above. No colon. No extra text.)

### Strategic Verdict
(analysis text)

Formatting rules:
- Threat Level must be exactly one of: Low, Medium, High
- Certainty Signal must be like: 45% or 80%
- Do NOT write “Moderate”
- Do NOT write “Threat Level: Medium”
- Do NOT write “80%: explanation”
- Explanation must be on a new line below the value
"""


# ---------------- SESSION ----------------
if "chats" not in st.session_state:
    st.session_state.chats = {}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = None

# ---------------- TITLE ----------------
def generate_chat_title(text):
    words = text.strip().split()
    return " ".join(words[:6]) + ("..." if len(words) > 6 else "")

# ---------------- SIDEBAR ----------------
st.sidebar.title("🧠 Redvocate AI")
mode = st.sidebar.radio("Mode", ["Single Perspective", "Multi-Perspective"])
perspectives = ["Investor","Competitor","Legal Advisor","Customer"]
selected_perspective = st.sidebar.selectbox("Perspective", perspectives)
detail_level = st.sidebar.selectbox("Depth", ["Standard","Deep"])

if st.sidebar.button("➕ New Chat"):
    cid = datetime.now().strftime("%Y%m%d%H%M%S")
    st.session_state.chats[cid] = {"title":"New Chat","messages":[]}
    st.session_state.current_chat = cid

if not st.session_state.current_chat:
    cid = datetime.now().strftime("%Y%m%d%H%M%S")
    st.session_state.chats[cid] = {"title":"New Chat","messages":[]}
    st.session_state.current_chat = cid

for cid,data in st.session_state.chats.items():
    if st.sidebar.button(data["title"], key=cid):
        st.session_state.current_chat = cid

# ---------------- MAIN HEADER ----------------
st.title("Devil’s Advocate AI")
st.caption("AI-Powered Decision Intelligence Platform")

chat_data = st.session_state.chats[st.session_state.current_chat]
chat = chat_data["messages"]

# ---------------- DASHBOARD METRICS ----------------
def extract_metrics(text):
    threat = None
    certainty = None

    # -------- THREAT LEVEL (VERY FLEXIBLE) --------
    threat_match = re.search(
        r"Threat Level.*?(Low|Medium|High)",
        text,
        re.IGNORECASE | re.DOTALL
    )

    if threat_match:
        threat = threat_match.group(1).capitalize()

    # -------- CERTAINTY SIGNAL (VERY FLEXIBLE) --------
    certainty_match = re.search(
        r"Certainty.*?(\d+)\s*%",
        text,
        re.IGNORECASE | re.DOTALL
    )

    if certainty_match:
        certainty = int(certainty_match.group(1))

    return threat, certainty


if chat:
    last_ai = next((m for m in reversed(chat) if m["role"] == "assistant"), None)

    if last_ai:
        threat, certainty = extract_metrics(last_ai["content"])

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(
                '<div class="metric-card">Risk Assessment</div>',
                unsafe_allow_html=True
            )

        with col2:
            if threat:
                fill_class = f"threat-fill-{threat.lower()}"
                st.markdown(f"""
                <div class="metric-card">
                Threat Level<br>
                <span class="{threat.lower()}-threat">{threat}</span>
                <div class="threat-bar">
                    <div class="{fill_class}"></div>
                </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(
                    '<div class="metric-card">Threat Level<br>Not Detected</div>',
                    unsafe_allow_html=True
                )

        with col3:
            if certainty is not None:
                color_class = (
                    "cert-high" if certainty >= 70
                    else "cert-mid" if certainty >= 40
                    else "cert-low"
                )

                st.markdown(f"""
                <div class="metric-card">
                Certainty Score<br>
                <span class="gauge {color_class}">{certainty}%</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(
                    '<div class="metric-card">Certainty Score<br>Not Detected</div>',
                    unsafe_allow_html=True
                )

st.divider()

# ---------------- CHAT ----------------
for msg in chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"], unsafe_allow_html=True)

# ---------------- COLOR APPLY ----------------
def apply_colors(content):

    content = re.sub(r"Moderate", "Medium", content, flags=re.IGNORECASE)

    # ---------- THREAT LEVEL (NEW FORMAT SUPPORT) ----------
    content = re.sub(
        r"(### Threat Level\s*\n\s*)(Low)",
        r"\1<span class='low-threat'>Low</span>",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(
        r"(### Threat Level\s*\n\s*)(Medium)",
        r"\1<span class='medium-threat'>Medium</span>",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(
        r"(### Threat Level\s*\n\s*)(High)",
        r"\1<span class='high-threat'>High</span>",
        content,
        flags=re.IGNORECASE
    )

    # ---------- CERTAINTY SIGNAL (NEW FORMAT SUPPORT) ----------
    def cert_color(match):
        value = int(match.group(2))

        if value >= 70:
            cls = "cert-high"
        elif value >= 40:
            cls = "cert-mid"
        else:
            cls = "cert-low"

        return f"{match.group(1)}<span class='{cls}'>{value}%</span>"

    content = re.sub(
        r"(### Certainty Signal\s*\n\s*)(\d+)%",
        cert_color,
        content,
        flags=re.IGNORECASE
    )

    return content



# ---------------- INPUT ----------------
if prompt := st.chat_input("Enter your startup or project idea..."):

    if len(chat)==0:
        chat_data["title"]=generate_chat_title(prompt)

    chat.append({"role":"user","content":prompt})

    with st.chat_message("assistant"):
        with st.spinner("Running Investor-Grade Risk Analysis..."):

            if mode=="Multi-Perspective":
                full=""
                for p in perspectives:
                    up=f"Perspective:{p}\nDetail:{detail_level}\nIdea:{prompt}"
                    r=client.chat.completions.create(
                        model="llama-3.1-8b-instant",
                        messages=[
                            {"role":"system","content":SYSTEM_PROMPT},
                            {"role":"user","content":up}
                        ])
                    full+=f"\n\n## Perspective: {p}\n\n"+r.choices[0].message.content
            else:
                up=f"Perspective:{selected_perspective}\nDetail:{detail_level}\nIdea:{prompt}"
                r=client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role":"system","content":SYSTEM_PROMPT},
                        {"role":"user","content":up}
                    ])
                full=r.choices[0].message.content

            full=apply_colors(full)
            st.markdown(full,unsafe_allow_html=True)

    chat.append({"role":"assistant","content":full})

# ---------------- PDF ----------------
if chat:
    if st.button("📄 Export Investor Report (PDF)"):

        file="Redvocate_Investor_Report.pdf"
        doc=SimpleDocTemplate(file)
        styles=getSampleStyleSheet()
        elements=[]

        elements.append(Paragraph("<b>Redvocate AI Investor Report</b>",styles["Heading1"]))
        elements.append(Spacer(1,0.3*inch))

        for msg in chat:
            role="User" if msg["role"]=="user" else "AI Analysis"
            elements.append(Paragraph(f"<b>{role}:</b>",styles["Heading2"]))
            elements.append(Spacer(1,0.1*inch))
            clean=re.sub(r"<[^>]+>","",msg["content"])
            clean=clean.replace("\n","<br/>")
            elements.append(Paragraph(clean,styles["Normal"]))
            elements.append(Spacer(1,0.3*inch))

        doc.build(elements)

        with open(file,"rb") as f:
            st.download_button("Download PDF",f,file_name=file)
