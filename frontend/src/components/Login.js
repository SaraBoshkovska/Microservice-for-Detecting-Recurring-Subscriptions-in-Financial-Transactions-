import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const navigate = useNavigate();

  /*
  handleSubmit cuva funkcija koja e asihrona(moze da koristi await za da se pauzira dodeka vetuvanjeto ne se ispolni)
  async e => e e event objektot sto se prakja pri form submission
  e.preventDefault() go stopira web prelistuvacot da napravi full page reload i pojava na samite podatoci vo URL (action).
  Taka sto ova preventDefault mu dozvoluva na React da se pogrizi za popolnetata forma koristejki JavaScript za da mozhe da se isprati
  form data do API-to koristejki fetch i da se updejtira user interfaceot bez da se reload-ne stranata
  */
  const handleSubmit = async e => {
    e.preventDefault();

    // Build the form‐encoded body
    /*
    Zatoa sto sistemot mi e baziran na JWT avtentikacija, se pravi ovoj form-encoded body za da mozhe
    istiot da bide praten kako URL enkodiran query string, kako na pr (username=john&password=123) a ne kako JSON, zatoa sto JWT sistemite razbiraat
    takov format.

    */
    const form = new URLSearchParams({
      grant_type: 'password',
      username:   email,
      password:   password,
    });

    // Send the login request
    /*
    POST se koristi za prakanje na data bezbedno i za performansa na operacii sto menuvaat state
    Za razlika od GET, POST prakja data vo body ne vo URL.
    formata se pravi vo string za da se prati vo korektniot format koj go ocekuva jwt.
    '/api/auth/jwt/login' => ova nema nikakva vrska so FastAPI folder strukturata, tuku ova vaka se pisuva (so 'api' napred),
    za backend endpoints. Za da moze da se razdelat API rutite od frontend rutite. Taka sto vo configuraciskiot file (nginx.conf)
    imam postaveno proxy setup kade sto API baranjata ke se prakjaat na lokacija /api/ odnosno na proxy_pass http://backend:8000/, taka sto Nginx 
    posle go otstranuva /api/ od patekata  i go prakja do lokacijata odnosno do http://backend:8000/.
    ! http://backend:8000/ => backend se vika docker conatinerot na backendot
    */
    const res = await fetch('/api/auth/jwt/login', {
      method:  'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body:    form.toString(),
    });

    // Parse the JSON exactly once
    /*
    Sometimes, .json() can fail:
    If the response body is empty. If the server returns invalid JSON.
    .catch(() => ({})) ensures that if parsing fails, you don’t get an unhandled exception, and instead data becomes an empty object {}.
    This prevents your app from crashing when res.json() fails.
    */
    const data = await res.json().catch(() => ({}));


    if (!res.ok) {
      // Show the real error from the server
      alert(`Login failed: ${JSON.stringify(data)}`);
      return;
    }

    // Extract the token and redirect
    /*
    se cuva tokenot vo local Storage za da mozhe da go zacuvame pri page reload. Odnosno, serverot dava JWT access token sto
    dokazuva deka user-ot e avtenticiran i so toa mu dava access do odredeni protected endpoints kako /transactions i slicno. Ova go 
    napraviv so cel da ne mora korisnikot postojano da se logira za da pristapi do odredenite endpoints.
    */
    const token = data.access_token ?? data.token ?? data.accessToken;
    if (!token) {
      console.error('⚠️ no token in response!', data);
      return;
    }
    localStorage.setItem('token', token);
    navigate('/dashboard');
  };

  return (
    <form onSubmit={handleSubmit} className="mx-auto" style={{ maxWidth: 400 }}>
      <h4 className="text-center mb-4">Please Sign In</h4>

      <div className="mb-3">
        <label className="form-label">Email</label>
        {/*  value i onChange rabotat zaedno za inputot da bide kontroliran (da ne go menadzira browserot),
         zaedno so niv, vrednosta na inputot e sekogas synced so React state. Primer: User types 'a' onChange fires setEmail('a')
         , state ke se promeni -> komponentata ke se re-renderne i value ke stane "a" */}
        
        <input
          name="email"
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
          name="password"
          type="password"
          className="form-control"
          value={password}
          onChange={e => setPassword(e.target.value)}
          required
        />
      </div>

      <div className="mb-3 text-end">
        <Link to="/forgot-password" className="small">
          Forgot password?
        </Link>
      </div>

      <button type="submit" className="btn btn-primary w-100">
        Login
      </button>
    </form>
  );
}


