import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';

export default function ForgotPassword() {
  const [email, setEmail]     = useState('');
  const [sent, setSent]       = useState(false);
  const navigate              = useNavigate();

  const handleSubmit = async e => {
    e.preventDefault();
    // send form-urlencoded to your FastAPI route
    const res = await fetch('/api/auth/forgot-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json'  },
      body: JSON.stringify({ email }),
    });

    if (res.ok) {
      setSent(true);
    } else {
      alert('Something went wrong.');
    }
  };

  if (sent) {
    return (
      <div className="container mt-5">
        <h4>Check your inbox!</h4>
        <p>
          If that email exists, you’ll receive a reset link shortly.
        </p>
        <button
          className="btn btn-secondary"
          onClick={() => navigate('/login')}
        >
          Back to Login
        </button>
      </div>
    );
  }

  return (
    <div className="container mt-5" style={{ maxWidth: 400 }}>
      <h4 className="mb-4">Reset your password</h4>
      <form onSubmit={handleSubmit}>
        <div className="mb-3">
          <label className="form-label">Enter your email</label>
          <input
            type="email"
            className="form-control"
            value={email}
            onChange={e => setEmail(e.target.value)}
            required
          />
        </div>
        <button type="submit" className="btn btn-primary w-100">
          Send reset link
        </button>
      </form>
      <div className="mt-3 text-center">
        <Link to="/login">← Back to Login</Link>
      </div>
    </div>
  );
}
