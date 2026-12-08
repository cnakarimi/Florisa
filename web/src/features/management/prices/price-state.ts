export function normalizePrice(text: string) {
  return text.replace(/[۰-۹٠-٩]/g, (digit) => String(digit.charCodeAt(0) & 15));
}

export function parsePrice(text: string): number | null {
  const clean = normalizePrice(text).trim().replace(/\s*تومان$/, "");
  if (!/^\d+$/.test(clean) && !/^\d{1,3}(?:[,٬ \u00a0\u202f]\d{3})+$/.test(clean)) return null;
  const amount = Number(clean.replace(/[,٬ \u00a0\u202f]/g, ""));
  return Number.isSafeInteger(amount) && amount > 0 ? amount : null;
}

export function displayPrice(amount: number) {
  return amount.toLocaleString("fa-IR");
}

export function searchKey(text: string) {
  return text.normalize("NFKC").replace(/ي|ى/g, "ی").replace(/ك/g, "ک")
    .replace(/[\s\u200c\u0640\u064b-\u065f]/g, "");
}

export function editPrice(drafts: Record<string, string>, id: string, value: string, saved: number) {
  const next = { ...drafts };
  if (parsePrice(value) === saved) delete next[id];
  else next[id] = value;
  return next;
}

export function savePrices(saved: Record<string, number>, drafts: Record<string, string>) {
  const next = { ...saved };
  for (const [id, value] of Object.entries(drafts)) {
    const price = parsePrice(value);
    if (price === null) return null;
    next[id] = price;
  }
  return next;
}
