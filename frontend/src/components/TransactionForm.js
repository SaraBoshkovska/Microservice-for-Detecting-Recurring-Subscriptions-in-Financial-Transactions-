import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

export default function TransactionForm() {
  const [subscriptions, setSubscriptions] = useState([]);
  const [selectedSubId,   setSelectedSubId] = useState('');
  const [amount,          setAmount]        = useState('');
  const [date,            setDate]          = useState('');
  const [currency,        setCurrency]      = useState('$');
  const navigate = useNavigate();

  /*
  se prakja GET request do subscription protected route zaedno so tokenot koj dokazuva deka
  userot e avtenticiran odnosno deka e logiran i Authorization headerot e vklucen preku koj se znae
  koj user tocno bara pristap do subscriptions rutata
  */
  useEffect(() => {
    const token = localStorage.getItem('token');

    fetch('/api/subscriptions/', {
      headers: { Authorization: `Bearer ${token}` }
    })
      .then(r => r.json())
      .then(data => {
    
         setSubscriptions(data);
      
  }).catch(console.error);}, []);

  /*
  Sekoj pat koga selectedSubId ke se promeni ke se izvrsi ovoj effect ili dokolku nizata od subscriptions
  se promeni. 
  Se bara odreden subscription i vo odredenite states se zacuvuva vrednosta na toj sub i valutata vo koja se plaka
   */
  useEffect(() => {
    if (!selectedSubId) return;
    const sub = subscriptions.find(s => s.id === selectedSubId);
    if (sub) {
      setAmount(sub.payment.toString());
      setCurrency(sub.currency);
    }
  }, [selectedSubId, subscriptions]);

  const handleSubmit = async e => {
    e.preventDefault();
    const token = localStorage.getItem('token');
    const body = {
      subscription_id: selectedSubId,
      amount:          parseFloat(amount),
      currency,
      transaction_date: date
    };
    /*Content-Type applicatin/json header kazuva na FastAPI deka request body e JSON za da moze FASTAPI da go konvertira
    vo Python objekt */
    const res = await fetch('/api/transactions/', {
      method: 'POST',
      headers: {
        'Content-Type':  'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify(body)
    });

    if (res.ok) {
      navigate('/dashboard');
    } else {
      const err = await res.json().catch(() => ({}));
      alert('Failed to create: ' + (err.detail || res.statusText));
    }
  };

  return (
    <div className="container mt-2" style={{ maxWidth: 500 }}>
      <h2 className="mb-4">New Transaction</h2>
      <form onSubmit={handleSubmit}>
   
        <div className="mb-3">
          <label className="form-label">Subscription</label>
          <select
            className="form-select"
            value={selectedSubId}
            onChange={e => setSelectedSubId(e.target.value)}
            required
          >
            <option value="">Choose…</option>
            {subscriptions.map(s => (
              <option key={s.id} value={s.id}>
                {s.name_subscription}
              </option>
            ))}
          </select>
        </div>


        <div className="mb-3">
          <label className="form-label">Amount</label>
          <input
            type="number"
            step="0.01"
            className="form-control"
            value={amount}
            onChange={e => setAmount(e.target.value)}
            required
          />
        </div>

        <div className="mb-3">
          <label className="form-label">Currency</label>
          <select
            className="form-select"
            value={currency}
            onChange={e => setCurrency(e.target.value)}
            required
          >
            <option value="$">USD ($)</option>
            <option value="€">EUR (€)</option>
            <option value="¥">JPY (¥)</option>
            <option value="£">GBP (£)</option>
          </select>
        </div>


        <div className="mb-3">
          <label className="form-label">Date</label>
          <input
            type="date"
            className="form-control"
            value={date}
            onChange={e => setDate(e.target.value)}
            required
          />
        </div>

        <button type="submit" className="btn btn-primary w-100">
          Save
        </button>
      </form>
    </div>
  );
}


