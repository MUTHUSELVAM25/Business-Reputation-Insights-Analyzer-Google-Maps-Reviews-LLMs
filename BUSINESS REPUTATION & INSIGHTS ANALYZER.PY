import streamlit as st
import requests
import uuid
import plotly.graph_objects as go

# --- Langflow API config ---
url = "  ----   "
headers = {
    "X-DataStax-Current-Org": " ----- ",
    "Authorization": "Bearer ----   ",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

# --- Theme switch ---
if 'theme' not in st.session_state:
    st.session_state['theme'] = 'dark'

def apply_theme():
    if st.session_state['theme'] == 'dark':
        st.markdown("""
            <style>
            body { background-color: #171923; color: #e0e0e0 !important; }
            .stButton>button { background-color: #1e90ff; color: white; }
            </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <style>
            body { background-color: white; color: #222 !important; }
            .stButton>button { background-color: #007BFF; color: white; }
            </style>
        """, unsafe_allow_html=True)

def switch_theme():
    st.session_state['theme'] = 'light' if st.session_state['theme']=='dark' else 'dark'
    st.experimental_rerun()

# --- Review analysis functions ---
def analyze_review(review_text):
    payload = {
        "output_type": "chat",
        "input_type": "chat",
        "input_value": review_text,
        "session_id": str(uuid.uuid4())
    }
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        if "outputs" in data and len(data["outputs"]) > 0:
            return data["outputs"][0]["outputs"][0]["results"]["message"]["text"]
        else:
            return "No valid output from API."
    except Exception as e:
        return f"Error: {e}"

def extract_info(output_text):
    lower = output_text.lower()
    if "positive" in lower:
        sentiment = "Positive"
    elif "negative" in lower:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    words = [w.strip(",.:-") for w in output_text.split()]
    unique_words = list(dict.fromkeys(words))
    themes = sorted(unique_words, key=len, reverse=True)[:5]
    tips = "Focus on improving staff training and speed." if "slow" in lower else "Maintain service standards!"
    return sentiment, themes, tips

# --- Main UI ---
st.set_page_config(page_title="Review Analyzer", layout="centered")
st.title("Langflow Business Reputation & Insights Analyzer")

review = st.text_area("Paste customer review here:")

if st.button("Analyze Review"):
    output_text = analyze_review(review)
    sentiment, themes, tips = extract_info(output_text)
    sentiment_colors = {"Positive": "#10b981", "Negative": "#ef4444", "Neutral": "#f59e0b"}
    sentiment_emojis = {"Positive": "😊", "Negative": "😞", "Neutral": "😐"}
    st.markdown(
        f"<h2 style='color:{sentiment_colors[sentiment]};'>Sentiment: {sentiment_emojis[sentiment]} {sentiment}</h2>",
        unsafe_allow_html=True
    )

    # Simple chart to show sentiment for single review
    sentiments = ["Positive", "Negative", "Neutral"]
    values = [1 if sentiment=="Positive" else 0, 1 if sentiment=="Negative" else 0, 1 if sentiment=="Neutral" else 0]
    colors = [sentiment_colors[s] for s in sentiments]
    fig = go.Figure(data=[go.Bar(
        x=sentiments,
        y=values,
        marker_color=colors
    )])
    fig.update_layout(title="Sentiment Indicator Chart", height=350, yaxis=dict(title='Detected'))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Top 5 Recurring Themes:")
    st.markdown(", ".join(themes) if themes else "_Not enough data_")
    st.markdown(f"#### Business Improvement Tip:\n:bulb: {tips}")

    with st.expander("Show raw LLM output"):
        st.write(output_text)






