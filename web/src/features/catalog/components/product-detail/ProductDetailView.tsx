"use client";

import Image from "next/image";

import { useMemo, useState } from "react";
import { ArrowRight, ShoppingBag } from "lucide-react";

import { MagazineSection } from "@/features/blog/components/MagazineSection";
import type {
  CatalogProduct,
  CatalogProductDetail,
  CatalogProductReview,
  CutFlowerQuantity,
} from "@/features/catalog/types";
import { RelatedProducts } from "./RelatedProducts";

import { buildProductGallery, galleryIndex } from "../../utils/product-gallery";
import { toPersianDigits } from "@/utils/persian";

import { ProductGallery } from "./ProductGallery";
import { ProductImageZoomDialog } from "./ProductImageZoomDialog";
import { ProductInfo } from "./ProductInfo";
import { ProductPotSelector } from "./ProductPotSelector";
import { getPlantPotOptions, initialPlantPot, selectedPotDetails } from "../../utils/pot-options";
import { ProductPurchasePanel } from "./ProductPurchasePanel";
import { ProductReviews } from "./ProductReviews";
import { PlantMobileDetail } from "./PlantMobileDetail";
import { ArrangementMobileDetail } from "./ArrangementMobileDetail";
import { CutFlowerMobileDetail } from "./CutFlowerMobileDetail";
import { PlantQuantitySelector } from "./PlantQuantitySelector";
import { getPlantPurchase } from "../../utils/plant-detail";
import {
  CutFlowerSpecifications,
  PlantDetails,
  ProductCareTips,
} from "./ProductSpecifications";

export interface ProductDetailViewProps {
  product: CatalogProductDetail;

  reviews: CatalogProductReview[];
  areReviewsLoading: boolean;
  reviewsError: string | null;
  hasMoreReviews: boolean;
  areMoreReviewsLoading: boolean;
  moreReviewsError: string | null;
  onLoadMoreReviews: () => void;

  relatedProducts: CatalogProduct[];
  areRelatedProductsLoading: boolean;

  cartCount: number;
  isFavorite: boolean;

  onBack: () => void;
  onNavigateToCart: () => void;
  onSelectProduct: (product: CatalogProduct) => void;
  onToggleFavorite: (product: CatalogProduct) => void;

  onAddToCart: (
    product: CatalogProduct,
    quantity: number,
    variantId?: number,
    potOptionId?: number | null,
  ) => void | Promise<void>;
  onAddCutFlowerSelection: (product: CatalogProduct, selection: CutFlowerQuantity[]) => void | Promise<void>;
}

