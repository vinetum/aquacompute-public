const paths = {
  logo: "M2 16 12 2l10 14M4 13h16M2 17q10 11 20 0M8 9h8M7 18h10",
  arrow: "M4 12h16m-6-6 6 6-6 6",
  external: "M5 19 19 5M6 5h13v13",
  down: "m6 9 6 6 6-6",
  warning: "M12 2 1 21h22ZM12 9v5M12 17v.4",
  download: "M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5",
  edit: "M3 8h5m4 0h9M3 16h10m5 0h3M8 6v4h4V6zM13 14v4h5v-4z",
  job: "M3 6h6v6H3zM15 12h6v6h-6zM9 9h3v6h3",
  menu: "M3 8h18M3 16h18",
  check: "m4 12 5 5 11-11",
  bars: "M3 21V3M3 6h16M3 12h9M3 18h14",
  next: "m9 5 7 7-7 7",
  reset: "M4 10a8 8 0 1 1 .6 6M4 4v6h6",
};
export default function Icon({
  name,
  size = 18,
}: {
  name: keyof typeof paths;
  size?: number;
}) {
  return (
    <svg
      aria-hidden="true"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d={paths[name]} />
    </svg>
  );
}
