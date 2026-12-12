// Warning lamp + buzzer in the app: mirrors the greenhouse's real outputs, and beeps on this device.
let on = false, timer = null, audio = null;
let muted = false;
try { muted = localStorage.getItem('sf_muted') === '1'; } catch { /* private mode */ }

// Browsers only allow sound after the user has touched the page once.
document.addEventListener('pointerdown', () => {
  try { audio ||= new AudioContext(); audio.resume(); } catch { /* no audio on this device */ }
});

function beep() {
  if (!audio || muted) return;
  const o = audio.createOscillator(), g = audio.createGain(), t = audio.currentTime;
  o.type = 'square'; o.frequency.setValueAtTime(880, t); o.frequency.setValueAtTime(660, t + .18);
  g.gain.setValueAtTime(.12, t); g.gain.exponentialRampToValueAtTime(.001, t + .38);
  o.connect(g).connect(audio.destination); o.start(t); o.stop(t + .4);
}

export function setBuzzer(active) {
  if (active === on) return;
  on = active;
  clearInterval(timer);
  if (on) { beep(); timer = setInterval(beep, 700); }
}

export function toggleSound() {
  muted = !muted;
  try { localStorage.setItem('sf_muted', muted ? '1' : '0'); } catch { /* private mode */ }
}

const TEXT = {
  green: ['All clear', 'Lamp off'],
  orange: ['Problem to fix', 'Orange lamp on'],
  red: ['Fire!', 'Red lamp on'],
};

export function signalBar(st) {
  if (st.offline) return `<div class="signals off"><span class="lamp"></span>
    <span class="ltx"><b>System offline</b><small>Lamp off · buzzer silent</small></span>
    <button data-action="demo-start">Start simulation</button></div>`;
  const lamp = st.actuators.lamp || 'green', buzz = st.actuators.buzzer;
  const [title, sub] = TEXT[lamp];
  return `<div class="signals ${lamp}">
    <span class="lamp" aria-hidden="true"></span>
    <span class="ltx"><b>${title}</b><small>${sub} · buzzer ${buzz ? 'sounding' : 'silent'}</small></span>
    <button data-action="sound" aria-pressed="${!muted}">${muted ? 'Sound off' : 'Sound on'}</button></div>`;
}
