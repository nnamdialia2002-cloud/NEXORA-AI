import os
import requests
from flask import Flask, request, jsonify
from google import genai

app = Flask(__name__)

# PRIVATE API KEYS
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY")

# GEMINI CLIENT
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "message": "NEXORA AI backend is running."
    })


@app.route("/chat", methods=["POST"])
def chat():

    if not client:
        return jsonify({
            "error": "Gemini API key is not configured."
        }), 500

    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()

    if not question:
        return jsonify({
            "error": "Please provide a question."
        }), 400

    search_context = ""

    # WEB SEARCH WITH TAVILY
    search_words = [
        "latest", "current", "today",
        "news", "now", "recent",
        "weather", "price"
    ]

    if TAVILY_API_KEY and any(
        word in question.lower()
        for word in search_words
    ):
        try:
            response = requests.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": TAVILY_API_KEY,
                    "query": question,
                    "search_depth": "basic",
                    "max_results": 5
                },
                timeout=30
            )

            response.raise_for_status()
            results = response.json().get("results", [])

            for item in results:
                search_context += (
                    f"\nTitle: {item.get('title', '')}"
                    f"\nContent: {item.get('content', '')}"
                    f"\nURL: {item.get('url', '')}\n"
                )

        except Exception:
            search_context = ""

    # PREPARE GEMINI PROMPT
    prompt = f"""
You are NEXORA AI, a helpful personal AI assistant.

Answer the user's question clearly and accurately.

If web search information is provided, use it
to answer questions about current events.

WEB SEARCH RESULTS:
{search_context}

USER QUESTION:
{question}
"""

    try:
        result = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = result.text or "I couldn't generate a response."

        return jsonify({
            "answer": answer
        })

    except Exception as error:
        return jsonify({
            "error": "NEXORA encountered a problem generating a response."
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
