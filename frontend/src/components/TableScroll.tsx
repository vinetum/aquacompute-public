import { useEffect, useId, useRef, useState } from "react";
import type { ReactNode } from "react";

export default function TableScroll({
  label,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
  const area = useRef<HTMLDivElement>(null);
  const hintId = useId();
  const [overflows, setOverflows] = useState(false);

  useEffect(() => {
    const element = area.current;
    if (!element) return;
    const measure = () =>
      setOverflows(element.scrollWidth > element.clientWidth + 1);
    measure();
    const observer =
      typeof ResizeObserver === "undefined"
        ? undefined
        : new ResizeObserver(measure);
    observer?.observe(element);
    if (element.firstElementChild) observer?.observe(element.firstElementChild);
    window.addEventListener("resize", measure);
    return () => {
      observer?.disconnect();
      window.removeEventListener("resize", measure);
    };
  }, []);

  return (
    <div className="table-container">
      {overflows && (
        <p className="table-scroll-hint" id={hintId}>
          More columns: swipe or scroll horizontally. Use arrow keys when
          focused.
        </p>
      )}
      <div
        ref={area}
        className="table-scroll"
        role="region"
        aria-label={label}
        tabIndex={0}
        aria-describedby={overflows ? hintId : undefined}
      >
        {children}
      </div>
    </div>
  );
}
