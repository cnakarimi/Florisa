export type ManagementOrder = {
  number: number;
  product: string;
  totalToman: number;
  status: "new" | "preparing" | "sent";
};

export const mockOrders: readonly ManagementOrder[] = [
  { number: 1048, product: "دسته‌گل رز", totalToman: 860000, status: "new" },
  { number: 1047, product: "گیاه زامیفولیا", totalToman: 1250000, status: "new" },
  { number: 1046, product: "جعبه گل بهاری", totalToman: 680000, status: "preparing" },
  { number: 1045, product: "دسته‌گل آفتابگردان", totalToman: 740000, status: "new" },
  { number: 1044, product: "گلدان پتوس", totalToman: 495000, status: "sent" },
];
