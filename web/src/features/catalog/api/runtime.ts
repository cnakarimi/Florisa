import type {
  CatalogCategory,
  CatalogProduct,
  CatalogProductDetail,
  CatalogProductReview,
  PaginatedCatalogProducts,
  PaginatedProductReviews,
  PlantCareItem,
} from "@/features/catalog/types";

export function isPlantCareItem(value: unknown): value is PlantCareItem {
  return isRecord(value) &&
    ["light", "watering", "temperature", "humidity", "soil"].includes(String(value.key)) &&
    typeof value.value === "string" && typeof value.summary === "string" &&
    typeof value.explanation === "string";
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

export function isCategory(value: unknown): value is CatalogCategory {
  return (
    isRecord(value) &&
    typeof value.id === "number" &&
    typeof value.name === "string" &&
    typeof value.slug === "string" &&
    typeof value.sort_order === "number"
  );
}

function hasSharedProductFields(value: Record<string, unknown>): boolean {
  return (
    typeof value.id === "number" &&
    typeof value.name === "string" &&
    typeof value.slug === "string" &&
    typeof value.product_type_display === "string" &&
    typeof value.short_description === "string" &&
    typeof value.price === "number" &&
    typeof value.stock_quantity === "number" &&
    typeof value.sale_unit === "string" &&
    typeof value.sale_unit_display === "string" &&
    typeof value.unit_size === "number" &&
    typeof value.minimum_order_quantity === "number" &&
    (typeof value.cover_image === "string" || value.cover_image === null) &&
    typeof value.is_featured === "boolean" &&
    typeof value.is_in_stock === "boolean" &&
    typeof value.has_purchasable_variant === "boolean" &&
    isRecord(value.category) &&
    typeof value.category.id === "number" &&
    typeof value.category.name === "string" &&
    typeof value.category.slug === "string"
  );
}

function hasPotOptions(value: Record<string, unknown>): boolean {
  if (value.pot_options === undefined) return true;
  return Array.isArray(value.pot_options) && value.pot_options.every(option =>
    isRecord(option) && (option.id === null || (typeof option.id === "number" && option.id > 0)) &&
    (option.pot_id === null || typeof option.pot_id === "number") && typeof option.name === "string" &&
    typeof option.is_baseline === "boolean" && typeof option.additional_price === "number" && option.additional_price >= 0 &&
    typeof option.unit_price === "number" && option.unit_price >= 0 && typeof option.max_quantity === "number" && option.max_quantity >= 0 &&
    typeof option.is_available === "boolean" && isRecord(option.attributes) &&
    (option.image === null || typeof option.image === "string") &&
    (option.configuration_image === null || typeof option.configuration_image === "string")) &&
    (value.initial_pot_option_id === null || typeof value.initial_pot_option_id === "number");
}

export function isProduct(value: unknown): value is CatalogProduct {
  if (!isRecord(value) || !hasSharedProductFields(value) || !hasPotOptions(value)) {
    return false;
  }

  if (value.details !== null && !isRecord(value.details)) {
    return false;
  }

  if (value.product_type === "plant") {
    if (value.details === null) return true;
    if (typeof value.details.plant_type !== "string") return false;
    if (value.details.care_items === undefined) value.details.care_items = [];
    return Array.isArray(value.details.care_items) && value.details.care_items.every(isPlantCareItem);
  }

  if (value.product_type === "cut_flower") {
    return (
      value.details === null ||
      (typeof value.details.flower_type === "string" &&
        Array.isArray(value.details.variants) &&
        value.details.variants.every(
          (variant) =>
            isRecord(variant) &&
            typeof variant.id === "number" &&
            typeof variant.color === "string" &&
            (variant.bloom_id === undefined || variant.bloom_id === null || Number.isInteger(variant.bloom_id)) &&
            (variant.bloom_image_url === undefined || variant.bloom_image_url === null || typeof variant.bloom_image_url === "string") &&
            (variant.unit_size === undefined || (typeof variant.unit_size === "number" && Number.isInteger(variant.unit_size) && variant.unit_size > 0)) &&
            (variant.stem_length_cm === undefined || variant.stem_length_cm === null || (typeof variant.stem_length_cm === "number" && variant.stem_length_cm >= 0)) &&
            (variant.flower_grade === undefined || typeof variant.flower_grade === "string") &&
            typeof variant.price === "number" &&
            typeof variant.stock_quantity === "number" &&
            typeof variant.is_active === "boolean" &&
            typeof variant.is_in_stock === "boolean",
        ))
    );
  }

  if (value.product_type === "arrangement") {
    return (
      value.details === null ||
      (typeof value.details.arrangement_type === "string" &&
        typeof value.details.approximate_dimensions === "string" &&
        typeof value.details.dominant_color_theme === "string" &&
        typeof value.details.design_style === "string" &&
        Array.isArray(value.details.composition) &&
        value.details.composition.every(
          (entry) =>
            isRecord(entry) &&
            typeof entry.id === "number" &&
            typeof entry.label === "string" &&
            (typeof entry.stem_count === "number" || entry.stem_count === null) &&
            typeof entry.sort_order === "number",
        ))
    );
  }

  return false;
}

export function isProductList(value: unknown): value is CatalogProduct[] {
  return Array.isArray(value) && value.every(isProduct);
}

export function isProductDetail(value: unknown): value is CatalogProductDetail {
  if (!isRecord(value) || !isProduct(value)) {
    return false;
  }

  return (
    typeof value.description === "string" &&
    typeof value.created_at === "string" &&
    typeof value.updated_at === "string" &&
    (value.rating_average === null ||
      typeof value.rating_average === "number") &&
    typeof value.review_count === "number" &&
    Array.isArray(value.images) &&
    value.images.every(
      (image) =>
        isRecord(image) &&
        typeof image.id === "number" &&
        typeof image.image === "string" &&
        typeof image.alt_text === "string" &&
        typeof image.sort_order === "number",
    )
  );
}

export function isPaginatedProducts(
  value: unknown,
): value is PaginatedCatalogProducts {
  return (
    isRecord(value) &&
    typeof value.count === "number" &&
    (typeof value.next === "string" || value.next === null) &&
    (typeof value.previous === "string" || value.previous === null) &&
    Array.isArray(value.results) &&
    value.results.every(isProduct)
  );
}

export function isProductReview(value: unknown): value is CatalogProductReview {
  if (!isRecord(value)) {
    return false;
  }

  return (
    typeof value.id === "number" &&
    typeof value.reviewer_name === "string" &&
    typeof value.rating === "number" &&
    value.rating >= 1 &&
    value.rating <= 5 &&
    typeof value.comment === "string" &&
    typeof value.created_at === "string" &&
    typeof value.updated_at === "string"
  );
}

export function isPaginatedProductReviews(
  value: unknown,
): value is PaginatedProductReviews {
  if (!isRecord(value)) {
    return false;
  }

  return (
    typeof value.count === "number" &&
    (value.next === null || typeof value.next === "string") &&
    (value.previous === null || typeof value.previous === "string") &&
    Array.isArray(value.results) &&
    value.results.every(isProductReview)
  );
}
