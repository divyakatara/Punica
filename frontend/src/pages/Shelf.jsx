import React, { useState } from 'react';
import { api } from '../api/client.js';
import PageHeader from '../components/layout/PageHeader.jsx';
import AddProduct from '../components/shelf/AddProduct.jsx';
import Jar from '../components/shelf/Jar.jsx';
import ProductSheet from '../components/shelf/ProductSheet.jsx';
import Button from '../components/ui/Button.jsx';
import Card from '../components/ui/Card.jsx';
import { EmptyState, ErrorState, Skeleton } from '../components/ui/Feedback.jsx';
import { useAsync } from '../hooks/useAsync.js';
import { layerRank } from '../utils/routine.js';
import '../styles/shelf.css';

export default function Shelf() {
  const { data: shelf, error, reload, setData } = useAsync(() => api.get('/shelf'), []);
  const [adding, setAdding] = useState(false);
  const [openId, setOpenId] = useState(null);

  const sorted = [...(shelf ?? [])].sort((a, b) => layerRank(a.product.category) - layerRank(b.product.category));
  const groups = [
    ['In use', sorted.filter((e) => e.status === 'active')],
    ['Resting', sorted.filter((e) => e.status !== 'active')],
  ].filter(([, entries]) => entries.length);

  return (
    <>
      <PageHeader eyebrow="Shelfie" title="Your shelf">
        Tap a jar to see what's inside it.
      </PageHeader>
      <div><Button onClick={() => setAdding(true)}>+ Add a product</Button></div>

      {error && <ErrorState error={error} onRetry={reload} />}
      {!shelf && !error && <Skeleton lines={5} />}
      {shelf?.length === 0 && (
        <Card>
          <EmptyState icon="🫙" title="Nothing on the shelf yet">
            Search for a product, snap its label, or type it in.
          </EmptyState>
        </Card>
      )}
      {groups.map(([title, entries]) => (
        <section key={title} aria-label={title}>
          <h2>{title}</h2>
          <ul className="shelf">
            {entries.map((entry) => <Jar key={entry.id} entry={entry} onOpen={setOpenId} />)}
          </ul>
        </section>
      ))}

      <AddProduct open={adding} onClose={() => setAdding(false)} onAdded={(entry) => setData([...shelf, entry])} />
      <ProductSheet
        entry={shelf?.find((e) => e.id === openId)}
        onClose={() => setOpenId(null)}
        onChange={(next) => setData(shelf.map((e) => (e.id === next.id ? next : e)))}
        onRemove={(id) => { setOpenId(null); setData(shelf.filter((e) => e.id !== id)); }}
      />
    </>
  );
}
