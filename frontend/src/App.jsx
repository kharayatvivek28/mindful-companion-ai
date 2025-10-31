import React, { useState, useRef, useEffect } from "react";

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: "ai",
      text: `Hello! I'm here to offer support, coping strategies, and helpful tips. How can I help you feel better today?`,
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const messagesEndRef = useRef(null);

  // Auto-scroll chat to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Handle message send
  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMsg = { role: "user", text: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setError("");
    setLoading(true);

    try {
      // 🔗 Connect to FastAPI backend
      const response = await fetch("http://127.0.0.1:8000/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: input }),
      });

      if (!response.ok) throw new Error(`HTTP ${response.status}`);

      const data = await response.json();
      const aiMsg = { role: "ai", text: data.content };
      setMessages((prev) => [...prev, aiMsg]);
    } catch (err) {
      console.error(err);
      setError(
        "⚠️ Unable to connect to the backend. Please ensure FastAPI is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 to-green-100 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl bg-white rounded-3xl shadow-2xl overflow-hidden flex flex-col">
        {/* Header */}
        <header className="bg-indigo-600 text-white p-6 shadow-lg">
          <h1 className="text-3xl font-bold">🧠 Mindful Companion AI</h1>
          <p className="text-sm opacity-90 mt-1">
            Your safe space for reflection, support, and calm conversations.
          </p>
        </header>

        {/* Chat Messages */}
        <main className="flex-grow p-6 space-y-4 overflow-y-auto" id="messages">
          {messages.map((msg, index) => (
            <div
              key={index}
              className={`flex ${
                msg.role === "user" ? "justify-end" : "justify-start"
              }`}
            >
              <div
                className={`p-3 shadow-md max-w-[80%] ${
                  msg.role === "user"
                    ? "bg-indigo-600 text-white rounded-2xl rounded-br-sm"
                    : "bg-white text-gray-800 border border-gray-200 rounded-2xl rounded-bl-sm"
                }`}
              >
                {msg.role === "ai" && (
                  <p className="font-semibold text-indigo-600 mb-1">
                    Mindful AI:
                  </p>
                )}
                <p>{msg.text}</p>
              </div>
            </div>
          ))}

          {/* Typing indicator */}
          {loading && (
            <div className="flex justify-start">
              <div className="p-3 bg-white border border-gray-200 rounded-2xl shadow-md flex items-center space-x-2">
                <span className="font-semibold text-indigo-600">
                  Mindful AI:
                </span>
                <div className="flex space-x-1">
                  <span className="block w-2 h-2 bg-indigo-600 rounded-full animate-bounce"></span>
                  <span className="block w-2 h-2 bg-indigo-600 rounded-full animate-bounce delay-150"></span>
                  <span className="block w-2 h-2 bg-indigo-600 rounded-full animate-bounce delay-300"></span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </main>

        {/* Error Box */}
        {error && (
          <div className="bg-red-100 text-red-700 text-sm font-medium text-center py-2">
            {error}
          </div>
        )}

        {/* Input Field */}
        <form
          onSubmit={sendMessage}
          className="p-4 border-t border-gray-200 flex items-center space-x-3 bg-white"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask for advice, tips, or share how you feel..."
            className="flex-grow p-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-indigo-400 focus:outline-none"
          />
          <button
            type="submit"
            disabled={loading}
            className="bg-indigo-600 text-white p-3 rounded-xl font-semibold hover:bg-indigo-700 transition shadow-md disabled:opacity-50"
          >
            {loading ? "..." : "Send"}
          </button>
        </form>

        <p className="text-xs text-gray-500 text-center py-2">
          ⚠️ This is an AI-based prototype and not a substitute for professional
          medical advice.
        </p>
      </div>
    </div>
  );
}
