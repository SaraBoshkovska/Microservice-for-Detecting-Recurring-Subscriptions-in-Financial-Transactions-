import React, { useEffect, useState} from 'react';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

export default function MonthlySummary() {
  const [summary, setSummary] = useState([]);
  const [error, setError]     = useState('');

  useEffect(() => {
    const token = localStorage.getItem('token');
    fetch('/api/transactions/monthly-summary', {
      headers: { Authorization: `Bearer ${token}` }
    })
      .then(res => {
        if (!res.ok) throw new Error(`Server responded ${res.status}`);
        return res.json();
      })
      .then(data => {
        if (Array.isArray(data)) {
          setSummary(data);
        } else {
          console.warn('Unexpected payload for monthly-summary:', data);
          setError('Unexpected data format from server');
        }
      })
      .catch(err => {
        console.error(err);
        setError('Failed to fetch monthly summary');
      });
  }, []);

 
  const labels  = summary.map(item => `Month ${item.month}`);
  const amounts = summary.map(item => item.total_amount);

  return (
    <div className="container mt-5" style={{ maxWidth: 600 }}>
      <h2 className="mb-4 text-center">Monthly Summary</h2>
      {error && <div className="alert alert-danger">{error}</div>}
      {!error && (
        <Bar
          data={{
            labels,
            datasets: [
              {
                label: 'Total Spent',
                data: amounts,
         
              }
            ]
          }}
          options={{
            responsive: true,
            plugins: {
              legend: { position: 'top' },
              title: { display: false }
            }
          }}
        />
      )}
    </div>
  );
}

