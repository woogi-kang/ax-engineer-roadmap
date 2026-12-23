import type { ReactNode } from "react";

type MenuSectionProps = {
  title: string;
  children: ReactNode;
};

function MenuSection({ title, children }: MenuSectionProps) {
  return (
    <section>
      <h2 className="mt-10 text-center text-2xl font-bold text-amber-900">
        {title}
      </h2>
      {children}
    </section>
  );
}

export default MenuSection;
