# 12-Tone Torus — Engineering Pitfalls & Operational Guardrails

This document records verified technical pitfalls, hardware/emulator traps, and codebase invariants encountered during `v436`–`v438` development.

---

## 1. Large File (`1.7 MB`) Context & Patching Pitfalls
* **Pitfall:** Passing the entire `generate_12_tone_torus-vXXX-cc0.py` (~1.7 MB, 23,000+ lines) into an LLM prompt causes context truncation (~70 KB preview), risking hallucinated line context or broken edits.
* **Guardrail:**
  * Always inspect target routines locally using `grep -n -C <N>` and `sed -n '<start>,<end>p'` before writing a patch.
  * Write standalone Python patcher scripts (`make_vXXXa_N.py`) that use single-match assertions (`assert txt.count(old) == 1`) and enforce **`v413` outer byte-exact parity** (`orig_pre` + `rom_sec` + `orig_post` between `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`) plus `compile(out, DST, "exec")`.
  * Deliver patchers as standalone `.py` files (edited with `nedit`), not inline `cat << 'EOF'` heredocs.

---

## 2. 5-Slot vs. 6-Slot MIDI & Joypad Voice Loops
* **Pitfall:** Core arrays (`RAM_MIDI_NOTES` at `$FF0174`, `RAM_MIDI_AGES` at `$FF017E`, `RAM_SLIDE_CUR`) are fixed at **5 words (`slots 0..4`)** for layout parity. Adding a 6th voice (`RAM_MIDI_NOTE5` at `$FFAE52`) to the synthesizer without updating every consumer leaves UI visualizers out of sync (e.g., Torus lights up 6 notes while Guitar Atlas `[GTR]` or Scale Detector only lights up 5).
* **Guardrail:** Whenever touching voice-slot loops, audit **all** consumers:
  1. Voice allocator & Note-Off (`PmbNoteOnNorm`, `.MOffLp`)
  2. Sustain flush & arpeggiator (`FlushMidiSustain`, `TickMidiArp`)
  3. Torus ring visualizer (`RebuildMidiTorus`)
  4. Guitar Atlas fretboard (`AtlasCheckExactSemi`)
  5. Scale Detector keyboard, collector, and panic reset (`.DgksChkLive`, `DetectCollectNotes`, `DetectResetBuffer`)
  * Always gate slot-5 (`$FFAE52`) reads behind `tst.w RAM_MIDI_6VOICE_FM_CH6` so `SYNTH 14`, `5-V POLY`, and `GM MULTI` keep 100% `v437` parity.

---

## 3. Dual-Genesis Launcher (`start_dual_genesis_studio.py`) RAM Pokes
* **Pitfall:** `start_dual_genesis_studio.py` configures Window 1 (`SLAVE`) by writing directly to BlastEm's shared-memory Work RAM (`sb + offset`), which **bypasses** the ROM's `.EditLinkRole` menu handler. Previously, writing `1` to `sb + 0x018E` (`RAM_MIDI_MODE`) left the Slave stuck in `5-V POLY` with `RAM_MIDI_6VOICE_FM_CH6` (`$FFAE50`) = `0`.
* **Guardrail:** When auto-configuring Slave in `start_dual_genesis_studio.py`, write **both**:
  * `sb + 0x018E` (`RAM_MIDI_MODE`) = `3` (`6-V POLY`)
  * `sb + 0xAE50` (`RAM_MIDI_6VOICE_FM_CH6`) = `1`
* **Permissions Reminder:** Always use lowercase `chmod +x` (not uppercase `chmod +X`, which does not add execute bits to non-executable files).

---

## 4. Running 5.0 GB (`EXP-8BIT-SSF2`) ROMs in BlastEm on 8 GB RAM Machines
* **Pitfall:** Full-album builds (`12_tone_torus_vXXX_feverdream_5gb.bin`) are **5.0 GiB** (`4095.94 MiB` ROM + SSF2 header). On a machine with `7.4 GiB` physical RAM and only `976 MiB` swap (~`4.7–5.1 GiB` available), BlastEm's `malloc()` + byte-swap buffer immediately triggers the Linux kernel OOM killer (`Killed`).
* **User/Path Trap:** `blastem` is installed in `r00t`'s user PATH (not `root`'s PATH), while `swapon` / `fallocate` require `root`.
* **Guardrail:**
  1. As `root`, create a temporary 6 GB swapfile before launching a 5 GB ROM:
     ```bash
     fallocate -l 6G /swap5gb && chmod 600 /swap5gb && mkswap /swap5gb && swapon /swap5gb
     ```
  2. Launch BlastEm as `r00t` with `ulimit -v unlimited`:
     ```bash
     ulimit -v unlimited && DISPLAY="${DISPLAY:-:0}" XAUTHORITY="${XAUTH:-$HOME/.Xauthority}" blastem /path/to/5gb.bin
     ```
  3. **Mandatory Cleanup (as `root`):** Always remove the temporary swapfile and 5 GB test ROM on `/` immediately after testing so root disk space is not exhausted:
     ```bash
     swapoff /swap5gb && rm -f /swap5gb /12_tone_torus_v437a2_feverdream_5gb.bin && free -h
     ```

---

## 5. Chromatic Scale (`60/60`) Joypad State & `RESET ALL`
* **Pitfall:** Playing Joypad controller buttons `8..12` on `60/60 CHROMATIC SCALE` when stale tuning/warp state is present can shift intervals across subsequent scales until reset.
* **Guardrail:** Triggering **`RESET ALL`** on Settings Page 2 immediately clears the stale state and restores clean intervals across all 60 scales (including Chromatic).
