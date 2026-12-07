import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

async function request(path, options) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) {
    const message = typeof data.detail === 'string'
      ? data.detail
      : 'Sorğu emal edilmədi. Dəyərləri yoxlayın.';
    throw new Error(message);
  }
  return data;
}

const currency = new Intl.NumberFormat('az-AZ', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

function App() {
  const [cities, setCities] = useState([]);
  const [price, setPrice] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    request('/api/cities', { signal: controller.signal })
      .then(setCities)
      .catch(() => {
        if (!controller.signal.aborted) setError('Şəhərlər yüklənmədi. API-ləri işə salıb səhifəni yeniləyin.');
      });
    return () => controller.abort();
  }, []);

  async function predict(event) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    setPrice(null);
    setError('');
    setBusy(true);
    try {
      const result = await request('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          city: fields.get('city'),
          sqm: Number(fields.get('sqm')),
          bedrooms: Number(fields.get('bedrooms')),
          bathrooms: Number(fields.get('bathrooms')),
        }),
      });
      setPrice(result.priceAzn);
    } catch (failure) {
      setError(failure instanceof SyntaxError ? 'API cavabı oxunmadı.' : failure.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <header><h1>Mənzil qiyməti</h1><p>Şəhər və mənzil göstəriciləri əsasında qiymət proqnozu.</p></header>
      <form onSubmit={predict}>
        <label>Şəhər
          <select name="city" required defaultValue="">
            <option value="" disabled>Şəhər seçin</option>
            {cities.map(city => <option key={city}>{city}</option>)}
          </select>
        </label>
        <label>Sahə (m²)<input name="sqm" type="number" min="0.01" step="0.01" defaultValue="95" required /></label>
        <label>Yataq otaqları<input name="bedrooms" type="number" min="0" defaultValue="3" required /></label>
        <label>Hamam otaqları<input name="bathrooms" type="number" min="1" defaultValue="2" required /></label>
        <button disabled={busy || cities.length === 0}>{busy ? 'Hesablanır…' : 'Predict'}</button>
      </form>
      {error && <p role="alert">{error}</p>}
      <output aria-live="polite">
        {price !== null && <><span>Proqnozlaşdırılan qiymət</span><strong>{currency.format(price)} AZN</strong></>}
      </output>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
