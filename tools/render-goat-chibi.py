"""Create the reference-inspired chibi goat running frames."""
from pathlib import Path
from math import sin, pi

out = Path(__file__).resolve().parents[1] / "assets" / "goat-chibi"
out.mkdir(parents=True, exist_ok=True)

for frame in range(8):
    phase = 2 * pi * frame / 8
    def leg(x, y, angle, far=False):
        x = 110 + (x - 110) * .78
        coat = "#e6ceaa" if far else "#fff0d5"
        hoof = "#70412c" if far else "#895039"
        return f"""
        <g transform="translate({x} {y}) rotate({angle:.1f})">
          <path d="M-7 0 Q-9 8 -7 19 Q0 23 7 19 L7 0Z"
                fill="{coat}" stroke="#9a6845" stroke-width="1.8"/>
          <path d="M-7 15 Q0 18 7 15 L7 21 Q5 25 -1 25 Q-8 25 -8 20Z"
                fill="{hoof}" stroke="#75442c" stroke-width="1.5"/>
        </g>"""
    swing = 28 * sin(phase)
    legs_back = leg(48, 79, -swing, True) + leg(103, 78, swing, True)
    legs_front = leg(36, 80, swing) + leg(91, 80, -swing)
    bob = -2.2 * abs(sin(phase))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 120" width="160" height="120">
      <ellipse cx="88" cy="110" rx="43" ry="5" fill="#69412a" opacity=".17"/>
      <g transform="translate(0 {bob:.1f})" stroke-linecap="round" stroke-linejoin="round">
        {legs_back}
        <g transform="translate(24.2 0) scale(.78 1)">
        <!-- Small fluffy tail -->
        <path d="M29 63 Q16 62 15 52 Q14 44 20 45 Q23 38 29 44 Q37 42 39 51 L39 58Z"
              fill="#fff0d5" stroke="#a77850" stroke-width="2"/>
        <!-- Soft scalloped fleece -->
        <path d="M29 56 Q31 49 39 50 Q44 44 52 48 Q59 43 66 47
                 Q74 42 82 47 Q92 44 99 51 Q110 50 114 59
                 Q121 65 117 73 Q122 82 114 88 Q109 96 100 92
                 Q93 98 85 93 Q76 98 68 94 Q59 98 51 94
                 Q41 97 35 90 Q24 88 25 79 Q20 70 26 64 Q23 59 29 56Z"
              fill="#fff0d5" stroke="#a77850" stroke-width="2"/>
        <path d="M33 81 Q42 91 55 88 Q69 94 83 89 Q97 94 111 85"
              fill="none" stroke="#e7d3b3" stroke-width="3"/>
        </g>
        {legs_front}
        <!-- Red collar and bell -->
        <path d="M95 57 Q104 70 123 68 L124 76 Q106 79 92 65Z"
              fill="#d34a32" stroke="#a33525" stroke-width="1.8"/>
        <path d="M110 72 Q113 75 117 74" fill="none" stroke="#f7c45a" stroke-width="2"/>
        <path d="M115 74 Q111 77 111 82 Q116 85 122 82 Q122 77 118 74Z"
              fill="#efb63f" stroke="#a36a27" stroke-width="1.5"/>
        <circle cx="116.5" cy="84" r="2.1" fill="#aa6b26"/>
        <!-- Little horns -->
        <path d="M103 35 Q96 25 99 17 Q105 16 110 32Z"
              fill="#9d6239" stroke="#75452c" stroke-width="1.8"/>
        <path d="M128 32 Q129 21 136 17 Q140 24 136 36Z"
              fill="#9d6239" stroke="#75452c" stroke-width="1.8"/>
        <path d="M100 23 l6 2 M132 24 l5 2" stroke="#c9915e" stroke-width="1.5"/>
        <!-- Ears -->
        <path d="M102 38 Q89 32 83 39 Q86 49 101 48Z"
              fill="#fff0d5" stroke="#a77850" stroke-width="2"/>
        <path d="M99 41 Q91 37 87 41 Q91 46 99 45Z" fill="#e9b399"/>
        <path d="M136 38 Q148 32 155 39 Q151 49 137 48Z"
              fill="#fff0d5" stroke="#a77850" stroke-width="2"/>
        <path d="M139 41 Q148 37 152 41 Q147 46 139 45Z" fill="#e9b399"/>
        <!-- Big round face and fluffy fringe -->
        <path d="M99 38 Q100 30 107 30 Q110 24 118 28
                 Q124 23 130 29 Q138 29 140 37
                 Q145 43 141 51 Q143 61 134 66
                 Q127 73 116 70 Q106 72 100 64 Q93 58 96 49 Q92 43 99 38Z"
              fill="#fff1d8" stroke="#a77850" stroke-width="2"/>
        <path d="M112 37 Q112 42 118 42 Q124 42 124 37 Q123 34 120 37"
              fill="none" stroke="#d4ad7b" stroke-width="2"/>
        <ellipse cx="107" cy="54" rx="5" ry="3" fill="#eab29b"/>
        <ellipse cx="135" cy="54" rx="5" ry="3" fill="#eab29b"/>
        <ellipse cx="111" cy="49" rx="2.6" ry="3.4" fill="#593421"/>
        <ellipse cx="130" cy="49" rx="2.6" ry="3.4" fill="#593421"/>
        <circle cx="111.7" cy="48" r=".8" fill="#fff7e9"/>
        <circle cx="130.7" cy="48" r=".8" fill="#fff7e9"/>
        <path d="M117 55 Q121 52 125 55 Q124 58 121 59 Q118 58 117 55Z" fill="#805039"/>
        <path d="M121 59 v2 q-2 3 -5 1 m5 -1 q2 3 5 1"
              fill="none" stroke="#805039" stroke-width="1.5"/>
      </g>
    </svg>"""
    (out / f"run-{frame}.svg").write_text(svg, encoding="utf-8")
