// Thinnest to thickest, sunscreen last in the morning.
const LAYER_ORDER = [
  'cleanser', 'toner', 'essence', 'serum', 'treatment', 'eye_cream',
  'moisturiser', 'face_oil', 'other', 'mask', 'sunscreen',
];

export const layerRank = (category) => LAYER_ORDER.indexOf(category);

/** Active shelf entries for a slot, in a sensible application order. */
export function stepsForSlot(shelf, slot) {
  return shelf
    .filter((entry) => entry.status === 'active')
    .filter((entry) => slot === 'am' || entry.product.category !== 'sunscreen')
    .sort((a, b) => layerRank(a.product.category) - layerRank(b.product.category));
}
