import { cn } from "@/lib/utils";

/**
 * The ft mark (public/brand/fuerte-mark.svg, traced from the client's logo by scripts/brand/). Decorative: it always
 * sits next to the company name, which carries the meaning. A plain <img>, so it paints from the server HTML.
 */
export function BrandMark({ size = 32, className }: { size?: 32 | 48; className?: string }) {
  return (
    // eslint-disable-next-line @next/next/no-img-element -- a static SVG: next/image would only add a wrapper
    <img src="/brand/fuerte-mark.svg" alt="" aria-hidden width={size} height={size} decoding="async" className={cn("shrink-0", className)} />
  );
}
