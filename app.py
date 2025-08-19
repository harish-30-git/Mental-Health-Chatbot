from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from responses import get_bot_response

app = Flask(__name__)
CORS(app)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")

    reply, mood, tip = get_bot_response(user_message)
    timestamp = datetime.now().strftime("%I:%M %p")

    return jsonify({
        "reply": reply,
        "time": timestamp,
        "mood": mood,
        "tip": tip
    })

if __name__ == '__main__':
    app.run(debug=True)
