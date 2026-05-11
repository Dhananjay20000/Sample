import { configureStore } from '@reduxjs/toolkit';
import interactionReducer from './store/interactionSlice.js';

export const store = configureStore({
  reducer: {
    interaction: interactionReducer,
  },
});



