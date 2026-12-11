/** "ivy" → "Ivy", "ANNE-MARIE" → "Anne-Marie". Mixed case such as "McKay" is left alone. */
export function properName(name) {
  return name.trim().replace(/\s+/g, ' ').split(/([\s'-])/).map((part) => {
    if (part !== part.toLowerCase() && part !== part.toUpperCase()) return part;
    return part.charAt(0).toUpperCase() + part.slice(1).toLowerCase();
  }).join('');
}
