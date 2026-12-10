import React from 'react';
import { CAUTION_CLASSES, CLASS_LABELS } from '../../data/options.js';

export default function IngredientList({ ingredients }) {
  if (!ingredients.length) {
    return <p className="muted">No ingredient data for this product, so Punica can't check or learn from it yet.</p>;
  }
  return (
    <ol className="ingredients">
      {ingredients.map((ingredient) => (
        <li key={ingredient.inci_name} className={ingredient.allergy_match ? 'ingredients__flagged' : ''}>
          <span>{ingredient.display_name}</span>
          {ingredient.allergy_match && <span className="badge">You flagged this</span>}
          {ingredient.classes.filter((c) => CLASS_LABELS[c]).map((c) => (
            <span key={c} className={`badge ${CAUTION_CLASSES.includes(c) ? 'badge--gold' : 'badge--green'}`}>
              {CLASS_LABELS[c]}
            </span>
          ))}
        </li>
      ))}
    </ol>
  );
}
