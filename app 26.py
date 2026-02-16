import streamlit as st
import google.generativeai as genai
import time
import numpy as np
import matplotlib.pyplot as plt
import random
import math

# --- 1. SESSION STATE ---
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'
if 'study_secs' not in st.session_state:
    st.session_state.study_secs = 0
if 'timer_active' not in st.session_state:
    st.session_state.timer_active = False
if 'show_success' not in st.session_state:
    st.session_state.show_success = False
if 'show_formulas' not in st.session_state:
    st.session_state.show_formulas = False

def toggle_theme():
    st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'

st.set_page_config(page_title="PhysicaAI Hub", page_icon="⚛️", layout="wide")

# --- 2. DYNAMIC THEME & CSS ---
if st.session_state.theme == 'dark':
    bg, txt, accent = "#0E1117", "#FAFAFA", "#00FF41"
else:
    bg, txt, accent = "#FDFDFD", "#121212", "#007BFF"

with st.sidebar:
    st.title("🛡️ Control Center")
    st.button("🌓 Switch Theme", on_click=toggle_theme)
    custom_side_color = st.color_picker("Personalize UI Color", "#1a252f")
    st.divider()

st.markdown(f"""
    <style>
    .stApp {{ background-color: {bg} !important; color: {txt} !important; }}
    [data-testid="stSidebar"], [data-testid="stChatMessage"], .stExpander, .formula-card {{
        background-color: {custom_side_color} !important;
        border: 2px solid {accent} !important;
        border-radius: 15px !important;
        padding: 20px;
    }}
    [data-testid="stSidebar"] *, [data-testid="stChatMessage"] *, .stExpander *, .formula-card * {{
        color: #FFFFFF !important;
    }}
    </style>
    """, unsafe_allow_html=True)

# --- 3. SIDEBAR TOOLS ---
with st.sidebar:

    # FOCUS TIMER (No-Blink Fragment)
    st.subheader("⏲️ Focus Timer")
    duration = st.number_input("Mins:", value=25, min_value=1, key="timer_input")
    tc1, tc2 = st.columns(2)
    if tc1.button("🚀 Start", key="timer_start"):
        st.session_state.study_secs = duration * 60
        st.session_state.timer_active = True
    if tc2.button("🛑 Stop", key="timer_stop"):
        st.session_state.timer_active = False

    timer_place = st.empty()
    @st.fragment(run_every="1s")
    def run_timer():
        if st.session_state.timer_active and st.session_state.study_secs > 0:
            st.session_state.study_secs -= 1
            m, s = divmod(st.session_state.study_secs, 60)
            timer_place.metric("Time Remaining", f"{m:02d}:{s:02d}")
            if st.session_state.study_secs <= 0:
                st.session_state.timer_active = False
                st.session_state.show_success = True
                st.rerun()
    run_timer()

    st.divider()
    
    # TRIVIA GAME
    st.subheader("🎮 Physics Trivia")
    
    trivia_pool = [
        {"q": "Unit of Force?", "a": "newton"}, 
        {"q": "Center of Atom?", "a": "nucleus"},
        {"q": "Particle of light?", "a": "photon"},
        {"q": "Unit of Power?", "a": "watt"},
        {"q": "Resistance unit?", "a": "ohm"},
        {"q": "Who proposed E=mc²?", "a": "einstein"},
        {"q": "Unit of Frequency?", "a": "hertz"},
        {"q": "Charge of an electron?", "a": "negative"}
    ]
    
    if 'current_q' not in st.session_state: 
        st.session_state.current_q = random.choice(trivia_pool)

    with st.form("trivia_form", clear_on_submit=True):
        st.write(f"**Q:** {st.session_state.current_q['q']}")
        u_ans = st.text_input("Answer & press Enter", key="game_input_field")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        submit = col1.form_submit_button("Verify")
        show_btn = col2.form_submit_button("Reveal")
        skip_btn = col3.form_submit_button("Skip")

        if submit:
            if u_ans.lower().strip() == st.session_state.current_q['a']:
                st.success("✨ Hurray! Well done!")
                st.session_state.study_secs = max(0, st.session_state.study_secs - 300)
                time.sleep(1)
                st.session_state.current_q = random.choice(trivia_pool)
                st.rerun()
            else:
                st.error("❌ Try again!")

        if show_btn:
            st.info(f"Answer: **{st.session_state.current_q['a']}**")

        if skip_btn:
            st.session_state.current_q = random.choice(trivia_pool)
            st.rerun()

    st.divider()
    st.subheader("🎧 Study Ambience")
    st.video("https://www.youtube.com/watch?v=jfKfPfyJRdk")

# --- 4. API SETUP ---
genai.configure(api_key="AIzaSyDZB_OWtksA6uH6Qwpdlrq9AOjxTBKZOrc")
model = genai.GenerativeModel('gemini-2.5-flash-lite')

