// React imports
import React from 'react';
import ReactDOM from 'react-dom/client';

// Main App component and global styles
import App from './App.tsx';
import './index.css';

// TanStack React Query for server-state management
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

// Initialize the QueryClient for caching API data.
const queryClient = new QueryClient();

// Render the application into the 'root' DOM element.
ReactDOM.createRoot(document.getElementById('root')!).render(
  // StrictMode helps find potential problems in the app during development.
  <React.StrictMode>
    {/* Provide the query client to the entire app tree. */}
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>
  </React.StrictMode>,
)