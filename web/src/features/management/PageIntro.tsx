export function PageIntro({ title, description }: { title: string; description: string }) {
  return (
    <div>
      <h1 className="text-heading-page text-balance font-bold sm:text-display-lg sm:font-bold">{title}</h1>
      <p className="mt-1 text-[var(--panel-muted)]">{description}</p>
    </div>
  );
}
