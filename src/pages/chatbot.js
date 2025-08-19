import React, { useState, useEffect, useRef } from "react";
import axios from "axios";
import "./chatbot.css";

function Chatbot() {
  const [messages, setMessages] = useState([]);
  const [userInput, setUserInput] = useState("");
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    if (userInput.trim() === "") return;

    const newMessage = {
      sender: "user",
      text: userInput,
      time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      emoji: "",
    };

    setMessages((prev) => [...prev, newMessage]);
    setUserInput("");

    try {
      const res = await axios.post("http://127.0.0.1:5000/chat", { message: userInput });

      const botMessage = {
        sender: "bot",
        text: res.data.reply,
        mood: res.data.mood,
        tip: res.data.tip,
        time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        emoji:
          res.data.mood === "sad"
            ? "😢"
            : res.data.mood === "anxious"
            ? "😟"
            : res.data.mood === "positive"
            ? "😊"
            : res.data.mood === "angry"
            ? "😠"
            : "😐",
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error("Error fetching bot response:", error);
      const botError = {
        sender: "bot",
        text: "Sorry, something went wrong. Please try again later.",
        mood: "neutral",
        tip: null,
        time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        emoji: "⚠️",
      };
      setMessages((prev) => [...prev, botError]);
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter") {
      sendMessage();
    }
  };

  return (
    <div className="chatbot-container">
      <div className="chat-box">
        {/* Fixed Header */}
        <div className="chat-header">SoulSync 💬</div>

        {/* Scrollable Messages */}
        <div className="chat-messages">
          {messages.map((msg, index) => (
            <div key={index} className={`message ${msg.sender}`}>
              <div className="message-bubble">{msg.text}</div>
              <div className="message-info">
                {msg.time} {msg.emoji}
              </div>
              {msg.sender === "bot" && msg.tip && (
                <div className="tip">💡 {msg.tip}</div>
              )}
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="chat-input">
          <input
            type="text"
            placeholder="Type a message"
            value={userInput}
            onChange={(e) => setUserInput(e.target.value)}
            onKeyPress={handleKeyPress}
          />
          <button className="send-btn" onClick={sendMessage}>➤</button>
          <button className="clear-btn" onClick={clearChat}>🗑️</button>
        </div>
      </div>
    </div>
  );
}

export default Chatbot;
