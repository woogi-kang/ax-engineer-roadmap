import type { ReactNode } from "react";

type ProductSectionProps = {
  title: string;
  children: ReactNode;
};

function ProductSection({ title, children }: ProductSectionProps) {
  return (
    <section>
      <h2 className="mt-10 text-center text-2xl font-bold text-amber-900">
        {title}
      </h2>
      {children}
    </section>
  );
}

export default ProductSection;
