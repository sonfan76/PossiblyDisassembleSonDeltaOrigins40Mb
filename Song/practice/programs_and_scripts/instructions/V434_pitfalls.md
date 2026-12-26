# 12-Tone Torus \u2014 Engineering Pitfalls & Post-Mortems (v434)

## 1. Dirty Upper Word in `d0.l` Before `adda.l d0,a0` (Fixed in v434)
* **Symptom:** Intermittent BlastEm hard freeze (`machine freeze due to read from address C56F9C..DC6F9C` in `v433`, `C86FA0` in `v433a1`, `C5554C` in `v424`, `D7C1E0` in `v382`) during `VOICE DETUNE` `DRIFT` modes (`SOFT DRIFT`, `WARM DRIFT`, `WILD DRIFT`, `LUSH+DRIFT`), preceded by a single low note glitch.
* **Why Initial Surface Guesses Failed:** Reading `02:00016F9A` in `vasmm68k_mot -L` without adding the section base (`org0003:200` + `$10000` bank/offset context -> `$00026FA0`) pointed at `BookSpriteTiles` instead of `ScaleTable` (`$00026FA0`).
* **Exact Mechanism:** `move.w RAM_SCALE_IDX,d0` and `lsl.w #6,d0` only write bits `15..0` of `d0`, leaving dirty upper-word residue (`$00C3..$00DA`) in `d0.l`. Executing 32-bit `adda.l d0,a0` added `$00C60000` to `ScaleTable` (`$00026FA0`), jumping into unmapped 68000 bus space (`$C86FA0`).
* **Rule:**
  * For tables `< 32 KB` (`ScaleTable`, `ScaleColors`, `PlaybookTable`), **always** use 16-bit **`adda.w d0,a0`** or `(a0,d0.w)`. On the 68000, `adda.w` sign-extends `d0.w` to 32 bits and adds onto the full 32-bit pointer in `a0`\u2014100% safe even on 2 TiB FEVERDREAM ROMs.
  * For tables `>= 32 KB` (`FMPatchBank`, `PCMWaveNames`), explicitly clear bits `31..16` with `andi.l #$0000FFFF,d0` or `mulu.w` before `adda.l d0,a0`.

## 2. Diagnostic Gold Standard: `+4 Byte` Listing Shift Proof
\u2022 When debugging any BlastEm unmapped bus read (XXYYYY), compile with /opt/BIN/vasmm68k_mot -Fbin -L out.lst -o /dev/null out.asm, insert a known 4-byte instruction, and verify whether YYYY shifts by +4. Matching the shifted low 16 bits against .lst symbols immediately isolates the exact ROM table or instruction causing the fault.

3. Register Clobber Across WriteVoicePitch

\u2022 When STEREO PAN is PIANO 5-V (3) or PIANO 88(1-V) (4), WriteVoicePitch tail-calls ApplyPianoPan0/1 -> CalcPianoPanB4 -> ApplyAutoVibB4, which overwrites a2 (lea AutoVibLeadTbl,a2). Any routine looping with a2 across jsr WriteVoicePitch (such as .SustDriftLp in UpdateLiveScaleSynth) must save and restore a2 (movem.l d5/a2/a4,-(sp)).

4. Patcher & 68000 Code Rules

\u2022 Never Stack Broken Patches: If make_vXXXa_1.py fails a test, discard the broken output and regenerate a fresh make_vXXXa_1.py directly from the last verified release (v434).
\u2022 Strict String & Comment Formatting: Always emit assembly lines as single-line double-quoted strings (zero triple quotes), with an inline ; comment and [TAG] on every added or modified line.
\u2022 Even Work RAM Alignment: Keep all .w and .l Work RAM variables ($FFxxxx) on even addresses ($FFAE42 is next free). Odd addresses crash real 68000 hardware and BlastEm with an Address Error exception.
EOF
