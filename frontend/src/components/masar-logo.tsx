export function MasarLogo({
  light = false,
  className = "",
}: {
  light?: boolean;
  className?: string;
}) {
  return (
    <svg
      viewBox="0 -5 240 68"
      role="img"
      aria-label="MASAR"
      className={`masar-logo ${light ? "logo-light" : ""} ${className}`}
    >
      <text
        x="0"
        y="48"
        fill="currentColor"
        fontFamily='"Inter Variable", Inter, sans-serif'
        fontSize="54"
        fontWeight="720"
        letterSpacing="1.5"
        textLength="238"
        lengthAdjust="spacing"
      >
        MASAR
      </text>
    </svg>
  );
}

export function LifecycleWordmark() {
  return (
    <svg
      className="lifecycle-wordmark"
      viewBox="0 0 240 26"
      role="img"
      aria-label="LIFECYCLE"
    >
      <text
        x="1"
        y="20"
        fill="currentColor"
        fontFamily='"Inter Variable", Inter, sans-serif'
        fontSize="19"
        fontWeight="500"
        textLength="237"
        lengthAdjust="spacing"
      >
        LIFECYCLE
      </text>
    </svg>
  );
}
