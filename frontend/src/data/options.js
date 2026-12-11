/** Every stored value and the label shown for it, in one place. */

const list = (entries) => entries.map(([value, label, emoji]) => ({ value, label, emoji }));

export const SKIN_TYPES = list([
  ['oily', 'Oily', '💧'], ['dry', 'Dry', '🌵'], ['combination', 'Combination', '☯️'],
  ['normal', 'Normal', '✨'], ['sensitive', 'Sensitive', '🌿'], ['acne_prone', 'Acne-prone', '🫧'],
  ['dehydrated', 'Dehydrated', '🏜️'], ['not_sure', 'Not sure', '🤷'],
]);
// "aging" and "pores" keep their original stored values.
export const CONCERNS = list([
  ['acne', 'Acne', '🔴'], ['blackheads', 'Blackheads', '⚫'], ['whiteheads', 'Whiteheads', '⚪'],
  ['dryness', 'Dryness', '💨'], ['oiliness', 'Oiliness', '💧'], ['pigmentation', 'Pigmentation', '🌓'],
  ['dark_spots', 'Dark spots', '🟤'], ['acne_scars', 'Acne scars', '🩹'], ['uneven_tone', 'Uneven tone', '🎨'],
  ['dullness', 'Dullness', '🌥️'], ['pores', 'Large pores', '🔬'], ['aging', 'Fine lines', '⏳'],
  ['redness', 'Redness', '🍒'], ['sensitivity', 'Sensitivity', '🌿'], ['dark_circles', 'Dark circles', '🌙'],
  ['puffiness', 'Puffiness', '🎈'], ['tanning', 'Tanning', '☀️'], ['texture', 'Texture', '🧶'],
  ['melasma', 'Melasma', '🗺️'], ['eczema_prone', 'Eczema-prone', '🧴'], ['rosacea_prone', 'Rosacea-prone', '🌹'],
  ['dehydration', 'Dehydration', '🥤'],
]);
export const ROUTINE_TIMES = list([
  ['5min', '5 minutes', '⚡'], ['10min', '10 minutes', '🕐'],
  ['20min', '20 minutes', '🕑'], ['30min', '30+ minutes', '🛁'],
]);
export const ALLERGIES = list([
  ['fragrance', 'Fragrance', '🌸'], ['essential_oil', 'Essential oils', '🍋'], ['paraben', 'Parabens', '🧪'],
  ['sulfate', 'Sulfates', '🫧'], ['drying_alcohol', 'Drying alcohols', '🥃'], ['lanolin', 'Lanolin', '🐑'],
  ['silicone', 'Silicones', '🪩'], ['mineral_oil', 'Mineral oil', '🛢️'], ['coconut_oil', 'Coconut oil', '🥥'],
  ['retinoid', 'Retinoids', '🌙'], ['aha', 'AHAs', '🍇'], ['bha', 'BHAs (salicylic acid)', '🌾'],
  ['benzoyl_peroxide', 'Benzoyl peroxide', '💥'], ['vitamin_c', 'Vitamin C', '🍊'], ['niacinamide', 'Niacinamide', '💎'],
  ['chemical_filter', 'Chemical sunscreen filters', '🕶️'], ['nut_oil', 'Nut oils', '🌰'],
  ['none', 'Nothing I know of', '😌'],
]);
export const SKIN_FACES = list([
  [1, 'Rough', '😣'], [2, 'Not great', '🙁'], [3, 'Okay', '😐'], [4, 'Good', '🙂'], [5, 'Glowing', '🤩'],
]);
export const LEVELS = ['None', 'Mild', 'Moderate', 'Strong'];
export const MOODS = list([
  ['happy', 'Happy', '😊'], ['calm', 'Calm', '😌'], ['tired', 'Tired', '🥱'], ['anxious', 'Anxious', '😟'],
  ['irritable', 'Irritable', '😤'], ['low', 'Low', '🌧️'], ['energised', 'Energised', '⚡'],
]);
export const CYCLE_PHASES = list([
  ['menstrual', 'Period', '🩸'], ['follicular', 'Follicular', '🌱'], ['ovulation', 'Ovulation', '🌕'],
  ['luteal', 'Luteal', '🌘'], ['unknown', 'Not sure', '🤷'],
]);
export const MEALS = list([
  ['breakfast', 'Breakfast'], ['lunch', 'Lunch'], ['dinner', 'Dinner'], ['snacks', 'Snacks'],
]);
export const FOOD_TAGS = list([
  ['dairy', 'Dairy', '🥛'], ['sugar', 'Sugar', '🍰'], ['spicy', 'Spicy', '🌶️'],
  ['fried', 'Fried', '🍟'], ['caffeine', 'Caffeine', '☕'],
]);
export const DIGESTION = list([
  ['normal', 'Normal'], ['bloated', 'Bloated'], ['constipated', 'Constipated'],
  ['loose', 'Loose'], ['acidity', 'Acidity'], ['nausea', 'Nausea'],
]);
export const ENVIRONMENT = list([
  ['pool', 'Pool', '🏊'], ['travel', 'Travel', '✈️'], ['heavy_sun', 'Heavy sun', '☀️'], ['dust', 'Dust', '🌫️'],
  ['new_pillowcase', 'New pillowcase', '🛏️'], ['makeup', 'Makeup worn', '💄'],
]);
export const ZONES = list([
  ['forehead', 'Forehead'], ['nose', 'Nose'], ['left_cheek', 'Left cheek'], ['right_cheek', 'Right cheek'],
  ['chin', 'Chin'], ['jaw', 'Jawline'], ['neck', 'Neck'], ['other', 'Elsewhere'],
]);
export const BREAKOUT_TYPES = list([
  ['whitehead', 'Whitehead'], ['papule', 'Red bump'], ['cystic', 'Deep / cystic'],
  ['irritation', 'Irritation'], ['other', 'Other'],
]);
export const SEVERITIES = ['', 'mild', 'moderate', 'severe'];
export const CATEGORIES = list([
  ['cleanser', 'Cleanser'], ['toner', 'Toner'], ['essence', 'Essence'], ['serum', 'Serum'],
  ['treatment', 'Treatment'], ['eye_cream', 'Eye cream'], ['moisturiser', 'Moisturiser'],
  ['face_oil', 'Face oil'], ['sunscreen', 'Sunscreen'], ['mask', 'Mask'], ['other', 'Other'],
]);

