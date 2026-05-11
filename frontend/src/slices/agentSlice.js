import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';

export const runAgent = createAsyncThunk(
  'agent/runAgent',
  async (payload, { rejectWithValue }) => {
    try {
      const res = await fetch('http://localhost:8000/api/agent', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      const data = await res.json();
      if (!res.ok) {
        return rejectWithValue(data?.detail || data?.error || 'Request failed');
      }
      return data;
    } catch (e) {
      return rejectWithValue(e.message);
    }
  }
);

const agentSlice = createSlice({
  name: 'agent',
  initialState: {
    hcp_name: '',
    topic: '',
    prompt: '',
    loading: false,
    error: null,
    response: '',
  },
  reducers: {
    setField(state, action) {
      const { field, value } = action.payload;
      state[field] = value;
    },
    clearResponse(state) {
      state.response = '';
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(runAgent.pending, (state) => {
        state.loading = true;
        state.error = null;
        state.response = '';
      })
      .addCase(runAgent.fulfilled, (state, action) => {
        state.loading = false;
        state.response = action.payload.response;
      })
      .addCase(runAgent.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Request failed';
      });
  },
});

export const { setField, clearResponse } = agentSlice.actions;
export default agentSlice.reducer;

