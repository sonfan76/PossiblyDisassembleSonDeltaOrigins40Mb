import os
import numpy as np
import basic_pitch
from basic_pitch.inference import predict as bp_predict

ONNX_MODEL = os.path.join(os.path.dirname(basic_pitch.__file__), "saved_models/icassp_2022/nmp.onnx")

def snap_chromatic_ym(midi_val):
    semi = int(round(midi_val)) - 53
    while semi < 0:
        semi += 12
    while semi > 24:
        semi -= 12
    return semi

def transcribe_neural_bp(wav_path, grid_times, min_midi, max_midi, voices=1, onset_th=0.45, frame_th=0.32, amp_pct=35):
    """
    Uses Spotify Basic-Pitch ONNX neural model to extract discrete note events
    (start_sec, end_sec, pitch_midi, amplitude), gated by amplitude percentile
    and assigned cleanly into monophonic/polyphonic YM2612 step tracks.
    """
    _, _, note_events = bp_predict(
        wav_path,
        ONNX_MODEL,
        onset_threshold=onset_th,
        frame_threshold=frame_th,
        minimum_note_length=95,
    )
    events = [(s, e, p, a) for (s, e, p, a, *_) in note_events if min_midi <= p <= max_midi and s < grid_times[-1]]
    if not events:
        return ([255] * 1024, [255] * 1024) if voices > 1 else [255] * 1024

    amp_cut = float(np.percentile([x[3] for x in events], amp_pct))
    events = [x for x in events if x[3] >= amp_cut]

    step_cands = [[] for _ in range(1024)]
    for s_sec, e_sec, pitch_m, amp in events:
        s_idx = int(np.clip(np.searchsorted(grid_times, s_sec), 0, 1023))
        e_idx = int(np.clip(np.searchsorted(grid_times, e_sec), s_idx + 1, 1024))
        step_cands[s_idx].append((pitch_m, amp, e_idx))

    v1, v2 = [255] * 1024, [255] * 1024
    hold1, hold2 = 0, 0
    for s in range(1024):
        cands = step_cands[s]
        if cands:
            # Sort by perceptual prominence (amplitude + upper-register clarity)
            cands_sorted = sorted(cands, key=lambda x: x[1], reverse=True)
            p1, _, e1 = cands_sorted[0]
            v1[s] = snap_chromatic_ym(p1)
            hold1 = e1
            if voices > 1:
                # Pick a distinct second harmony pitch (>= 3 semitones away) if present
                alt = [c for c in cands_sorted[1:] if abs(c[0] - p1) >= 3]
                p2, _, e2 = alt[0] if alt else cands_sorted[0]
                v2[s] = snap_chromatic_ym(p2)
                hold2 = e2
        else:
            if s < hold1:
                v1[s] = 254
            if voices > 1 and s < hold2:
                v2[s] = 254
    return (v1, v2) if voices > 1 else v1