export function ProductDetailView({
  product,
  reviews,
  areReviewsLoading,
  reviewsError,
  hasMoreReviews,
  areMoreReviewsLoading,
  moreReviewsError,
  onLoadMoreReviews,
  relatedProducts,
  areRelatedProductsLoading,
  cartCount,
  isFavorite,
  onBack,
  onNavigateToCart,
  onSelectProduct,
  onToggleFavorite,
  onAddToCart,
  onAddCutFlowerSelection,
}: ProductDetailViewProps) {
  const [selectedPotRecord, setSelectedPotRecord] = useState(() => initialPlantPot(product));
  const potOptions = getPlantPotOptions(product);
  const selectedPot = potOptions.find(option => option.id === selectedPotRecord?.id) ?? selectedPotRecord;
  const potAvailable = Boolean(selectedPot && potOptions.some(option => option.id === selectedPot.id && option.is_available));
  const gallery = useMemo(() => buildProductGallery(product, selectedPot), [product, selectedPot]);
  const gallerySignature = JSON.stringify(gallery.map(image => image.key));

  const minimumQuantity = Math.max(1, product.minimum_order_quantity);

  const [requestedQuantity, setRequestedQuantity] = useState(minimumQuantity);

  const [gallerySelection, setGallerySelection] = useState({ signature: gallerySignature, index: 0 });
  if (gallerySelection.signature !== gallerySignature) {
    setGallerySelection({ signature: gallerySignature, index: 0 });
  }
  const selectedImage = gallerySelection.signature === gallerySignature ? galleryIndex(gallerySelection.index, gallery.length) : 0;
  const setSelectedImage = (index: number) => setGallerySelection({ signature: gallerySignature, index: galleryIndex(index, gallery.length) });
  const [isZoomOpen, setIsZoomOpen] = useState(false);
  const activeVariants = product.product_type === "cut_flower"
    ? (product.details?.variants.filter((variant) => variant.is_active) ?? [])
    : [];
  const [selectedVariantId, setSelectedVariantId] = useState<number | null>(
    activeVariants.length === 1 ? activeVariants[0].id : null,
  );
  const selectedVariant = activeVariants.find(
    (variant) => variant.id === selectedVariantId,
  ) ?? null;

  const activeImage = gallery[selectedImage] ?? gallery[0];

  const selectedPrice = selectedPot?.unit_price ?? selectedVariant?.price ?? product.price;
  const selectedStock = selectedPot?.max_quantity ?? selectedVariant?.stock_quantity ?? product.stock_quantity;
  const canBuy = product.product_type === "cut_flower"
    ? Boolean(selectedVariant) && selectedStock >= minimumQuantity
    : product.is_in_stock && selectedStock >= minimumQuantity && (product.product_type !== "plant" || potAvailable);
  const plantPurchase = getPlantPurchase(requestedQuantity, minimumQuantity, selectedStock, canBuy, selectedPrice);
  const quantity = product.product_type === "plant" ? plantPurchase.quantity : minimumQuantity;
  const totalPrice = selectedPrice * quantity;

  /*
   * Keep the actual detail object so TypeScript
   * can correctly narrow the product type.
   */
  const plantDetails =
    product.product_type === "plant" && product.details ? selectedPotDetails(product.details, selectedPot) : null;

  const cutFlowerDetails =
    product.product_type === "cut_flower" ? product.details : null;

  return (
    <main
      dir="rtl"
      className="min-h-dvh bg-background-primary text-right text-text-primary selection:bg-action-primary/30 selection:text-text-inverse"
    >
      {product.product_type === "plant" && <PlantMobileDetail
        product={product} reviews={reviews} areReviewsLoading={areReviewsLoading} reviewsError={reviewsError}
        hasMoreReviews={hasMoreReviews} areMoreReviewsLoading={areMoreReviewsLoading} moreReviewsError={moreReviewsError} onLoadMoreReviews={onLoadMoreReviews}
        relatedProducts={relatedProducts} areRelatedProductsLoading={areRelatedProductsLoading}
        cartCount={cartCount} isFavorite={isFavorite} onBack={onBack} onNavigateToCart={onNavigateToCart}
        onSelectProduct={onSelectProduct} onToggleFavorite={onToggleFavorite} onAddToCart={onAddToCart}
        quantity={quantity} onChangeQuantity={setRequestedQuantity}
        gallery={gallery} selectedImage={selectedImage} onSelectImage={setSelectedImage} onOpenZoom={() => setIsZoomOpen(true)}
        potOptions={potOptions} selectedPot={selectedPot} potAvailable={potAvailable} onSelectPot={option => { setSelectedPotRecord(option); setSelectedImage(0); }}
      />}
      {product.product_type === "arrangement" && <ArrangementMobileDetail
        key={product.id}
        product={product} reviews={reviews} areReviewsLoading={areReviewsLoading} reviewsError={reviewsError}
        hasMoreReviews={hasMoreReviews} areMoreReviewsLoading={areMoreReviewsLoading} moreReviewsError={moreReviewsError} onLoadMoreReviews={onLoadMoreReviews}
        relatedProducts={relatedProducts} areRelatedProductsLoading={areRelatedProductsLoading}
        cartCount={cartCount} isFavorite={isFavorite} onBack={onBack} onNavigateToCart={onNavigateToCart}
        onSelectProduct={onSelectProduct} onToggleFavorite={onToggleFavorite} onAddToCart={onAddToCart}
        gallery={gallery} selectedImage={selectedImage} onSelectImage={setSelectedImage} onOpenZoom={() => setIsZoomOpen(true)}
      />}
      {product.product_type === "cut_flower" && <CutFlowerMobileDetail
        key={product.id}
        product={product} reviews={reviews} areReviewsLoading={areReviewsLoading} reviewsError={reviewsError}
        hasMoreReviews={hasMoreReviews} areMoreReviewsLoading={areMoreReviewsLoading} moreReviewsError={moreReviewsError} onLoadMoreReviews={onLoadMoreReviews}
        relatedProducts={relatedProducts} areRelatedProductsLoading={areRelatedProductsLoading}
        cartCount={cartCount} isFavorite={isFavorite} onBack={onBack} onNavigateToCart={onNavigateToCart}
        onSelectProduct={onSelectProduct} onToggleFavorite={onToggleFavorite} onAddToCart={onAddToCart}
        onAddCutFlowerSelection={onAddCutFlowerSelection}
        gallery={gallery} selectedImage={selectedImage} onSelectImage={setSelectedImage} onOpenZoom={() => setIsZoomOpen(true)}
      />}
      <div className="mx-auto hidden min-h-dvh w-full max-w-screen-lg bg-background-primary pb-24 shadow-large md:block md:pb-32">
        {/* Temporary desktop header.
            Mobile navigation lives inside ProductGallery.
            Desktop will be redesigned after its Figma is complete. */}
        <header className="sticky top-0 z-30 hidden h-[68px] items-center justify-between border-b border-border-subtle bg-background-secondary/90 px-8 backdrop-blur-xl md:flex">
          <button
            type="button"
            onClick={onBack}
            className="grid size-10 place-items-center rounded-full border border-border-subtle bg-surface-muted text-text-secondary transition-colors hover:border-action-primary/30 hover:text-text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-action-primary"
            aria-label="بازگشت"
          >
            <ArrowRight className="size-[18px]" aria-hidden="true" />
          </button>

          <div className="text-center">
            <p className="text-[9px] font-black tracking-[0.24em] text-text-brand">
              FLORISA
            </p>

            <p className="mt-1 text-[11px] font-semibold text-text-secondary">
              جزئیات محصول
            </p>
          </div>

          <button
            type="button"
            onClick={onNavigateToCart}
            className="relative grid size-10 place-items-center rounded-full border border-border-subtle bg-surface-muted text-text-secondary transition-colors hover:border-action-primary/30 hover:text-text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-action-primary"
            aria-label="مشاهده سبد خرید"
          >
            <ShoppingBag className="size-[18px]" aria-hidden="true" />

            {cartCount > 0 ? (
              <span className="absolute -left-1 -top-1 grid h-5 min-w-5 place-items-center rounded-full bg-action-primary px-1 text-[9px] font-black text-text-inverse ring-2 ring-background-secondary">
                {toPersianDigits(cartCount)}
              </span>
            ) : null}
          </button>
        </header>

        {/* Gallery + primary product information */}
        <div className="grid gap-0 md:grid-cols-[minmax(0,1.08fr)_minmax(320px,0.92fr)] md:items-start md:gap-8 md:px-8 md:pt-8">
          <ProductGallery
            gallery={gallery}
            selectedImage={selectedImage}
            cartCount={cartCount}
            onBack={onBack}
            onNavigateToCart={onNavigateToCart}
            onSelectImage={setSelectedImage}
            onOpenZoom={() => setIsZoomOpen(true)}
            caption={product.product_type === "plant" && selectedPot && !activeImage.isConfiguration ? "تصویر عمومی گیاه؛ این تصویر ترکیب انتخاب‌شده را نشان نمی‌دهد." : undefined}
          />

          <section className="min-w-0 px-4 py-4 sm:px-6 md:px-0 md:py-0 md:pt-2">
            <ProductInfo
              product={product}
              potName={selectedPot?.name}
              isFavorite={isFavorite}
              onToggleFavorite={onToggleFavorite}
            />

            {plantDetails && selectedPot ? <ProductPotSelector options={potOptions} selected={selectedPot} available={potAvailable} productAvailable={product.is_in_stock} onSelect={option => { setSelectedPotRecord(option); setSelectedImage(0); }} /> : null}

            {plantDetails && <PlantQuantitySelector quantity={quantity} minimum={minimumQuantity} maximum={selectedStock} available={canBuy} onChange={setRequestedQuantity} />}

            {cutFlowerDetails && activeVariants.length > 0 ? (
              <fieldset className="mt-4">
                <legend className="mb-2 text-sm font-bold text-text-primary">
                  انتخاب رنگ
                </legend>
                <div className="flex flex-wrap gap-2">
                  {activeVariants.map((variant) => (
                    <button
                      key={variant.id}
                      type="button"
                      onClick={() => setSelectedVariantId(variant.id)}
                      disabled={variant.stock_quantity < minimumQuantity}
                      aria-pressed={selectedVariantId === variant.id}
                      className={`rounded-lg border px-3 py-2 text-xs transition-colors disabled:cursor-not-allowed disabled:opacity-40 ${
                        selectedVariantId === variant.id
                          ? "border-action-primary bg-action-primary/10 text-text-primary"
                          : "border-border-subtle text-text-secondary"
                      }`}
                    >
                      {variant.bloom_image_url && <Image unoptimized src={variant.bloom_image_url} alt={`${product.name} ${variant.color}`} width={48} height={48} className="rounded-lg object-contain" />}
                      {toPersianDigits(variant.unit_size ?? product.unit_size)} شاخه / {product.sale_unit_display} · {variant.stem_length_cm != null && `${toPersianDigits(variant.stem_length_cm)} سانت · `}{variant.flower_grade_display} · {variant.color} · {toPersianDigits(variant.price.toLocaleString("en-US"))} تومان
                    </button>
                  ))}
                </div>
              </fieldset>
            ) : null}

            <ProductPurchasePanel
              key={`${product.id}:${selectedPot?.id ?? selectedVariant?.id ?? "baseline"}:${quantity}`}
              product={product}
              quantity={quantity}
              canBuy={canBuy}
              totalPrice={totalPrice}
              variantId={selectedVariant?.id}
              disabledLabel={
                product.product_type === "cut_flower" && !selectedVariant
                  ? "ابتدا رنگ را انتخاب کنید"
                  : undefined
              }
              onAddToCart={(item, amount, variantId) => onAddToCart(item, amount, variantId, selectedPot?.id)}
            />
          </section>
        </div>

        {/* Quick plant-care information */}
        {plantDetails ? <ProductCareTips details={plantDetails} /> : null}

        {/* Product description */}
        {product.description || product.short_description ? (
          <section
            className="px-4 py-4 sm:px-6 md:px-8"
            aria-labelledby="product-description"
          >
            <h2
              id="product-description"
              className="text-base font-bold leading-6 text-text-primary"
            >
              توضیحات
            </h2>

            <p className="mt-3 max-w-3xl whitespace-pre-line text-[13px] leading-6 text-text-secondary sm:text-sm sm:leading-7">
              {product.description || product.short_description}
            </p>
          </section>
        ) : null}

        {/* Product-specific details */}
        {plantDetails ? <PlantDetails details={plantDetails} /> : null}

        {cutFlowerDetails ? (
          <CutFlowerSpecifications details={cutFlowerDetails} />
        ) : null}

        {/* Product reviews */}
        <ProductReviews
          reviews={reviews}
          reviewCount={product.review_count}
          ratingAverage={product.rating_average}
          isLoading={areReviewsLoading}
          error={reviewsError}
        />
        <RelatedProducts
          products={relatedProducts}
          isLoading={areRelatedProductsLoading}
          onSelectProduct={onSelectProduct}
          onAddToCart={(relatedProduct) => {
            return onAddToCart(
              relatedProduct,
              Math.max(1, relatedProduct.minimum_order_quantity),
            );
          }}
        />

        {/* Shared static magazine content is temporary; replace with backend-driven related articles later. */}
        <div className="px-4 sm:px-6 md:px-8 lg:contents">
          <MagazineSection />
        </div>
      </div>

      <ProductImageZoomDialog
        isOpen={isZoomOpen}
        image={activeImage}
        onClose={() => setIsZoomOpen(false)}
      />
    </main>
  );
}
