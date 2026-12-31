// SPDX-License-Identifier: GPL-3.0-or-later
// Sound in flight: tones for the spray cue, a voice for the calls. Played by the PC app, from the flight sent by the tablet.
"use strict";
(function () {
  let ctx = null, offTrack = 0, lastMsg = "";
  const mode = () => S.info.settings.audio;
  const synth = window.speechSynthesis || null;

  /** Short tones: [frequency Hz, start s, length s]. */
  const TONES = { on: [[660, 0, 0.12], [880, 0.14, 0.18]], off: [[880, 0, 0.12], [660, 0.14, 0.18]],
    stop: [[440, 0, 0.1], [440, 0.16, 0.1], [440, 0.32, 0.1]], info: [[520, 0, 0.12]] };
  function tone(kind) {
    if (mode() === "off") return;
    try {
      ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
      if (ctx.state === "suspended") ctx.resume();
      for (const [f, at, len] of TONES[kind]) {
        const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + at;
        o.type = kind === "stop" ? "square" : "sine";
        o.frequency.value = f;
        g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(kind === "stop" ? 0.12 : 0.25, t + 0.015); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
        o.connect(g); g.connect(ctx.destination); o.start(t); o.stop(t + len + 0.02);
      }
    } catch (e) { /* no sound card: the screen still shows everything */ }
  }
  const voiceFor = (lang) => (synth ? synth.getVoices().find((v) => v.lang && v.lang.toLowerCase().startsWith(lang)) : null);
  /** Says the French text with a French voice when Windows has one, the English text otherwise. */
  function say(en, fr) {
    if (mode() !== "voice" || !synth) return;
    const v = (S.lang === "fr" && fr && voiceFor("fr")) || voiceFor("en"), u = new SpeechSynthesisUtterance(v && v.lang.toLowerCase().startsWith("fr") ? fr : en);
    if (v) { u.voice = v; u.lang = v.lang; } else u.lang = "en-US";
    u.rate = 1.05;
    try { synth.speak(u); } catch (e) { /* tones still play */ }
  }
  const both = (k, a = []) => [I18N.en[k], I18N.fr[k]].map((s) => s.replace(/\{(\d)\}/g, (_, d) => a[+d]));

  /** Compares two states of the flight and plays what changed. Nothing on the first state or when MSFS is not connected. */
  window.flightSounds = function (prev, cur) {
    const a = prev && prev.live, b = cur && cur.live;
    if (!a || !b || !cur.connected || b.t === a.t) { if (cur && cur.messages[0]) lastMsg = cur.messages[0].text; return; }
    if (b.s !== a.s) {
      if (b.s === "on") { tone("on"); say(...both("say_on")); }
      else if (b.s === "stop") { tone("stop"); say(...both(b.ft > 200 ? "say_high" : "say_slow")); }
      else if (a.s === "on") { tone("off"); say(...both("say_off")); }
    }
    if (b.ph === "runin" && a.ph !== "runin" && a.ph !== "spray") { tone("info"); say(...both("say_runin", [b.p + 1])); }
    const out = b.ph === "spray" && b.s === "on" && b.r != null && Math.abs(b.r) > cur.geometry.tol_m;
    offTrack = out ? offTrack + 1 : 0;
    if (offTrack === 2) say(...both(b.r > 0 ? "say_left" : "say_right"));
    const m = cur.messages[0];
    if (m && m.text !== lastMsg) { lastMsg = m.text; if (b.s !== "on") tone("info"); say(m.text, m.text_fr); }
  };
  window.cycleAudio = async function () {
    const order = ["voice", "tones", "off"], next = order[(order.indexOf(mode()) + 1) % 3];
    S.info.settings = await api("/api/settings", { audio: next });
    if (synth) synth.cancel();
    tone("info"); say(...both("say_test"));
    window.renderFlight();
  };
  // What this PC can play, for the build check: a count and the voice languages, nothing else.
  setTimeout(() => {
    const v = synth ? synth.getVoices() : [];
    let state = "none";
    try { state = new (window.AudioContext || window.webkitAudioContext)().state; } catch (e) { /* none */ }
    api("/api/audio/status", { voices: v.length, langs: v.map((x) => x.lang), context: state }).catch(() => {});
  }, 4000);
  if (synth) synth.getVoices(); // starts loading the list
})();