export const labelFor = (options, value) => options.find((o) => o.value === value)?.label ?? value;

// Ingredient classes worth showing as badges; the rest (solvents, thickeners…) stay quiet.
export const CLASS_LABELS = {
  aha: 'AHA', bha: 'BHA', pha: 'PHA', retinoid: 'Retinoid', vitamin_c: 'Vitamin C',
  vitamin_c_derivative: 'Vitamin C derivative', niacinamide: 'Niacinamide', benzoyl_peroxide: 'Benzoyl peroxide',
  azelaic_acid: 'Azelaic acid', sulfur: 'Sulfur', ceramide: 'Ceramide', humectant: 'Hydrator',
  soothing: 'Soothing', peptide: 'Peptide', antioxidant: 'Antioxidant', brightening: 'Brightening',
  fragrance: 'Fragrance', fragrance_allergen: 'Fragrance allergen', essential_oil: 'Essential oil',
  drying_alcohol: 'Drying alcohol', comedogenic: 'May clog pores', sulfate: 'Sulfate', paraben: 'Paraben',
  silicone: 'Silicone', sunscreen_filter: 'UV filter', exfoliant: 'Exfoliant',
};
export const CAUTION_CLASSES = ['fragrance', 'fragrance_allergen', 'essential_oil', 'drying_alcohol', 'comedogenic'];
export const PAO_MONTHS = [3, 6, 9, 12, 18, 24, 36];
export const PATCH_TEST_DAYS = 7;
