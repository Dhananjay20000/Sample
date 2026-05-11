import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

// 1. The Async Thunk to talk to your FastAPI backend
export const sendChat = createAsyncThunk(
  'interaction/sendChat',
  async ({ message, threadId }, { rejectWithValue }) => {
    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, thread_id: threadId }),
      });

      if (!response.ok) throw new Error('Failed to connect to backend');
      
      const data = await response.json();
      return data; // This contains { chat_history, tool_results }
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

const initialState = {
  threadId: `thread_${Date.now()}`,
  chat: [],
  hcpName: '',
  date: '',
  time: '',
  topics: '',
  sentiment: '',
  summary: '',
  loading: false,
  error: null,
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    setField: (state, action) => {
      const { field, value } = action.payload;
      state[field] = value;
    },
    clearError: (state) => {
      state.error = null;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChat.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(sendChat.fulfilled, (state, action) => {
        state.loading = false;
        
        // Update the Chat History
        state.chat = action.payload.chat_history || [];

        // UPDATE THE BOXES: Map tool results from backend to frontend state
        const results = action.payload.tool_results;
        if (results) {
          state.hcpName = results.hcp_name || '';
          state.date = results.date || '';
          state.time = results.time || '';
          state.sentiment = results.sentiment || '';
          state.summary = results.summary || results.response || '';
          
          // CRITICAL: Convert Topics Array to a comma-separated string for the UI
          if (Array.isArray(results.topics)) {
            state.topics = results.topics.join(', ');
          } else {
            state.topics = results.topics || '';
          }
        }
      })
      .addCase(sendChat.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'An unknown error occurred';
      });
  },
});

export const { setField, clearError } = interactionSlice.actions;
export default interactionSlice.reducer;