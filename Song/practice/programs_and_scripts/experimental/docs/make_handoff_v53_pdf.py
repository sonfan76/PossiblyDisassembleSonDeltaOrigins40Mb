#!/usr/bin/env python3
from weasyprint import HTML

html = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  @page { size: letter; margin: 0.45in; }
  body { font-family: "Liberation Sans", "DejaVu Sans", sans-serif; font-size: 9.5pt; color: #111827; line-height: 1.4; }
  h1 { font-size: 16pt; margin: 0 0 4px 0; color: #0F172A; border-bottom: 2px solid #1E293B; padding-bottom: 4px; }
  h2 { font-size: 11.5pt; margin: 12px 0 4px 0; color: #1E3A8A; border-bottom: 1px solid #CBD5E1; padding-bottom: 2px; }
  .sub { font-size: 8.5pt; color: #475569; margin-bottom: 10px; }
  table { width: 100%; border-collapse: collapse; margin: 6px 0; font-size: 8.5pt; }
  th, td { border: 1px solid #CBD5E1; padding: 4px 6px; text-align: left; vertical-align: top; }
  th { background: #F1F5F9; font-weight: bold; }
  code, pre { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 8pt; background: #F8FAFC; }
  pre { border: 1px solid #CBD5E1; padding: 6px 8px; border-radius: 4px; white-space: pre-wrap; margin: 4px 0; }
  ul { margin: 4px 0 6px 18px; padding: 0; }
  li { margin-bottom: 3px; }
</style>
</head>
<body>
<h1>12-Tone Torus &amp; Sega Genesis Album ROM — Technical Handoff (v53)</h1>
<div class="sub">Environment: Devuan Linux &bull; Toolchain: <code>vasmm68k_mot</code> (<code>/opt/BIN/vasmm68k_mot</code>), <code>blastem</code>, Python 3 + <code>~/.venv</code> (PyTorch, Demucs, Transformers/CLAP, Spotify Basic-Pitch ONNX, Librosa, SciPy, WeasyPrint)</div>

<h2>1. Critical Files &amp; Directory Layout</h2>
<table>
  <tr><th>Directory</th><th>Important Active Files</th><th>Role / Notes</th></tr>
  <tr>
    <td><code>~/test3/testmore/</code></td>
    <td>
      <code>generate_12_tone_torus-v52-cc0.py</code><br>
      <code>album_tracks_v39.py</code><br>
      <code>12_tone_torus_v52_album.asm / .bin</code><br>
      <code>pre_v48/ .. pre_v50/</code>
    </td>
    <td>
      <strong>Master Dual-Purpose Generator:</strong><br>
      Lines 1–1137: WeasyPrint 48-Scale Guitar/Keyboard PDF Book generator (MUST remain untouched).<br>
      Lines 1138–1886: 68000 Assembly ROM exporter (4 MB <code>$003FFFFF</code>, 10-voice YM2612 + PSG + DAC player).
    </td>
  </tr>
  <tr>
    <td><code>~/Downloads/NTRET/videofy/Clip_Sport/ALL/</code></td>
    <td>
      <code>neural_midi_v53.py</code><br>
      <code>demucs_aubio_to_ym2612_v51.py</code><br>
      <code>fullrange_6stem_v51.py</code><br>
      <code>neural_bp_engine.py</code><br>
      <code>stem_closed_loop_v46.py</code><br>
      <code>album_tracks_v39.py</code><br>
      <code>demucs_out/htdemucs/&lt;song&gt;/</code>
    </td>
    <td>
      <strong>Audio-to-ROM Transcription Pipeline:</strong><br>
      <code>neural_midi_v53.py</code> runs Spotify <code>Basic-Pitch</code> ONNX to extract real polyphonic <code>PrettyMIDI</code> notes + velocities, maps them via skyline voice-leading to YM2612 Ch1–Ch4 + dynamic carrier volume, and writes 7-tuple steps into <code>album_tracks_v39.py</code>.
    </td>
  </tr>
</table>

<h2>2. Hardware &amp; Binary Data Specification (v52 / v53)</h2>
<ul>
  <li><strong>ROM Size &amp; Header:</strong> 4 MB (<code>$000000–$003FFFFF</code>, 32 Megabits) so all 34–35 full-length tracks (7,168 bytes/track = ~250 KB total) fit with >3.5 MB spare.</li>
  <li><strong>Controls in BlastEm:</strong> D-Pad Left/Right = Prev/Next Scale or Track; Up/Down = Jump +/-7 scales or +/-5 tracks; <strong>Button A</strong> = Cycle <code>[GTR]</code> &rarr; <code>[PNO]</code> &rarr; <code>[ALB]</code>; <strong>Button B</strong> = Transpose Root Key (C, F#, Bb, Eb, D, A); <strong>Button C</strong> = Cycle CRAM Palette; <strong>Start</strong> = Audition Scale / Play-Stop Album Track.</li>
  <li><strong>Step Packet Format (7 Bytes per 16th-Note Step, 1,024 Steps/Track = 7,168 Bytes):</strong><br>
      <code>(ch1_lead, ch2_harmony, ch3_pad, ch4_bass, drum_id, patch_switch, carrier_tl)</code>
    <ul>
      <li><strong>Pitch bytes 0–3:</strong> <code>0..84</code> = Full 7.5-octave hardware range (<code>MIDI 24..108</code>, <code>C1..C8</code>, <code>note = midi - 24</code>); <code>254</code> = Tie/Hold; <code>255</code> = Rest/Key-Off.</li>
      <li><strong>Drum byte 4:</strong> <code>0</code> = None; <code>1</code> = 808 PCM Kick (YM2612 Ch6 DAC <code>$2A</code>); <code>2</code> = 808 PCM Snare + PSG Noise Snap; <code>3</code> = Closed Hi-Hat (SN76489 PSG Ch3 Noise).</li>
      <li><strong>Patch Switch byte 5:</strong> <code>255</code> = Keep current patch; <code>0..23</code> = Live reload FM patch on Ch1 from <code>FMPatchBank</code>.</li>
      <li><strong>Dynamic Volume byte 6:</strong> <code>8..36</code> = YM2612 carrier Total Level attenuation written live to <code>$4C/$4D/$4E</code> every step.</li>
    </ul>
  </li>
  <li><strong>10-Voice Channel Allocation:</strong> YM2612 Bank 0 Ch1 (Lead), Ch2 (+6 F-Num Stereo Harmony), Ch3 (Pad/Rhythm); Bank 1 Ch4 (FM Bass), Ch5 (-1 Octave Sub-Bass), Ch6 (15.7 kHz 8-Bit PCM DAC Drums); SN76489 PSG Ch0 (Lead Shimmer), Ch2 (Gated 3-Voice Chord Arpeggiator), Ch3 (Noise Hi-Hat).</li>
</ul>

<h2>3. Build &amp; Run Commands</h2>
<pre># 1. Transcribe a track into album_tracks_v39.py using Neural Basic-Pitch MIDI (v53):
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL
~/.venv/bin/python3 neural_midi_v53.py 1_Unlock_the_Gate.mp3 --track-idx 0 --save-midi
cp album_tracks_v39.py ~/test3/testmore/

# 2. Export 68000 ASM, assemble 4MB ROM with vasm, and launch BlastEm:
cd ~/test3/testmore
python3 generate_12_tone_torus-v52-cc0.py --genesis-asm 12_tone_torus_v52_album.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v52_album.bin 12_tone_torus_v52_album.asm
blastem 12_tone_torus_v52_album.bin</pre>

<h2>4. Key Technical Lessons &amp; Engineering Rules</h2>
<ul>
  <li><strong>Never edit main scripts in place:</strong> Always write a standalone versioned patcher (<code>make_vXX.py</code>) and verify with <code>py_compile</code> before assembling.</li>
  <li><strong>Do NOT fold pitches into 2 octaves (<code>0..24</code>):</strong> Keep full <code>MIDI - 24</code> (<code>0..84</code>) mapping and do NOT add extra octave offsets in <code>TriggerFMNote0</code> (<code>WriteVoicePitch</code> already maps <code>0..84</code> directly to YM2612 Blocks 0–7).</li>
  <li><strong>Use Neural <code>Basic-Pitch</code> MIDI events over raw STFT/CQT peaks:</strong> Raw STFT/CQT argmax grabs harmonic overtones and adjacent FFT bins; <code>Basic-Pitch</code> outputs true polyphonic MIDI note intervals and velocities.</li>
  <li><strong>Alternative for 1:1 Audio Playback:</strong> Because the ROM is already expanded to 4 MB (<code>$003FFFFF</code>), YM2612 Ch6 DAC (<code>$2A</code>) can also stream 8–11 kHz 8-bit unsigned mono PCM audio directly if exact master recording playback is desired.</li>
</ul>
</body>
</html>
"""
HTML(string=html).write_pdf("12_Tone_Torus_Genesis_Handoff_v53.pdf")
print("GENERATED 12_Tone_Torus_Genesis_Handoff_v53.pdf!")
