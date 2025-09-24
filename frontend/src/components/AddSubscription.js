import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

export default function AddSubscription(){

    const [sub_name, setSubscriptionName] = useState("");
    const [price, setPrice] = useState('');
    const [currency, setCurrency] = useState('$')
    const [category, setCategory] = useState([]);
    const [categoryIds, setCategoryIds] = useState([]);
    const navigate = useNavigate();

    useEffect(() => {

        const token = localStorage.getItem('token');

        fetch('/api/categories/',{
            headers: { Authorization: `Bearer ${token}` }
        }).then(
            r => r.json()
        ).then(
            data => {setCategory(data)}
        )
    }, []);

    const handleSubmit = async e => {
        e.preventDefault();
        const token = localStorage.getItem("token");
        const body = {
            name : sub_name,
            payment :  Number(price),
            currency,
            categories : categoryIds
        };

        const res = await fetch("/api/subscriptions/", {
        method:'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(body)

    });

        if(res.ok){
            navigate("/dashboard")
        }
        else{
            const err = await res.json().catch(() => ({}));
            alert('Failed to create: ' + (err.detail || res.statusText));
        }
    };

    const handleChange = (e) => {
        const values = Array.from(e.target.selectedOptions, opt => opt.value);
        setCategoryIds(values);
    };

    const selectedCats = category.filter(c => categoryIds.includes(c.id));

    const removeCategory = (id) => {
        setCategoryIds((prev) => prev.filter((x) => x !== id));
    };

    
    console.log(category)
    return(
         <div className="container mt-2" style={{ maxWidth: 500 }}>
      <h2 className="mb-4">New Subscription</h2>
      <form onSubmit={handleSubmit}>
        <div className="mb-3">
            <label className="form-label">Subscription Name</label>
            <input className="form-control" value={sub_name} onChange={e => setSubscriptionName(e.target.value)} required></input>
        </div>
        <div className="mb-3">
            <label className="form-label">Price</label>
            <input className="form-control" type="number" value={price} onChange={e => setPrice(e.target.value)} required></input>
        </div>
                <div className="mb-3">
            <label className="form-label" type="number">Currency</label>
            <select className="form-select" value={currency} onChange={e => setCurrency(e.target.value)} required>
              
            <option value="$">USD ($)</option>
            <option value="€">EUR (€)</option>
            <option value="¥">JPY (¥)</option>
            <option value="£">GBP (£)</option>
                
            </select>
        </div>
        <div className="mb-3">
            <label className="form-label">Category</label>
            <select className="form-select" multiple value={categoryIds} size={3} onChange={handleChange}>
                {category.map(c => (
                    <option key={c.id} value={c.id}>{c.name_category}</option>
                ))}
            </select>
        </div>
        <div className="mt-2 p-2 border rounded bg-light">
            {selectedCats.length === 0 ? (
                <span className="text-muted">No categories selected</span>
            ) : (
                <div className="d-flex flex-wrap gap-2">
                    {selectedCats.map(c => (
                        <span key={c.id} className="badge text-bg-secondary">
                            {c.name_category}
                            <button type="button" className="btn-close btn-close-white btn-sm ms-2 align-middle" onClick={() => removeCategory(c.id)}>
                            </button>
                        </span>
                    ))}
                </div>
            )}
        </div>
       
        <button type="submit" className="btn btn-primary w-100 mt-3">
          Save
        </button>
      </form>
      </div>
    )
}