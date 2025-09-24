import React, { useState, useEffect } from 'react';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
} from 'recharts';

export default function DetectedSubscriptions() {
  const [subs, setSubs] = useState([]);

  useEffect(() => {
    const token = localStorage.getItem('token');
    fetch('/api/detected-subscriptions', {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(r => r.json())
      .then(setSubs)
      .catch(console.error);
  }, []);

  const data = subs.map(s => ({
    name:       s.subscription.name_subscription,
    amount:     s.amount,
    frequency:  s.frequency,
    first_seen: s.first_seen,
    last_seen:  s.last_seen,
  }));

  const COLORS = ['#8884d8', '#82ca9d', '#ffc658', '#ff8042'];

  const CustomTooltip = ({ active, payload }) => {
    if (!active || !payload || !payload.length) return null;
    const d = payload[0].payload;
    return (
      <div style={{
        background: 'rgba(255,255,255,0.9)',
        border: '1px solid #ccc',
        padding: 8,
        borderRadius: 4,
      }}>
        <strong>{d.name}</strong><br />
        Monthly Spend: {d.amount.toFixed(2)}<br />
        Frequency: {d.frequency}<br />
        First Seen: {d.first_seen}<br />
        Last Seen: {d.last_seen}
      </div>
    );
  };

  return (
    // flex-center the chart container
    <div style={{ display: 'flex', justifyContent: 'center', padding: '1rem' }}>
      {/* make chart fill its parent and center itself */}
      <div style={{ width: '80%', height: 300 }}>
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="amount"
              nameKey="name"
              cx="50%"
              cy="50%"
              outerRadius="80%"
              label={({ name, percent }) =>
                `${name}: ${(percent * 100).toFixed(0)}%`
              }
            >
              {data.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
            <Legend verticalAlign="bottom" height={36} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

