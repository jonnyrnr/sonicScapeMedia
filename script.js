// Ambient waveform background + footer year
document.getElementById('y').textContent = new Date().getFullYear();
const c = document.getElementById('wave'), x = c.getContext('2d');
let w, h, t = 0;
const fit = () => { w = c.width = innerWidth * devicePixelRatio; h = c.height = innerHeight * devicePixelRatio; };
addEventListener('resize', fit); fit();
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function draw() {
  x.clearRect(0, 0, w, h);
  for (let k = 0; k < 4; k++) {
    const g = x.createLinearGradient(0, 0, w, 0);
    g.addColorStop(0, `rgba(124,92,255,${0.35 - k * 0.07})`); g.addColorStop(1, `rgba(34,211,238,${0.35 - k * 0.07})`);
    x.strokeStyle = g; x.lineWidth = (2 - k * 0.3) * devicePixelRatio; x.beginPath();
    for (let i = 0; i <= w; i += 6) {
      const y = h * 0.62 + Math.sin(i * 0.004 + t + k) * h * 0.06 * Math.sin(t * 0.7 + k) + Math.sin(i * 0.013 - t * 1.3) * h * 0.015;
      i ? x.lineTo(i, y) : x.moveTo(i, y);
    }
    x.stroke();
  }
  t += 0.012; if (!reduce) requestAnimationFrame(draw);
}
draw();
