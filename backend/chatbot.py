from db import get_db_connection
import pandas as pd
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# -------------------------------
# TEXT CLEANING FUNCTION
# -------------------------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    return text.strip()

# -------------------------------
# LOAD DATA FROM DATABASE
# -------------------------------
def load_data():
    conn = get_db_connection()
    df = pd.read_sql("SELECT content FROM knowledge_base1", conn)
    conn.close()
    return df

data = load_data()

# -------------------------------
# SPLIT PARAGRAPHS INTO SENTENCES
# -------------------------------
sentences = []

for para in data["content"]:
    parts = re.split(r'[.!?]', para)
    for p in parts:
        p = clean_text(p)
        if len(p.split()) > 3:
            sentences.append(p)

# -------------------------------
# TF-IDF VECTORIZER (STRONG SETUP)
# -------------------------------
vectorizer = TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2),
    min_df=1
)

sentence_vectors = vectorizer.fit_transform(sentences)

# -------------------------------
# CHATBOT RESPONSE FUNCTION
# -------------------------------
def get_response(user_message):
    user_message = clean_text(user_message)
    user_vector = vectorizer.transform([user_message])

    similarities = cosine_similarity(user_vector, sentence_vectors)[0]

    best_score = similarities.max()

    # 🔒 IMPORTANT: Prevent returning first sentence wrongly
    if best_score < 0.15:
        return (
            "I am not fully sure about that. "
            "You can ask about courses, fees, admission, hostel, or placements."
        )

    best_index = similarities.argmax()
    return sentences[best_index]




