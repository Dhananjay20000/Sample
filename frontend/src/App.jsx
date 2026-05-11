import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { sendChat, setField } from './store/interactionActions';
import { selectInteraction } from './store/interactionSelectors';

function ChatPanel() {
  const dispatch = useDispatch();
  const { threadId, chat, loading } = useSelector(selectInteraction);
  const [message, setMessageLocal] = React.useState('');

  const onSend = () => {
    const trimmed = message.trim();
    if (!trimmed) return;

    // 1. Send message to the AI Agent
    // The AI will now call tools to update the Redux state automatically.
    dispatch(sendChat({ message: trimmed, threadId }));

    // 2. Clear local input
    setMessageLocal('');
  };

  return (
    <div className="card">
      <h2>AI Assistant</h2>

      <div className="chatWindow">
        {(chat || []).map((m, idx) => (
          <div
            key={idx}
            className={m.role === 'user' ? 'msg user' : 'msg ai'}
          >
            <div className="msgBody">{m.content}</div>
          </div>
        ))}
        {loading ? <div className="status">AI is thinking...</div> : null}
      </div>

      <div className="composer">
        <textarea
          value={message}
          onChange={(e) => setMessageLocal(e.target.value)}
          placeholder="e.g., 'Met Dr. Ram today to discuss React integration...'"
          disabled={loading}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              onSend();
            }
          }}
        />

        <button
          onClick={onSend}
          disabled={loading || !message.trim()}
        >
          Send
        </button>
      </div>
    </div>
  );
}

export default function App() {
  const interaction = useSelector(selectInteraction);

  const {
    hcpName,
    date,
    topics,
    sentiment,
    summary,
    error,
  } = interaction;

  return (
    <div className="container">
      <div className="header">
        <h1>CRM HCP Module</h1>
        <p>Intelligent Interaction Logger (AI-Powered)</p>
      </div>

      <div className="layout">
        {/* LEFT PANEL: INTERACTION LOG (READ-ONLY) */}
        <div className="card">
          <div className="card-header">
            <h2>Interaction Log</h2>
            <span className="badge">Read-Only Mode</span>
          </div>

          <div className="grid2">
  <div>
    <label>HCP Name</label>
    <input
      value={hcpName || ''}
      readOnly
      placeholder="Waiting for AI..."
      className="ai-controlled"
    />
  </div>

  {/* TWO BOXES: One for Date, One for Time */}
  <div className="grid2" style={{ gap: '10px' }}>
    <div>
      <label>Date</label>
      <input
        value={date || ''}
        readOnly
        placeholder="DD/MM/YYYY"
        className="ai-controlled"
      />
    </div>
    <div>
      <label>Time</label>
      <input
        value={interaction.time || ''} // Accessing the new time field
        readOnly
        placeholder="HH:mm AM/PM"
        className="ai-controlled"
      />
    </div>
  </div>
</div>

          <div style={{ marginTop: 12 }}>
            <label>Topics Discussed</label>
            {/* Topics Box */}
<input
  value={interaction.topics || ''} // Make sure this matches your state key
  readOnly
  placeholder="AI will extract topics..."
/>
          </div>

          <div style={{ marginTop: 12 }}>
            <label>Sentiment Analysis</label>
            <input
  value={interaction.sentiment || ''} // Make sure this matches your state key
  readOnly
  placeholder="Positive / Neutral / Negative"
/>
          </div>

          <div style={{ marginTop: 12 }}>
            <label>Meeting Summary</label>
            <textarea
              value={summary || ''}
              readOnly
              rows={4}
              placeholder="The AI will generate a summary of your conversation here."
              className="ai-controlled"
            />
          </div>
        </div>

        {/* RIGHT PANEL: CHAT */}
        <ChatPanel />
      </div>

      {error ? (
        <div className="error-banner">
          <strong>Error:</strong> {error}
        </div>
      ) : null}
    </div>
  );
}