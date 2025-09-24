import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

export default function ResetPassword() {
  const navigate = useNavigate();
  const [token, setToken] = useState('');
  /*
  so URLSearchParams kreirame objekt za da moze da se procita query stringot vo URL za da go izvadime momentalniot token koj e.
  qp.get('token') → extracts the value of token from the query string.

If URL is https://example.com/reset-password?token=abc123, this returns "abc123". I se update-ira token state so vrednosta na tokenot ako postoi
ako ne postoi togas so prazen string za da ne dojde do toa programata da ni crashne
  */
  useEffect(() => {
    const qp = new URLSearchParams(window.location.search);
    setToken(qp.get('token') || '');
  }, []);

  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async e => {
    e.preventDefault();
    if (!token) {
      return setError('Missing reset token.');
    }
    if (password !== confirm) {
      return setError("Passwords don't match.");
    }
    setError('');

    const res = await fetch('/api/auth/reset-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token, password }),
    });

    /*
      porakta sto ke dojde od fetch requestot moze da bide kako niza kade sto bi imalo poveke pricini zosto
      reseting the password ne uspealo. I ako toa e taka togas porakata se pravi kako string za da se pretstavat site problemi
      koi nastanale i zosto istite nastanale. Dokolku ne se prati niza togas koristime samo data.detail za da znaeme koja e taa edna pricina,
      a ako nema nikakva pricina togas imame fallback kako Bad Request. I sekako vo slucai kade JSON fails to parse, togas samo koristime statusText
      odnosno zosto istoto se slucilo (mozebi radi nevaliden token i slicno)
    */

    if (res.ok) {
      return navigate('/login');
    } else {
      let msg = '';
      try {
        const data = await res.json();
        if (Array.isArray(data.detail)) {
          msg = data.detail.map(d => d.msg).join('; ');
        } else {
          msg = data.detail || res.statusText;
        }
      } catch {
        msg = res.statusText;
      }
      setError(msg);
    }
  };

  return (
    <div className="container mt-5" style={{ maxWidth: 400 }}>
      <h2 className="mb-4 text-center">Reset your password</h2>
      {error && <div className="alert alert-danger">{error}</div>}
      <form onSubmit={handleSubmit}>
        <div className="mb-3">
          <label>New password</label>
          <input
            type="password"
            className="form-control"
            value={password}
            onChange={e => setPassword(e.target.value)}
            required
          />
        </div>
        <div className="mb-3">
          <label>Confirm password</label>
          <input
            type="password"
            className="form-control"
            value={confirm} 
            onChange={e => setConfirm(e.target.value)}
            required
          />
        </div>
        <button className="btn btn-primary w-100">Reset Password</button>
      </form>
    </div>
  );
}






