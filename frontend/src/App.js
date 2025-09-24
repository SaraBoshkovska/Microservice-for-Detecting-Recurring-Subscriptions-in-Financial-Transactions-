// src/App.js
import React from 'react';
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from 'react-router-dom';

import MainWrapper from './components/MainWrapper';
import TransactionWrapper from './components/TransactionWrapper';



function PrivateRoute({ children }) {
  const token = localStorage.getItem('token');
  return token
    ? children
    : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <BrowserRouter>

      <Routes>
        {/* Public routes */}
        <Route path="/login"          element={<MainWrapper initialTab="login" />} />
        <Route path="/register"       element={<MainWrapper initialTab="register" />} />
        <Route path="/forgot-password"element={<MainWrapper initialTab="forgot" />} />
        <Route path="/reset-password" element={<MainWrapper initialTab="reset" />} />

        {/* Protected “dashboard” */}
        <Route
          path="/dashboard/*"
          element={
            <PrivateRoute>
              <TransactionWrapper />
            </PrivateRoute>
          }
        />

        {/* Redirect root (/) */}
        <Route
          path="/"
          element={
            localStorage.getItem('token')
              ? <Navigate to="/dashboard" replace />
              : <Navigate to="/login" replace />
          }
        />

        {/* Catch-all: send back to root logic */}
        <Route
          path="*"
          element={
            localStorage.getItem('token')
              ? <Navigate to="/dashboard" replace />
              : <Navigate to="/login" replace />
          }
        />
      </Routes>
    </BrowserRouter>
  );
}


