import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import Login    from './Login';
import Register from './Register';
import ForgotPassword from './ForgotPassword';
import ResetPassword  from './ResetPassword';


import './MainWrapper.css';


export default function MainWrapper({ initialTab }) {
  /*
  useLocation() se koristi za da znaeme momentalno koja ni e patekata vo koja se naogjame, ova dozvoluva
  komponentata da go sinhronizira aktivniot tab so URL pr: /login -> login tab is active
  */
  const location = useLocation();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState(initialTab);

  // sync tab to URL (in case user hits back/forward)
  /*
  useEffect ke se izvrsi sekoj pat kogq nekoja vrednost vo [] ke se promeni znaci ako se promeni lokacijata odnosno pathname
  i ako se promeni initialTab 


  useEffect is used any time you want to run code that has side effects, i.e., something that affects something outside the normal React rendering flow. This includes, but isn’t limited to:
Fetching data from a server (API call) ✅ classic “outside source”
Subscribing to events (window resize, scroll, WebSocket messages) ✅ external source
Updating localStorage or document.title ✅ external effect
Syncing state with something outside React, like the current URL in React Router

location.pathname comes from React Router, which represents the browser’s URL, not React state.

You want to sync your React state (activeTab) with it whenever it changes.

So even though we’re not fetching from a server, it’s still considered a side effect because it interacts with something outside the component itself.
  */
  useEffect(() => {
    switch (location.pathname) {
      case '/login':          setActiveTab('login');  break;
      case '/register':       setActiveTab('register');break;
      case '/forgot-password':setActiveTab('forgot');  break;
      case '/reset-password': setActiveTab('reset');   break;
      default:                setActiveTab(initialTab);break;
    }
  }, [location.pathname, initialTab]);

  const showTabButtons = activeTab === 'login' || activeTab === 'register';

  return (
    
    <div className="main-wrapper d-flex flex-column align-items-center">
      
      {showTabButtons && (
        <div className="tab-buttons mb-4">
          <button
            className={`btn ${activeTab==='login' ? 'btn-primary' : 'btn-outline-primary'} me-2`}
            onClick={() => navigate('/login')}
          >Login</button>
          <button
            className={`btn ${activeTab==='register' ? 'btn-primary' : 'btn-outline-primary'}`}
            onClick={() => navigate('/register')}
          >Register</button>
        </div>
      )}

      <div className="inner-card p-4 shadow-sm w-100">
        {activeTab === 'login'    && <Login />}
        {activeTab === 'register' && <Register />}
        {activeTab === 'forgot'   && <ForgotPassword />}
        {activeTab === 'reset'    && <ResetPassword />}
      </div>
    </div>
  );
}
