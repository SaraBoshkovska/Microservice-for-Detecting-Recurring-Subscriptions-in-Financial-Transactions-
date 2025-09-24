import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function Register() {
  const [firstName, setFirstName] = useState('');
  const [lastName,  setLastName]  = useState('');
  const [email,     setEmail]     = useState('');
  const [password,  setPassword]  = useState('');
  const navigate = useNavigate();

  const handleSubmit = async e => {
    e.preventDefault();
    const body = JSON.stringify({
      first_name: firstName,
      last_name:  lastName,
      email,
      password
    });

    /*
    fetch vrakja a Promise, ne vistinski response. Pa bez await, ke dobieme pending Promise
    a ne rezultatot.
    const res = ...

Stores the response object (an instance of Response) in res.

This object contains information like:

res.ok → Was the request successful?

res.status → HTTP status code (e.g., 200, 400, 500)

res.json() → A Promise to get the actual response data.
    */

    const res = await fetch('/api/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: body
    });

    if (res.ok) {
      navigate('/login');
    } else {
      const err = await res.json().catch(() => ({}));
      alert('Registration failed: ' + (err.detail || res.statusText));
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <h4 className="text-center mb-4">Create Account</h4>

      <div className="mb-3">
        <label className="form-label">First Name</label>
        <input
          className="form-control"
          value={firstName}
          onChange={e => setFirstName(e.target.value)}
          required
        />
      </div>

      <div className="mb-3">
        <label className="form-label">Last Name</label>
        <input
          className="form-control"
          value={lastName}
          onChange={e => setLastName(e.target.value)}
          required
        />
      </div>

      <div className="mb-3">
        <label className="form-label">Email</label>
        <input
          type="email"
          className="form-control"
          value={email}
          onChange={e => setEmail(e.target.value)}
          required
        />
      </div>

      <div className="mb-3">
        <label className="form-label">Password</label>
        <input
          type="password"
          className="form-control"
          value={password}
          onChange={e => setPassword(e.target.value)}
          required
        />
      </div>

      <button type="submit" className="btn btn-primary w-100">Register</button>
    </form>
  );
}




