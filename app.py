import streamlit as st
import google.generativeai as genai
import plotly.graph_objects as go
import os
from dotenv import load_dotenv

load_dotenv()

@st.cache_resource
def load_model():
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    return genai.GenerativeModel("gemini-2.5-flash")

model = load_model()

st.set_page_config(page_title="Mood Analyzer", page_icon="🧠")
st.title("🧠 AI Mood Analyzer")
st.write("Answer a few questions and AI will analyze your mood!")

questions = [
    {
        "question": "How was your day overall?",
        "options": [
            "Amazing, couldn't be better! 😊",
            "Pretty good overall 🙂",
            "Just okay, nothing special 😐",
            "Not great, quite difficult 😔",
            "Terrible, worst day ever 😢"
        ]
    },
    {
        "question": "How is your energy level right now?",
        "options": [
            "Very high, feeling energetic! ⚡",
            "Good, feeling active 💪",
            "Moderate, neither tired nor energetic 😐",
            "Low, feeling tired 😴",
            "Exhausted, no energy at all 🪫"
        ]
    },
    {
        "question": "How do you feel about your social connections today?",
        "options": [
            "Great! Connected with loved ones 💖",
            "Good, had some nice interactions 😊",
            "Neutral, normal day socially 😐",
            "Bit lonely, missing people 😔",
            "Very isolated and alone 😢"
        ]
    },
    {
        "question": "How is your stress level today?",
        "options": [
            "No stress at all, very calm 😌",
            "Minimal stress, manageable 🙂",
            "Moderate stress 😐",
            "High stress, feeling overwhelmed 😰",
            "Extremely stressed 😫"
        ]
    },
    {
        "question": "How do you feel about tomorrow?",
        "options": [
            "Very excited and optimistic! 🌟",
            "Looking forward to it 😊",
            "Neutral, just another day 😐",
            "A bit anxious 😟",
            "Dreading it 😨"
        ]
    }
]

if "current_question" not in st.session_state:
    st.session_state.current_question = 0
if "answers" not in st.session_state:
    st.session_state.answers = []
if "show_result" not in st.session_state:
    st.session_state.show_result = False

if not st.session_state.show_result:
    current = st.session_state.current_question
    total = len(questions)

    st.progress(current / total)
    st.write(f"Question {current + 1} of {total}")

    if current < total:
        q = questions[current]
        st.subheader(q["question"])

        for option in q["options"]:
            if st.button(option, key=option):
                st.session_state.answers.append({
                    "question": q["question"],
                    "answer": option
                })
                st.session_state.current_question += 1

                if st.session_state.current_question >= total:
                    st.session_state.show_result = True
                st.rerun()

else:
    st.subheader("Analyzing your mood... 🤖")

    answers_text = "\n".join([
        f"Q: {a['question']}\nA: {a['answer']}"
        for a in st.session_state.answers
    ])

    prompt = f"""You are an expert mental wellness analyst.
Based on these answers from the user, provide a detailed mood analysis:

{answers_text}

Please provide:
1. Overall Sentiment (Positive/Neutral/Negative)
2. Mood Score (1-10, where 10 is best)
3. Energy Level (High/Medium/Low)
4. Stress Level (High/Medium/Low)
5. Brief Analysis (2-3 sentences)
6. Three helpful recommendations

Format your response exactly like this:
SENTIMENT: [value]
MOOD_SCORE: [number]
ENERGY: [value]
STRESS: [value]
ANALYSIS: [your analysis]
RECOMMENDATIONS:
- [recommendation 1]
- [recommendation 2]
- [recommendation 3]"""

    with st.spinner("AI is analyzing your mood... 🧠"):
        response = model.generate_content(prompt)
        result = response.text

    lines = result.strip().split('\n')
    data = {}
    recommendations = []
    in_recommendations = False

    for line in lines:
        if line.startswith("SENTIMENT:"):
            data["sentiment"] = line.replace("SENTIMENT:", "").strip()
        elif line.startswith("MOOD_SCORE:"):
            data["mood_score"] = float(line.replace("MOOD_SCORE:", "").strip())
        elif line.startswith("ENERGY:"):
            data["energy"] = line.replace("ENERGY:", "").strip()
        elif line.startswith("STRESS:"):
            data["stress"] = line.replace("STRESS:", "").strip()
        elif line.startswith("ANALYSIS:"):
            data["analysis"] = line.replace("ANALYSIS:", "").strip()
        elif line.startswith("RECOMMENDATIONS:"):
            in_recommendations = True
        elif in_recommendations and line.startswith("-"):
            recommendations.append(line.replace("-", "").strip())

    sentiment_emoji = "😊" if data.get("sentiment") == "Positive" else "😢" if data.get("sentiment") == "Negative" else "😐"

    st.success("Analysis Complete!")
    st.subheader(f"Your Mood Report {sentiment_emoji}")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Overall Mood", data.get("sentiment", "N/A"))
    with col2:
        st.metric("Mood Score", f"{data.get('mood_score', 0)}/10")
    with col3:
        st.metric("Energy", data.get("energy", "N/A"))
    with col4:
        st.metric("Stress", data.get("stress", "N/A"))

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=data.get("mood_score", 5),
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Mood Score"},
        gauge={
            'axis': {'range': [0, 10]},
            'bar': {'color': "green"},
            'steps': [
                {'range': [0, 3], 'color': "#ffcccc"},
                {'range': [3, 7], 'color': "#ffffcc"},
                {'range': [7, 10], 'color': "#ccffcc"}
            ]
        }
    ))
    st.plotly_chart(fig)

    st.subheader("📊 Analysis")
    st.write(data.get("analysis", ""))

    st.subheader("💡 Recommendations")
    for rec in recommendations:
        st.write(f"• {rec}")

    if st.button("🔄 Take Assessment Again"):
        st.session_state.current_question = 0
        st.session_state.answers = []
        st.session_state.show_result = False
        st.rerun()