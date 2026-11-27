export interface CatalogCategory {
  id: number;
  name: string;
  slug: string;
  description?: string;
  image?: string | null;
  sort_order: number;
}

export type ProductType = "plant" | "arrangement" | "cut_flower";

export type SaleUnit = "item" | "pot" | "stem" | "bunch" | "bouquet";

export type QualityGrade = "standard" | "premium" | "luxury";

export type PlantSize = "small" | "medium" | "large";

export type LightRequirement = "low" | "indirect" | "bright" | "direct";

export type WateringRequirement = "low" | "medium" | "high";

export type CareDifficulty = "easy" | "medium" | "hard";

export type FragranceLevel = "none" | "light" | "medium" | "strong";

export type SeasonalAvailability =
  | "year_round"
  | "spring"
  | "summer"
  | "autumn"
  | "winter";

export interface ProductCategorySummary {
  id: number;
  name: string;
  slug: string;
}

export interface PlantCareItem {
  key: "light" | "watering" | "temperature" | "humidity" | "soil";
  value: string;
  summary: string;
  explanation: string;
}

export interface PlantProductDetails {
  care_items: PlantCareItem[];
  plant_type: string;
  color: string;

  plant_size: PlantSize | "";
  plant_size_display: string;

  approximate_height_cm: number | null;

  quality_grade: QualityGrade | "";
  quality_grade_display: string;

  pet_friendly: boolean | null;

  pot_included: boolean;
  pot_material: string;
  pot_color: string;
  pot_size_cm: number | null;
  has_drainage: boolean | null;

  light_requirement: LightRequirement | "";
  light_requirement_display: string;

  watering_requirement: WateringRequirement | "";
  watering_requirement_display: string;

  care_difficulty: CareDifficulty | "";
  care_difficulty_display: string;

  ideal_temperature_min: number | null;
  ideal_temperature_max: number | null;

  care_notes: string;
  shipping_notes: string;
}

export interface CutFlowerProductDetails {
  flower_type: string;
  variety: string;
  color: string;

  stem_length_cm: number | null;

  flower_grade: QualityGrade | "";
  flower_grade_display: string;

  vase_life_days: number | null;

  origin: string;

  fragrance_level: FragranceLevel | "";
  fragrance_level_display: string;

  seasonal_availability: SeasonalAvailability | "";
  seasonal_availability_display: string;
  bloom_opening_stage: "closed" | "semi_open" | "open" | "mixed" | "";
  bloom_opening_stage_display: string;

  variants: CutFlowerVariant[];

  care_notes: string;
  shipping_notes: string;
}

export interface CutFlowerVariant {
  bloom_id?: number | null;
  bloom_image_url?: string | null;
  stem_length_cm?: number | null;
  flower_grade?: string;
  flower_grade_display?: string;
  unit_size?: number;
  id: number;
  color: string;
  price: number;
  stock_quantity: number;
  is_active: boolean;
  is_in_stock: boolean;
}

export interface CutFlowerQuantity {
  variantId: number;
  quantity: number;
}

export type ArrangementType = "bouquet" | "flower_box" | "basket";

export interface ArrangementCompositionEntry {
  id: number;
  label: string;
  stem_count: number | null;
  sort_order: number;
}

export interface ArrangementProductDetails {
  arrangement_type: ArrangementType;
  arrangement_type_display: string;
  approximate_dimensions: string;
  dominant_color_theme: string;
  design_style: string;
  care_notes: string;
  shipping_notes: string;
  composition: ArrangementCompositionEntry[];
}

export interface PlantPotOption {
  id: number | null;
  pot_id: number | null;
  name: string;
  is_baseline: boolean;
  additional_price: number;
  unit_price: number;
  image: string | null;
  configuration_image: string | null;
  attributes: Record<string, string | number | null>;
  is_available: boolean;
  max_quantity: number;
}

interface ProductBase {
  pot_options?: PlantPotOption[];
  initial_pot_option_id?: number | null;
  id: number;
  name: string;
  slug: string;

  product_type_display: string;

  short_description: string;

  price: number;
  stock_quantity: number;

  sale_unit: SaleUnit;
  sale_unit_display: string;

  unit_size: number;
  minimum_order_quantity: number;

  cover_image: string | null;

  is_featured: boolean;
  is_in_stock: boolean;
  has_purchasable_variant: boolean;

  category: ProductCategorySummary;
}

export interface PlantProduct extends ProductBase {
  product_type: "plant";
  details: PlantProductDetails | null;
}

export interface CutFlowerProduct extends ProductBase {
  product_type: "cut_flower";
  details: CutFlowerProductDetails | null;
}

export interface ArrangementProduct extends ProductBase {
  product_type: "arrangement";
  details: ArrangementProductDetails | null;
}

export type CatalogProduct = PlantProduct | ArrangementProduct | CutFlowerProduct;

export interface CatalogProductImage {
  id: number;
  image: string;
  alt_text: string;
  sort_order: number;
}

export type CatalogProductDetail = CatalogProduct & {
  description: string;

  images: CatalogProductImage[];

  rating_average: number | null;
  review_count: number;

  created_at: string;
  updated_at: string;
};

export interface PaginatedCatalogProducts {
  count: number;
  next: string | null;
  previous: string | null;
  results: CatalogProduct[];
}

export const PRODUCT_ORDERINGS = [
  "newest",
  "price",
  "-price",
  "name",
  "-name",
  "featured",
] as const;

export type ProductOrdering = (typeof PRODUCT_ORDERINGS)[number];

export function isProductOrdering(value: unknown): value is ProductOrdering {
  return (
    typeof value === "string" &&
    (PRODUCT_ORDERINGS as readonly string[]).includes(value)
  );
}

export interface ProductQuery {
  category?: string | null;
  search?: string;

  product_type?: ProductType;

  min_price?: number;
  max_price?: number;

  in_stock?: boolean;

  sale_unit?: SaleUnit;

  is_featured?: boolean;

  /** @deprecated Use is_featured for the public API contract. */
  featured?: boolean;

  ordering?: ProductOrdering;

  plant_size?: PlantSize;

  min_height?: number;
  max_height?: number;

  quality_grade?: QualityGrade;

  pet_friendly?: boolean;

  pot_included?: boolean;
  pot_material?: string;
  pot_color?: string;
  has_drainage?: boolean;

  light_requirement?: LightRequirement;
  watering_requirement?: WateringRequirement;
  care_difficulty?: CareDifficulty;

  flower_type?: string;
  variety?: string;
  color?: string;

  min_stem_length?: number;
  max_stem_length?: number;

  flower_grade?: QualityGrade;

  min_vase_life?: number;

  fragrance_level?: FragranceLevel;

  seasonal_availability?: SeasonalAvailability;
  bloom_opening_stage?: CutFlowerProductDetails["bloom_opening_stage"];
  arrangement_type?: ArrangementType;
  dominant_color_theme?: string;
  design_style?: string;

  page?: number;
  page_size?: number;
}

export interface CatalogProductReview {
  id: number;
  reviewer_name: string;
  rating: number;
  comment: string;
  created_at: string;
  updated_at: string;
}

export interface PaginatedProductReviews {
  count: number;
  next: string | null;
  previous: string | null;
  results: CatalogProductReview[];
}
