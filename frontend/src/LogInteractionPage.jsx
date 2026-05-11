import React, { useState } from "react";

const LogInteraction = () => {

  // AI Chat Messages
  const [messages, setMessages] = useState([]);

  // User Input
  const [input, setInput] = useState("");

  // CRM Form State
  const [crmData, setCrmData] = useState({
    hcpName: "",
    date: "",
    topics: "",
    sentiment: "",
    summary: ""
  });

  // Handle Send
  const handleSend = () => {

    if (!input.trim()) return;

    // Add User Message
    const userMessage = {
      role: "user",
      content: input
    };

    // Fake AI Response (Demo Purpose)
    const aiMessage = {
      role: "assistant",
      content: "Interaction logged successfully."
    };

    setMessages((prev) => [...prev, userMessage, aiMessage]);

    // AUTO-FILL CRM FIELDS
    setCrmData({
      hcpName: "Dr. Smith",
      date: "2026-05-08",
      topics: "Cardiology, Diabetes",
      sentiment: "Positive",
      summary: "Doctor showed interest in follow-up discussion."
    });

    setInput("");
  };

  return (
    <div style={{ padding: "20px", fontFamily: "Arial" }}>

      <h1>Log Interaction</h1>

      {/* CRM FORM */}
      <div
        style={{
          border: "1px solid #ccc",
          padding: "20px",
          borderRadius: "10px",
          marginBottom: "30px"
        }}
      >
        <h2>CRM Interaction Form</h2>

        <div style={{ marginBottom: "10px" }}>
          <label>HCP Name</label>
          <br />
          <input
            type="text"
            value={crmData.hcpName}
            placeholder="e.g. Dr. Smith"
            style={{ width: "100%", padding: "10px" }}
          />
        </div>

        <div style={{ marginBottom: "10px" }}>
          <label>Date</label>
          <br />
          <input
            type="date"
            value={crmData.date}
            style={{ width: "100%", padding: "10px" }}
          />
        </div>

        <div style={{ marginBottom: "10px" }}>
          <label>Topics Discussed</label>
          <br />
          <input
            type="text"
            value={crmData.topics}
            placeholder="Topics"
            style={{ width: "100%", padding: "10px" }}
          />
        </div>

        <div style={{ marginBottom: "10px" }}>
          <label>Sentiment</label>
          <br />
          <input
            type="text"
            value={crmData.sentiment}
            placeholder="Positive / Neutral / Negative"
            style={{ width: "100%", padding: "10px" }}
          />
        </div>

        <div style={{ marginBottom: "10px" }}>
          <label>Summary</label>
          <br />
          <textarea
            value={crmData.summary}
            placeholder="Summary"
            rows="4"
            style={{ width: "100%", padding: "10px" }}
          />
        </div>
      </div>

      {/* AI ASSISTANT */}
      <div
        style={{
          border: "1px solid #ccc",
          padding: "20px",
          borderRadius: "10px"
        }}
      >
        <h2>AI Assistant</h2>

        <div
          style={{
            height: "200px",
            overflowY: "auto",
            border: "1px solid #ddd",
            padding: "10px",
            marginBottom: "10px"
          }}
        >
          {messages.map((msg, index) => (
            <div key={index} style={{ marginBottom: "10px" }}>
              <strong>{msg.role}:</strong> {msg.content}
            </div>
          ))}
        </div>

        <div style={{ display: "flex", gap: "10px" }}>
          <input
            type="text"
            value={input}
            placeholder="Type message..."
            onChange={(e) => setInput(e.target.value)}
            style={{
              flex: 1,
              padding: "10px"
            }}
          />

          <button
            onClick={handleSend}
            style={{
              padding: "10px 20px",
              cursor: "pointer"
            }}
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
};

export default LogInteraction;