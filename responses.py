import os
import random
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

chat_history = []
conversation_stage = {} 

# Mood-based templates
mood_templates = {
    "positive": [
        "That’s so nice to hear! It really sounds great 🌟",
        "I love the energy in your words 😃",
        "That’s wonderful. Keep that joy alive 💖",
    ],
    "sad": [
        "I hear your pain. That must be tough 💙",
        "Thank you for sharing something so heavy. I’m here for you 🫂",
        "It sounds really hard. You’re not alone ❤️",
    ],
    "angry": [
        "I sense the frustration. That must feel overwhelming 🔥",
        "When you say that, I can tell it matters deeply to you ❤️",
        "It sounds like you’re carrying a lot of anger. I’m listening 👂",
    ],
    "anxious": [
        "I can imagine how anxious that feels when you said that 💜",
        "It sounds overwhelming. Let’s slow down together 🌱",
        "It makes sense why you’d feel on edge 🫂",
    ],
    "neutral": [
        "Thanks for sharing. How are you feeling about it? 🌸",
        "I hear you saying that. Tell me more 💬",
        "When you mention that, it makes me curious — how’s it affecting you?",
    ],
}

# Wellness tips
mood_tips = {
    "positive": [
        "Write down 3 things you’re grateful for today 🌟",
        "Share your good mood with someone you care about 💞",
    ],
    "sad": [
        "Try journaling your thoughts ✍️ — it can feel like a release.",
        "Listening to calming music might help 🎶",
    ],
    "angry": [
        "Take a few deep breaths and count slowly to 10 😮‍💨",
        "Physical activity like stretching or a brisk walk helps 🚶‍♂️",
    ],
    "anxious": [
        "Try the 5-4-3-2-1 grounding exercise 👀👂✋👃👅",
        "Slow, deep breathing can calm your body 🧘",
    ],
    "neutral": [
        "Step outside and notice the sky for a moment 🌤️",
        "Drink some water and stretch a little 🌿",
    ],
}


def detect_mood(text):
    text = text.lower()
    if any(word in text for word in ["sad", "depressed", "upset", "lonely", "down"]):
        return "sad"
    elif any(word in text for word in ["anxious", "nervous", "panic", "worried", "stressed"]):
        return "anxious"
    elif any(word in text for word in ["happy", "grateful", "good", "better", "excited"]):
        return "positive"
    elif any(word in text for word in ["angry", "mad", "frustrated", "annoyed"]):
        return "angry"
    else:
        return "neutral"


def get_bot_response(user_input, user_id="default"):
    global conversation_stage
    chat_history.append({"role": "user", "content": user_input})

    user_input_lower = user_input.lower().strip()

    # Reset conversation if user says bye/exit/quit
    if user_input_lower in ["bye", "goodbye", "exit", "quit"]:
        conversation_stage[user_id] = "start"
        return "Take care 💖 I’ll be here whenever you want to talk again.", "neutral", None

    # Detect mood for guidance
    mood = detect_mood(user_input)
    stage = conversation_stage.get(user_id, "start")

    # Stage 1 → Greeting / mood entry
    if stage == "start":
        if user_input_lower in ["hi", "hello", "hey", "hiii", "hii", "hellooo", "heyyy"]:
            conversation_stage[user_id] = "ask_mood"
            return "Hi there! 💖 How are you feeling today?", "neutral", None
        else:
            conversation_stage[user_id] = "ask_reason"
            return f"I see you’re feeling {mood} today 💭 Want to share what happened?", mood, None

    # Stage 2 → User shares mood
    if stage == "ask_mood":
        conversation_stage[user_id] = "ask_reason"
        return f"I see you’re feeling {mood} today 💭 Want to share what happened?", mood, None

    # Stage 3 → Asking what happened
    if stage == "ask_reason":
        # Detect if user wants to stop
        dont_want = ["don't want to talk", "leave me alone", "stop", "not now", "no thanks"]
        if any(phrase in user_input_lower for phrase in dont_want):
            conversation_stage[user_id] = "paused"
            return "That’s okay 💜 I’ll give you space. I’m here whenever you’re ready to share.", mood, None

        # Detect if user gave only a short reply (like yes/no/ok)
        short_replies = ["yes", "yess", "yeah", "yep", "ok", "okay", "sure", "hmm", "mmm", "mhmm"]
        if user_input_lower in short_replies or len(user_input.split()) < 3:
            # Encourage them to say more (mood-specific follow-up)
            mood_followups = {
                "sad": "I’m sorry you’re feeling this way 💙 What made you feel like this?",
                "angry": "I hear your frustration 🔥 What triggered that for you?",
                "anxious": "That sounds overwhelming 🌱 What’s been on your mind?",
                "neutral": "I hear you 💭 What’s been going on for you?",
                "positive": "That’s great 🌟 What’s been making you feel so good?",
            }
            return mood_followups.get(mood, "Can you tell me more about what made you feel this way?"), mood, None
        else:
            # If user actually shared something meaningful
            conversation_stage[user_id] = "respond_feelings"
            return f"Thanks for telling me. It must feel like: '{user_input}'. How does it feel inside for you?", mood, None

    # Stage 4 → Empathetic + Tip
    if stage == "respond_feelings":
        template = random.choice(mood_templates[mood])
        reply = template.format(msg=user_input)
        conversation_stage[user_id] = "ongoing"
        return reply, mood, random.choice(mood_tips[mood])

    # Stage 5 → Ongoing chats
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a warm and empathetic mental health support chatbot."}
            ] + chat_history,
            max_tokens=150,
            temperature=0.7
        )
        reply = response.choices[0].message.content.strip()
        chat_history.append({"role": "assistant", "content": reply})
        return reply, mood, random.choice(mood_tips[mood])
    except Exception:
        template = random.choice(mood_templates[mood])
        reply = template.format(msg=user_input)
        return reply, mood, random.choice(mood_tips[mood])
