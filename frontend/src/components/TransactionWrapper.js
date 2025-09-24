import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import TransactionForm from './TransactionForm';
import ChartSummary from './ChartSummary';
import DetectedSubscriptions from './DetectedSubscriptions';
import './TransactionWrapper.css';
import AddSubscription from './AddSubscription';

export default function TransactionWrapper() {
  const [activeTab, setActiveTab] = useState('form');
  const navigate = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem('token');      // drop the JWT
    navigate('/login', { replace: true }); // send them back to login
  };

  return (
    
    <div className="transaction-wrapper bg-light p-4">

      <div className="d-flex justify-content-end mb-3">
        <button className="btn btn-outline-danger" onClick={handleLogout}>
          Logout
        </button>
      </div>

      <div className="tab-buttons d-flex justify-content-center mb-4">

        <button
          className={`btn me-2 ${
            activeTab === 'form' ? 'btn-primary' : 'btn-outline-primary'
          }`}
          onClick={() => setActiveTab('form')}
        >
          New Transaction
        </button>

        <button className={`btn me-2 ${
            activeTab === 'add_sub' ? 'btn-primary' : 'btn-outline-primary'
          }`}
          onClick={()=> setActiveTab('add_sub')} > 
          Add Subscription
        </button>
        
        <button
          className={`btn me-2 ${
            activeTab === 'summary' ? 'btn-primary' : 'btn-outline-primary'
          }`}
          onClick={() => setActiveTab('summary')}
        >
          Monthly Summary
        </button>
        <button
          className={`btn ${
            activeTab === 'detected' ? 'btn-primary' : 'btn-outline-primary'
          }`}
          onClick={() => setActiveTab('detected')}
        >
          Detected Subs
        </button>
      </div>

      <div className="inner-card bg-white shadow-sm p-4">

        {activeTab === 'form' && <TransactionForm />}
        {activeTab === 'add_sub' && <AddSubscription />}
        {activeTab === 'summary' && <ChartSummary />}
        {activeTab === 'detected' && <DetectedSubscriptions />}
      </div>
    </div>
  );
}
