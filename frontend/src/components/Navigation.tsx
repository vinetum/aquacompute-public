import { useRef, useState, useEffect } from "react";
import Icon from "./Icon";

const source = "https://github.com/vinetum/aquacompute-public";
export default function Navigation({ hasRun }: { hasRun: boolean }) {
  const [open, setOpen] = useState(false);
  const toggle = useRef<HTMLButtonElement>(null);
  const [active, setActive] = useState("results");
  const header = useRef<HTMLElement>(null);

  useEffect(() => {
    // Track deep links, keyboard navigation and reruns as well as clicks.
    const sections = hasRun
      ? ["methodology", "decisions", "facilities", "results"]
      : ["methodology", "results"];
    function update() {
      const threshold = (header.current?.offsetHeight ?? 0) + 48;
      // A short final section cannot always scroll up to the header.
      const atEnd =
        window.scrollY > 0 &&
        window.innerHeight + window.scrollY >=
          document.documentElement.scrollHeight - 1;
      const current = atEnd
        ? "methodology"
        : sections.find((id) => {
            const section = document.getElementById(id);
            return section && section.getBoundingClientRect().top <= threshold;
          });
      setActive(current ?? "experiment");
    }
    update();
    window.addEventListener("scroll", update);
    window.addEventListener("resize", update);
    return () => {
      window.removeEventListener("scroll", update);
      window.removeEventListener("resize", update);
    };
  }, [hasRun]);
  const links = hasRun
    ? [
        ["results", "Compare"],
        ["facilities", "Facilities"],
        ["decisions", "Job decisions"],
      ]
    : [
        ["experiment", "Experiment"],
        ["results", "Compare"],
      ];
  useEffect(() => {
    if (!open) return;
    function dismiss(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setOpen(false);
        toggle.current?.focus();
      }
    }
    function outside(event: PointerEvent) {
      if (!header.current?.contains(event.target as Node)) setOpen(false);
    }
    document.addEventListener("pointerdown", outside);
    document.addEventListener("keydown", dismiss);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("keydown", dismiss);
    };
  }, [open]);
  return (
    <header
      ref={header}
      className="topbar"
      onBlur={(e) => {
        if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget))
          setOpen(false);
      }}
    >
      <a href="#experiment" className="logo" onClick={() => setOpen(false)}>
        <Icon name="logo" size={32} />
        AquaCompute
      </a>
      <span className="sub">Scheduling lab</span>
      <button
        ref={toggle}
        className="menu-toggle"
        type="button"
        aria-label="Navigation"
        aria-expanded={open}
        aria-controls="sections"
        onClick={() => setOpen(!open)}
      >
        <Icon name="menu" size={22} />
      </button>
      <nav
        id="sections"
        aria-label="Experiment sections"
        className={open ? "open" : ""}
      >
        {links.map(([id, label]) => (
          <a
            key={id}
            href={"#" + id}
            aria-current={active === id ? "location" : undefined}
            onClick={() => setOpen(false)}
          >
            {label}
          </a>
        ))}
        <a
          className="mobile-link"
          href="#methodology"
          aria-current={active === "methodology" ? "location" : undefined}
          onClick={() => setOpen(false)}
        >
          Model and assumptions
        </a>
        <a className="mobile-link" href={source}>
          Source <Icon name="external" size={15} />
        </a>
      </nav>
      <div className="header-links">
        <a
          href="#methodology"
          aria-current={active === "methodology" ? "location" : undefined}
        >
          Methodology
        </a>
        <span aria-hidden="true">/</span>
        <a href={source}>
          Source <Icon name="external" size={15} />
        </a>
      </div>
    </header>
  );
}
