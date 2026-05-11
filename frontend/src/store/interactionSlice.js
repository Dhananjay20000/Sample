import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

export const sendChat = createAsyncThunk(
  'interaction/sendChat',
  async ({ message, threadId }, { rejectWithValue }) => {
    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, thread_id: threadId }),
      });
      if (!response.ok) throw new Error('Backend failed');
      return await response.json();
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    chat: [], hcpName: '', topics: '', sentiment: '', summary: '', 
    date: '', time: '', loading: false, error: null
  },
  reducers: {
    setField: (state, action) => { state[action.payload.field] = action.payload.value; }
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChat.pending, (state) => { state.loading = true; })
      .addCase(sendChat.fulfilled, (state, action) => {
        state.loading = false;
        state.chat = action.payload.chat_history;
        
        const res = action.payload.tool_results;
        if (res) {
          // MAP PYTHON SNAKE_CASE TO REACT CAMELCASE
          state.hcpName = res.hcp_name || '';
          state.sentiment = res.sentiment || '';
          state.summary = res.summary || '';
          state.date = res.date || '';
          state.time = res.time || '';
          state.topics = Array.isArray(res.topics) ? res.topics.join(', ') : (res.topics || '');
        }
      })
      .addCase(sendChat.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  },
});

export const { setField } = interactionSlice.actions;
export default interactionSlice.reducer;