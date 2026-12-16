"""
Bespoke SVG iconography and LaunchVault-inspired particle-dot wave
hero artwork for ResearchLens AI.
"""

import math

PAGE_FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28" fill="none">'
    '<rect x="2" y="2" width="24" height="24" rx="7" fill="#0B1915" stroke="#10B981" stroke-width="2"/>'
    '<circle cx="14" cy="14" r="5.5" stroke="#F8FAFC" stroke-width="1.8"/>'
    '<circle cx="14" cy="14" r="2.2" fill="#10B981"/>'
    "</svg>"
)

ICONS = {
    "logo": """
        <svg width="24" height="24" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="2" y="2" width="24" height="24" rx="7" fill="#10B981" fill-opacity="0.16" stroke="#10B981" stroke-width="1.6"/>
            <circle cx="14" cy="14" r="5.5" stroke="#F8FAFC" stroke-width="1.6"/>
            <circle cx="14" cy="14" r="2" fill="#10B981"/>
        </svg>
    """,
    "overview": """
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="3" width="7" height="7" rx="1.5"/>
            <rect x="14" y="3" width="7" height="7" rx="1.5"/>
            <rect x="14" y="14" width="7" height="7" rx="1.5"/>
            <rect x="3" y="14" width="7" height="7" rx="1.5"/>
        </svg>
    """,
    "library": """
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
            <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
        </svg>
    """,
    "intelligence": """
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8"/>
            <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
    """,
    "compare": """
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <line x1="18" y1="20" x2="18" y2="10"/>
            <line x1="12" y1="20" x2="12" y2="4"/>
            <line x1="6" y1="20" x2="6" y2="14"/>
        </svg>
    """,
    "gaps": """
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"/>
            <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>
        </svg>
    """,
    "document": """
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#10B981" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
        </svg>
    """,
}


def get_icon(name: str, color: str = "#10B981", size: int = 18) -> str:
    """Returns an inline SVG icon styled with the requested color and pixel size."""
    svg = ICONS.get(name, ICONS["document"])
    svg = svg.replace('width="16"', f'width="{size}"').replace('height="16"', f'height="{size}"')
    svg = svg.replace('stroke="currentColor"', f'stroke="{color}"')
    return svg


def hero_scientific_visual() -> str:
    """
    Pure HTML/CSS obsidian proof card (safe from Streamlit SVG text stripping)
    showing verified citation traceability and trajectory sparkline.
    """
    return """
    <div style="
        background: rgba(11, 15, 14, 0.92);
        border: 1px solid #232D2A;
        border-radius: 18px;
        max-width: 440px;
        margin: 0 auto;
        overflow: hidden;
        box-shadow: 0 24px 60px rgba(0,0,0,0.75), 0 0 40px rgba(16, 185, 129, 0.08);">
        <div style="
            display:flex;
            align-items:center;
            justify-content:space-between;
            padding:14px 20px;
            border-bottom:1px solid #1A2220;">
            <div style="display:flex; align-items:center; gap:8px;">
                <span style="width:8px; height:8px; border-radius:50%; background:#10B981; box-shadow:0 0 8px #10B981;"></span>
                <span style="color:#F8FAFC; font-size:13px; font-weight:700;">Page-Grounded Evidence</span>
            </div>
            <span style="
                background:rgba(16,185,129,0.15);
                color:#10B981;
                border:1px solid rgba(16,185,129,0.4);
                border-radius:999px;
                padding:2px 10px;
                font-size:11px;
                font-weight:700;">
                Verified
            </span>
        </div>
        <div style="padding:20px 22px;">
            <div style="color:#64748B; font-size:11.5px; font-weight:600; margin-bottom:4px;">
                Citation traceability across corpus
            </div>
            <div style="
                color:#F8FAFC;
                font-size:38px;
                font-weight:800;
                letter-spacing:-0.04em;
                line-height:1.05;
                margin-bottom:14px;">
                100% <span style="color:#10B981; font-size:22px;">Sourced</span>
            </div>
            <svg viewBox="0 0 360 56" width="100%" height="56" fill="none" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <linearGradient id="sparkFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#10B981" stop-opacity="0.28"/>
                        <stop offset="100%" stop-color="#10B981" stop-opacity="0"/>
                    </linearGradient>
                </defs>
                <path d="M4 46 C 65 42, 110 24, 175 28 C 235 32, 290 12, 354 8 L 354 54 L 4 54 Z" fill="url(#sparkFill)"/>
                <path d="M4 46 C 65 42, 110 24, 175 28 C 235 32, 290 12, 354 8" stroke="#10B981" stroke-width="2.5" stroke-linecap="round"/>
                <circle cx="175" cy="28" r="4" fill="#C5A059"/>
                <circle cx="354" cy="8" r="4.5" fill="#10B981" stroke="#050505" stroke-width="1.5"/>
            </svg>
            <div style="
                font-family:'JetBrains Mono', monospace;
                color:#64748B;
                font-size:10.5px;
                margin-top:8px;">
                Every claim anchored to its source PDF page
            </div>
        </div>
    </div>
    """


