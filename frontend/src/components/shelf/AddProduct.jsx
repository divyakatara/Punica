import React, { useState } from 'react';
import { api } from '../../api/client.js';
import { CATEGORIES, PAO_MONTHS } from '../../data/options.js';
import { toISODate } from '../../utils/dates.js';
import Button from '../ui/Button.jsx';
import { Skeleton } from '../ui/Feedback.jsx';
import Input from '../ui/Input.jsx';
import Modal from '../ui/Modal.jsx';
import { useToast } from '../ui/Toast.jsx';
import IngredientList from './IngredientList.jsx';

const TABS = [['search', 'Search'], ['scan', 'Scan label'], ['type', 'Type it in']];
const BLANK = { name: '', brand: '', category: 'other', ingredients_text: '', source: 'manual' };

function SearchTab({ onPick, onTypeInstead }) {
  const [query, setQuery] = useState('');
  const [state, setState] = useState({ loading: false, response: null, error: '' });

  async function search(event) {
    event.preventDefault();
    if (query.trim().length < 2) return;
    setState({ loading: true, response: null, error: '' });
    try {
      setState({ loading: false, response: await api.get(`/products/search?q=${encodeURIComponent(query.trim())}`), error: '' });
    } catch (error) {
      setState({ loading: false, response: null, error: error.message });
    }
  }

  const { loading, response, error } = state;
  return (
    <div className="stack">
      <form className="row" onSubmit={search}>
        <input className="text-input search-input" aria-label="Product or brand name" placeholder="Product or brand…"
          value={query} onChange={(e) => setQuery(e.target.value)} />
        <Button type="submit" size="small" loading={loading}>Search</Button>
      </form>
      <p className="muted">Results come from Open Beauty Facts, a community database. Check them against your label.</p>
      {loading && <Skeleton lines={4} label="Searching" />}
      {error && <p className="field__error" role="alert">{error}</p>}
      {response?.message && <p className="conflict">{response.message}</p>}
      {response && response.results.length === 0 && (
        <p className="muted">
          Nothing found. <button type="button" className="link-button" onClick={() => onTypeInstead({ name: query })}>Type it in instead</button>
        </p>
      )}
      <ul className="results">
        {response?.results.map((product) => (
          <li key={product.id}>
            <span>
              <strong>{product.name}</strong>
              <small>{product.brand}</small>
              {!product.has_ingredients && (
                <span className="badge badge--gold">No ingredient data</span>
              )}
            </span>
            <span className="row">
              {!product.has_ingredients && (
                <Button variant="ghost" size="small"
                  onClick={() => onTypeInstead({ name: product.name, brand: product.brand ?? '', category: product.category })}>
                  Add ingredients
                </Button>
              )}
              <Button variant="secondary" size="small" onClick={() => onPick(product)}>Choose</Button>
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function ScanTab({ onRead }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function upload(event) {
    const [file] = event.target.files;
    event.target.value = '';
    if (!file) return;
    setBusy(true);
    setError('');
    try {
      const form = new FormData();
      form.append('image', file);
      onRead(await api.post('/products/label-scan', form));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="stack">
      <p className="muted">
        Photograph the ingredient list. You will check the text before anything is saved, and the photo is not kept.
      </p>
      <Input label="Label photo (JPEG, PNG or WebP, up to 5 MB)" type="file" accept="image/jpeg,image/png,image/webp"
        onChange={upload} disabled={busy} />
      {busy && <Skeleton lines={3} label="Reading the label" />}
      {error && <p className="field__error" role="alert">{error}</p>}
    </div>
  );
}

function ProductForm({ initial, scan, busy, onSubmit }) {
  const [form, setForm] = useState({ ...BLANK, ...initial });
  const set = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));
  return (
    <form className="stack" onSubmit={(e) => { e.preventDefault(); onSubmit(form); }}>
      {scan?.is_sample && (
        <p className="conflict conflict--high" role="alert">
          <strong>Sample text, not your label.</strong> No AI provider is set up, so this is a demo list. Replace it with
          what is printed on your product.
        </p>
      )}
      {scan && !scan.extracted_text && <p className="conflict">No ingredient list could be read. Type it below.</p>}
      <Input label="Product name" required maxLength={120} value={form.name} onChange={set('name')} />
      <div className="grid grid--2">
        <Input label="Brand" maxLength={120} value={form.brand} onChange={set('brand')} />
        <Input label="Type" as="select" value={form.category} onChange={set('category')}>
          {CATEGORIES.map((c) => <option key={c.value} value={c.value}>{c.label}</option>)}
        </Input>
      </div>
      <Input label="Ingredients" as="textarea" rows={5} maxLength={6000} value={form.ingredients_text}
        onChange={set('ingredients_text')} hint="Paste or type the list, separated by commas." />
      <Button type="submit" block loading={busy} disabled={!form.name.trim()}>
        {scan ? 'This looks right — continue' : 'Continue'}
      </Button>
    </form>
  );
}

function ShelfDetails({ product, busy, onBack, onAdd }) {
  const [details, setDetails] = useState({ opened_on: '', expiry_months: '12', patch_test: false });
  return (
    <form className="stack" onSubmit={(e) => {
      e.preventDefault();
      onAdd({
        product_id: product.id,
        opened_on: details.opened_on || null,
        expiry_months: details.expiry_months ? Number(details.expiry_months) : null,
        patch_test: details.patch_test,
      });
    }}>
      <h3>{product.name}</h3>
      <IngredientList ingredients={product.ingredients} />
      <div className="grid grid--2">
        <Input label="Opened on (optional)" type="date" max={toISODate()} value={details.opened_on}
          onChange={(e) => setDetails({ ...details, opened_on: e.target.value })} />
        <Input label="Good for (after opening)" as="select" value={details.expiry_months}
          onChange={(e) => setDetails({ ...details, expiry_months: e.target.value })}>
          <option value="">Not sure</option>
          {PAO_MONTHS.map((m) => <option key={m} value={m}>{m} months</option>)}
        </Input>
      </div>
      <label className="row">
        <input type="checkbox" checked={details.patch_test}
          onChange={(e) => setDetails({ ...details, patch_test: e.target.checked })} />
        Start as a 7-day patch test
      </label>
      <div className="row">
        <Button type="submit" loading={busy}>Add to my shelf</Button>
        <Button variant="ghost" onClick={onBack}>Back</Button>
      </div>
    </form>
  );
}

export default function AddProduct({ open, onClose, onAdded }) {
  const notify = useToast();
  const [tab, setTab] = useState('search');
  const [draft, setDraft] = useState(null); // prefill for the typed form
  const [scan, setScan] = useState(null);
  const [product, setProduct] = useState(null);
  const [busy, setBusy] = useState(false);

  function reset() {
    setTab('search');
    setDraft(null);
    setScan(null);
    setProduct(null);
  }
  function close() {
    reset();
    onClose();
  }
  function switchTab(next) {
    setTab(next);
    setScan(null);
    setDraft(null);
    setProduct(null);
  }

  async function run(action) {
    setBusy(true);
    try {
      await action();
    } catch (error) {
      notify(error.message, 'error');
    } finally {
      setBusy(false);
    }
  }
  const create = (form) => run(async () => setProduct(await api.post('/products/manual', form)));
  const add = (body) => run(async () => {
    onAdded(await api.post('/shelf', body));
    notify('Added to your shelf 🫙');
    close();
  });

  return (
    <Modal open={open} title="Add a product" onClose={close}>
      {product ? (
        <ShelfDetails product={product} busy={busy} onBack={() => setProduct(null)} onAdd={add} />
      ) : (
        <>
          <div className="tabs" role="tablist" aria-label="Ways to add a product">
            {TABS.map(([key, label]) => (
              <button key={key} type="button" role="tab" aria-selected={tab === key} onClick={() => switchTab(key)}>{label}</button>
            ))}
          </div>
          {tab === 'search' && (
            <SearchTab onPick={setProduct} onTypeInstead={(prefill) => { setDraft(prefill); setTab('type'); }} />
          )}
          {tab === 'scan' && !scan && <ScanTab onRead={setScan} />}
          {tab === 'scan' && scan && (
            <ProductForm scan={scan} busy={busy} onSubmit={create}
              initial={{ ingredients_text: scan.extracted_text, source: 'label_scan' }} />
          )}
          {tab === 'type' && <ProductForm initial={draft} busy={busy} onSubmit={create} />}
        </>
      )}
    </Modal>
  );
}