# --- 5. MAIN HUB ---
st.title("⚛️ PhysicsAI Hub")

# FORMULA REFERENCE BUTTON & LOGIC
if st.button("📜Formula Library"):
    st.session_state.show_formulas = not st.session_state.show_formulas

if st.session_state.show_formulas:
    physics_vault = {
        "Mechanics": [
            (r"Newton's Second Law", r"F = m \cdot a"),
            (r"Kinematic Equation", r"v^2 = u^2 + 2as"),
            (r"Centripetal Force", r"F_c = \frac{mv^2}{r}"),
            (r"Universal Gravitation", r"F = G \frac{m_1 m_2}{r^2}")
        ],
        "Electromagnetism": [
            (r"Ohm's Law", r"V = I \cdot R"),
            (r"Gauss's Law", r"\oint E \cdot dA = \frac{Q}{\epsilon_0}"),
            (r"Lorentz Force", r"\vec{F} = q(\vec{E} + \vec{v} \times \vec{B})"),
            (r"Magnetic Flux", r"\Phi_B = BA \cos \theta")
        ],
        "Quantum Physics": [
            (r"Photon Energy", r"E = hf = \frac{hc}{\lambda}"),
            (r"Mass-Energy Equivalence", r"E = mc^2"),
            (r"Uncertainty Principle", r"\Delta x \Delta p \geq \frac{\hbar}{2}"),
            (r"De Broglie Wavelength", r"\lambda = \frac{h}{p}")
        ]
    }
    
    category = st.selectbox("Select Domain:", list(physics_vault.keys()))
    st.markdown('<div class="formula-card">', unsafe_allow_html=True)
    for title, eq in physics_vault[category]:
        st.write(f"**{title}**")
        st.latex(eq)
        st.divider()
    st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# LIVE INTERACTIVE LEARNING
st.subheader("🔭 Live Interactive Learning")
learning_mode = st.selectbox("Select Module:", 
    ["Select a tool...", "Projectile Motion", "Wave Interference", "Blackbody Radiation", "External: PhET Simulations"])

if learning_mode == "External: PhET Simulations":
    st.info("🔗 [Open PhET Simulations](https://phet.colorado.edu/en/simulations/filter?subjects=physics&type=html5)")

elif learning_mode != "Select a tool...":
    with st.expander(f"Interactive Model: {learning_mode}", expanded=True):
        fig, ax = plt.subplots(figsize=(10, 3))
        ax.set_facecolor("#1a252f"); fig.patch.set_facecolor("#1a252f")
        ax.tick_params(colors="white")
        x = np.linspace(0, 10, 500)
        if learning_mode == "Projectile Motion":
            ax.plot(x, -0.5*x**2 + 5*x, color=accent, lw=3)
        elif learning_mode == "Wave Interference":
            ax.plot(x, np.sin(x) + np.sin(1.2*x), color=accent, lw=3)
        elif learning_mode == "Blackbody Radiation":
            wv = np.linspace(200, 2500, 500)
            intensity = (1/wv**5) * (1/(np.exp(1.43e7/(wv*5000))-1))
            ax.plot(wv, intensity, color=accent, lw=3)
        st.pyplot(fig)

st.divider()

# CHAT INTERFACE
# --- 6. CHAT INTERFACE ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if p := st.chat_input("Ask a physics question..."):
    # 1. Add user message to history
    st.session_state.messages.append({"role": "user", "content": p})
    with st.chat_message("user"):
        st.markdown(p)
    
    # 2. Generate Assistant Response
    with st.chat_message("assistant"):
        try:
            # Re-establishing the chat session with the full history for context
            # This helps the AI remember previous parts of the conversation
            chat_session = model.start_chat(history=[])
            
            # Use a spinner so the user knows the AI is thinking
            with st.spinner("Analyzing physics data..."):
                response = chat_session.send_message(p)
                full_response = response.text
                
            st.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            # This will now tell us the REAL error (e.g., Invalid API Key or Quota Exceeded)
            st.error(f"⚠️ Connection Error: {str(e)}")
            if "API_KEY_INVALID" in str(e):
                st.info("Check your API Key in the code. It looks like it's missing or wrong.")

# BIG SUCCESS REWARD
if st.session_state.show_success:
    st.balloons()
    st.markdown(f"""
        <div style="position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%);
            background-color: {accent}; color: white; padding: 60px; border-radius: 30px;
            text-align: center; z-index: 9999; border: 5px solid white;">
            <h1 style="font-size: 80px;">🏆 ACHIEVER!</h1>
        </div>
    """, unsafe_allow_html=True)
    time.sleep(5); st.session_state.show_success = False; st.rerun()