def interactive_glitter_canvas_html() -> str:
    """
    LaunchVault / SpaceFS interactive HTML5 particle-wave & neural constellation canvas.
    Particles shimmer continuously with soft emerald/gold halos, connect nearby nodes
    into subtle luminous filaments, and ripple outward on pointer movement or click.
    """
    return """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      html, body { margin: 0; padding: 0; overflow: hidden; background: transparent; }
      canvas { display: block; width: 100%; height: 155px; cursor: pointer; }
    </style>
    </head>
    <body>
    <canvas id="glitter"></canvas>
    <script>
      const canvas = document.getElementById('glitter');
      const ctx = canvas.getContext('2d');
      let width, height, dots = [];
      let pointer = { x: -999, y: -999, ripple: 0, rx: 0, ry: 0 };

      function resize() {
        width = canvas.width = window.innerWidth;
        height = canvas.height = 155;
        dots = [];
        const cols = Math.floor(width / 20);
        const rows = 7;
        for (let c = 0; c < cols; c++) {
          for (let r = 0; r < rows; r++) {
            dots.push({
              bx: 14 + c * 20,
              by: 24 + r * 17,
              x: 0,
              y: 0,
              col: c,
              row: r,
              gold: (c * 3 + r) % 9 === 0,
              phase: Math.random() * Math.PI * 2,
              alpha: 0.25
            });
          }
        }
      }

      window.addEventListener('resize', resize);
      canvas.addEventListener('mousemove', (e) => {
        const rect = canvas.getBoundingClientRect();
        pointer.x = e.clientX - rect.left;
        pointer.y = e.clientY - rect.top;
      });
      canvas.addEventListener('mouseleave', () => {
        pointer.x = -999;
        pointer.y = -999;
      });
      canvas.addEventListener('mousedown', (e) => {
        const rect = canvas.getBoundingClientRect();
        pointer.rx = e.clientX - rect.left;
        pointer.ry = e.clientY - rect.top;
        pointer.ripple = 1.0;
      });

      resize();
      let t = 0;
      function draw() {
        ctx.clearRect(0, 0, width, height);
        t += 0.028;
        if (pointer.ripple > 0.01) pointer.ripple *= 0.945;

        // Subtle ambient center glow
        const grad = ctx.createRadialGradient(width * 0.5, height * 0.5, 10, width * 0.5, height * 0.5, width * 0.42);
        grad.addColorStop(0, 'rgba(16, 185, 129, 0.06)');
        grad.addColorStop(0.6, 'rgba(197, 160, 89, 0.025)');
        grad.addColorStop(1, 'rgba(5, 5, 5, 0)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, width, height);

        for (const d of dots) {
          const waveY =
            Math.sin(d.col * 0.20 + t + d.row * 0.34) * 13 +
            Math.cos(d.col * 0.11 - t * 0.7) * 5;
          let x = d.bx;
          let y = d.by + waveY;

          const dx = x - pointer.x;
          const dy = y - pointer.y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          let boost = 0;
          if (dist < 130) {
            const force = (130 - dist) / 130;
            x += (dx / (dist || 1)) * force * 11;
            y += (dy / (dist || 1)) * force * 11;
            boost = force * 0.75;
          }

          if (pointer.ripple > 0.02) {
            const rdx = x - pointer.rx;
            const rdy = y - pointer.ry;
            const rdist = Math.sqrt(rdx * rdx + rdy * rdy);
            const ring = Math.exp(-Math.pow((rdist - (1 - pointer.ripple) * 300) / 42, 2));
            boost += ring * pointer.ripple * 0.95;
            y -= ring * pointer.ripple * 13;
          }

          const twinkle = 0.24 + 0.36 * Math.sin(t * 2.0 + d.phase) + boost;
          d.alpha = Math.min(1, Math.max(0.08, twinkle));
          d.x = x;
          d.y = y;
          d.boost = boost;
        }

        // Draw delicate luminous filaments near active/hovered particles
        ctx.lineWidth = 0.8;
        for (let i = 0; i < dots.length; i++) {
          const a = dots[i];
          if (a.alpha < 0.42) continue;
          for (let j = i + 1; j < dots.length; j++) {
            const b = dots[j];
            if (Math.abs(a.col - b.col) > 1 || Math.abs(a.row - b.row) > 1) continue;
            const ddx = a.x - b.x;
            const ddy = a.y - b.y;
            const d2 = ddx * ddx + ddy * ddy;
            if (d2 < 780) {
              const lineAlpha = Math.min(0.28, (a.alpha + b.alpha) * 0.14);
              ctx.strokeStyle = (a.gold || b.gold)
                ? `rgba(197, 160, 89, ${lineAlpha})`
                : `rgba(16, 185, 129, ${lineAlpha})`;
              ctx.beginPath();
              ctx.moveTo(a.x, a.y);
              ctx.lineTo(b.x, b.y);
              ctx.stroke();
            }
          }
        }

        // Draw glowing nodes
        for (const d of dots) {
          const radius = 1.45 + d.boost * 2.1;
          if (d.boost > 0.25 || d.alpha > 0.65) {
            ctx.beginPath();
            ctx.arc(d.x, d.y, radius * 2.6, 0, Math.PI * 2);
            ctx.fillStyle = d.gold
              ? `rgba(197, 160, 89, ${d.alpha * 0.18})`
              : `rgba(16, 185, 129, ${d.alpha * 0.18})`;
            ctx.fill();
          }

          ctx.beginPath();
          ctx.arc(d.x, d.y, radius, 0, Math.PI * 2);
          ctx.fillStyle = d.gold
            ? `rgba(197, 160, 89, ${d.alpha})`
            : `rgba(16, 185, 129, ${d.alpha})`;
          ctx.fill();
        }
        requestAnimationFrame(draw);
      }
      draw();
    </script>
    </body>
    </html>
    """