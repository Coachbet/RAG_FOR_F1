// Background band of crests scrolling behind the page. The crests are original (no team or sponsor marks):
// a shape, two colours, a stripe pattern and a car number, generated here so nothing is downloaded.

const COLOURS = [
  ["#E10600", "#FFFFFF"], ["#FFFFFF", "#15151E"], ["#38383F", "#E10600"], ["#E10600", "#15151E"],
  ["#F5F5F5", "#E10600"], ["#1F1F27", "#FFFFFF"], ["#B30500", "#F5F5F5"], ["#FFFFFF", "#38383F"],
];
const SHAPES = {
  shield: "M50 4 L92 16 L88 62 Q82 92 50 116 Q18 92 12 62 L8 16 Z",
  roundel: "M50 8 A52 52 0 1 1 49.9 8 Z",
  badge: "M20 6 H80 L94 30 V86 L50 116 L6 86 V30 Z",
  crest: "M8 10 Q50 -2 92 10 V58 Q92 96 50 116 Q8 96 8 58 Z",
};
const SHAPE_NAMES = Object.keys(SHAPES);

function Crest({ i }) {
  const [bg, fg] = COLOURS[i % COLOURS.length];
  const shape = SHAPES[SHAPE_NAMES[(i * 3) % SHAPE_NAMES.length]];
  const stripe = i % 3;
  const id = `clip-${i}`;
  return (
    <svg className="crest" viewBox="0 0 100 120" aria-hidden="true">
      <defs>
        <clipPath id={id}>
          <path d={shape} />
        </clipPath>
      </defs>
      <path d={shape} fill={bg} />
      <g clipPath={`url(#${id})`} fill={fg} opacity="0.9">
        {stripe === 0 && <rect x="40" y="0" width="20" height="120" />}
        {stripe === 1 && <path d="M0 70 L100 30 V46 L0 86 Z" />}
        {stripe === 2 && (
          <>
            <rect x="0" y="22" width="100" height="8" />
            <rect x="0" y="34" width="100" height="4" />
          </>
        )}
      </g>
      <path d={shape} fill="none" stroke={fg} strokeWidth="3" />
      <text x="50" y="84" textAnchor="middle" fontFamily="Titillium Web, sans-serif" fontWeight="900"
            fontStyle="italic" fontSize="34" fill={stripe === 0 ? bg : fg} stroke={stripe === 0 ? fg : bg}
            strokeWidth="1.5" paintOrder="stroke">
        {((i * 7) % 98) + 1}
      </text>
    </svg>
  );
}

function Row({ offset, reverse }) {
  const crests = Array.from({ length: 14 }, (_, k) => <Crest key={k} i={k + offset} />);
  return (
    <div className={`marquee-row${reverse ? " reverse" : ""}`}>
      <div className="marquee-track">
        {crests}
        {crests}
      </div>
    </div>
  );
}

export default function CrestMarquee() {
  return (
    <div className="marquee" aria-hidden="true">
      <Row offset={0} />
      <Row offset={5} reverse />
      <Row offset={11} />
      <Row offset={17} reverse />
    </div>
  );
}
