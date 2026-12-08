export const categories = ["گل شاخه‌ای", "گیاه آپارتمانی", "گل‌آرایی"] as const;

export type PriceOption = { id: string; label: string; price: number; color?: string };
type Product = {
  id: string;
  name: string;
  category: (typeof categories)[number];
  image: string;
  options: PriceOption[];
};

// Prototype prices use positive integer tomans. Verify the unit against the backend contract before integration.
export const catalog: Product[] = [
  { id: "dawoodi", name: "گل داوودی", category: categories[0], image: "dawoodi-white",
    options: [{ id: "dawoodi-white", label: "سفید", price: 350000, color: "#fff" }, { id: "dawoodi-yellow", label: "زرد", price: 330000, color: "#eabc35" }] },
  { id: "rose", name: "گل رز", category: categories[0], image: "rose-red",
    options: [{ id: "rose-red", label: "قرمز", price: 420000, color: "#aa333b" }, { id: "rose-pink", label: "صورتی", price: 390000, color: "#df9aa8" }] },
  { id: "lily", name: "گل لیلیوم", category: categories[0], image: "lily-white",
    options: [{ id: "lily-white", label: "سفید", price: 460000 }] },
  { id: "carnation", name: "گل میخک", category: categories[0], image: "carnation-pink",
    options: [{ id: "carnation-pink", label: "صورتی", price: 210000 }] },
  { id: "pothos", name: "گیاه پتوس طلایی", category: categories[1], image: "golden-pothos",
    options: [{ id: "pothos-small", label: "گلدان کوچک", price: 490000 }, { id: "pothos-large", label: "گلدان بزرگ", price: 730000 }] },
  { id: "snake", name: "گیاه سانسوریا", category: categories[1], image: "snake-plant",
    options: [{ id: "snake-medium", label: "گلدان متوسط", price: 850000 }] },
  { id: "zz", name: "گیاه زامیفولیا", category: categories[1], image: "green-zz-plant",
    options: [{ id: "zz-medium", label: "گلدان متوسط", price: 990000 }] },
  { id: "bouquet", name: "دسته‌گل رز", category: categories[2], image: "rose-red",
    options: [{ id: "bouquet-small", label: "کوچک", price: 860000 }, { id: "bouquet-large", label: "بزرگ", price: 1500000 }] },
  { id: "box", name: "جعبه گل بهاری", category: categories[2], image: "dawoodi-yellow",
    options: [{ id: "box-standard", label: "معمولی", price: 680000 }, { id: "box-large", label: "بزرگ", price: 1050000 }] },
];
