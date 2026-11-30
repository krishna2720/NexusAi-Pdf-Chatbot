import { useState } from "react";
import { askQuestion } from "../services/api";
import Message from "./Message";

function ChatBox({ pdfReady }) {
  const [messages, setMessages] = useState([]);
  const [questionText, setQuestionText] = useState("");
  const [isWaiting, setIsWaiting] = useState(false);

  function handleInputChange(event) {
    setQuestionText(event.target.value);
  }

  async function handleSubmit(event) {
    event.preventDefault();

    const cleanQuestion = questionText.trim();

    if (!cleanQuestion) return;

    const userMessage = {
      role: "user",
      text: cleanQuestion,
      pages: [],
    };

    const updatedMessages = [...messages, userMessage];

    setMessages(updatedMessages);
    setQuestionText("");
    setIsWaiting(true);

    try {
      const data = await askQuestion(cleanQuestion);

      const botMessage = {
        role: "bot",
        text: data.answer,
        pages: data.pages,
      };

      setMessages([...updatedMessages, botMessage]);
    } catch (error) {
      const errorMessage = {
        role: "error",
        text: error.message,
        pages: [],
      };

      setMessages([...updatedMessages, errorMessage]);
    }

    setIsWaiting(false);
  }

  return (
    <div className="card">
      <h2>💬 Chat</h2>

      {!pdfReady && (
        <p className="hint-text">
          Upload a PDF to start chatting.
        </p>
      )}

      <div className="chat-window">
        {messages.length === 0 && pdfReady && (
          <p className="hint-text">
            Ask anything about your uploaded PDF.
          </p>
        )}

        {messages.map((message, index) => (
          <Message
            key={index}
            role={message.role}
            text={message.text}
            pages={message.pages}
          />
        ))}

        {isWaiting && (
          <p className="hint-text">🤖 Thinking...</p>
        )}
      </div>

      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={questionText}
          onChange={handleInputChange}
          placeholder="Ask a question..."
          disabled={!pdfReady || isWaiting}
        />

        <button
          type="submit"
          disabled={!pdfReady || isWaiting}
        >
          {isWaiting ? "..." : "Send"}
        </button>
      </form>
    </div>
  );
}

export default ChatBox;