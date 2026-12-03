A nightmare world where we try to stuff mp3s through a neural net into the genesis asm generator in the python script.
It doesn't work very well.

neural_midi_v53 is the one to use, IIRC:
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL && ~/.venv/bin/python3 neural_midi_v53.py 1_Unlock_the_Gate.mp3 --track-idx 0 --save-midi && cp album_tracks_v39.py ~/test3/testmore/

album_tracks_v39.py is also an important file: where the song data is deposited.
neural_ also makes midis...

There are lots of older experimental versions, here is the file listing, newer at the top.
r00t@devuan:~/Downloads/NTRET/videofy/Clip_Sport/ALL$ ls -lah --sort=time
total 240M
-rw-r--r-- 1 r00t r00t 1.3M Dec  3 17:01 album_tracks_v39.py
drwxr-xr-x 2 r00t r00t 4.0K Dec  3 17:01 __pycache__
-rw-r--r-- 1 r00t r00t  26K Dec  3 17:01 1_Unlock_the_Gate_bass_neural.mid
-rw-r--r-- 1 r00t r00t  22K Dec  3 17:01 1_Unlock_the_Gate_other_neural.mid
drwxr-xr-x 4 r00t r00t 4.0K Dec  3 16:57 .
-rw-r--r-- 1 r00t r00t 9.2K Dec  3 16:56 neural_midi_v53.py
-rw-r--r-- 1 r00t r00t  16K Dec  3 16:37 demucs_aubio_to_ym2612_v51.py
-rw-r--r-- 1 r00t r00t 3.6K Dec  3 16:37 fullrange_6stem_v51.py
-rw-r--r-- 1 r00t r00t 5.9K Dec  3 16:37 make_fullrange_v51.py
-rw-r--r-- 1 r00t r00t 3.3K Dec  3 16:22 spectral_6stem_v48.py
-rw-r--r-- 1 r00t r00t 1.3M Dec  3 16:22 pre_v50_album_tracks_v39.py
-rw-r--r-- 1 r00t r00t 3.5K Dec  3 16:22 update_v50_peaks.py
-rw-r--r-- 1 r00t r00t 3.3K Dec  3 16:22 pre_v50_spectral_6stem_v48.py
-rw-r--r-- 1 r00t r00t 3.5K Dec  3 16:08 fix_6stem_energy.py
-rw-r--r-- 1 r00t r00t 1.3M Dec  3 16:08 pre_v49_album_tracks_v39.py
-rw-r--r-- 1 r00t r00t 2.5K Dec  3 16:08 pre_v49_spectral_6stem_v48.py
drwxr-xr-x 4 r00t r00t 4.0K Dec  3 15:34 demucs_out
-rw-r--r-- 1 r00t r00t  815 Dec  3 15:30 fix_spectral_6stem.py
-rw-r--r-- 1 r00t r00t  16K Dec  3 15:27 demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t  16K Dec  3 15:27 pre_v48_spectral_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 2.7K Dec  3 15:27 wire_v48_spectral.py
-rw-r--r-- 1 r00t r00t 2.5K Dec  3 15:12 neural_bp_engine.py
-rw-r--r-- 1 r00t r00t 8.9K Dec  3 15:12 stem_closed_loop_v46.py
-rw-r--r-- 1 r00t r00t  15K Dec  3 15:12 pre_v48_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 3.4K Dec  3 15:12 update_v48_groove.py
-rw-r--r-- 1 r00t r00t 2.5K Dec  3 15:12 pre_v48_neural_bp_engine.py
-rw-r--r-- 1 r00t r00t 8.8K Dec  3 15:12 pre_v48_stem_closed_loop_v46.py
-rw-r--r-- 1 r00t r00t 5.5K Dec  3 12:58 wire_transcriber_cli.py
-rw-r--r-- 1 r00t r00t  14K Dec  3 12:57 pre_neural_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 7.6K Dec  3 12:57 pre_neural_stem_closed_loop_v46.py
-rw-r--r-- 1 r00t r00t  14K Dec  3 12:48 pre_v47_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 2.3K Dec  3 12:48 update_v47_selective_bend.py
-rw-r--r-- 1 r00t r00t 7.3K Dec  3 12:48 pre_v47_stem_closed_loop_v46.py
-rw-r--r-- 1 r00t r00t  322 Dec  3 12:34 fix_sec_scores.py
-rw-r--r-- 1 r00t r00t 1.3K Dec  3 12:33 wire_v46.py
-rw-r--r-- 1 r00t r00t  11K Dec  3 12:25 update_mp3_extractor_v46.py
-rw-r--r-- 1 r00t r00t  16K Dec  3 12:25 pre_v46_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 9.9K Dec  3 12:11 update_closed_loop_v2.py
-rw-r--r-- 1 r00t r00t  17K Dec  3 12:10 pre_v45_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 6.9K Dec  3 11:58 add_closed_loop.py
-rw-r--r-- 1 r00t r00t  13K Dec  3 11:58 pre_closedloop_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t  13K Dec  3 11:42 pre_groove_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 8.0K Dec  3 11:42 update_real_groove.py
-rw-r--r-- 1 r00t r00t  12K Dec  3 11:32 pre_v43_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 4.0K Dec  3 11:32 update_to_cqt_v43.py
-rw-r--r-- 1 r00t r00t 4.6K Dec  3 11:25 fix_blastem_issues.py
-rw-r--r-- 1 r00t r00t  12K Dec  3 11:25 pre_blastem_fix_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 2.0K Dec  3 11:12 fix_gfunk_melody.py
-rw-r--r-- 1 r00t r00t  11K Dec  3 11:11 pre_gfunk_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t  14K Dec  3 11:00 pre_clap_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t  14K Dec  3 10:19 prev_v42_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 4.5K Dec  3 09:35 upgrade_v42_extractor.py
-rw-r--r-- 1 r00t r00t 1.3M Dec  3 09:28 bump_t1_album_tracks_v39.py
-rw-r--r-- 1 r00t r00t  13K Dec  3 09:28 bump_t1_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 2.2K Dec  3 09:21 fix_clean.py
-rw-r--r-- 1 r00t r00t 2.1K Dec  3 09:16 fix_dyn_adaptive.py
-rw-r--r-- 1 r00t r00t 2.1K Dec  3 09:05 patch_dynamic_sw.py
-rw-r--r-- 1 r00t r00t  11K Dec  3 09:04 coolguy_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 2.2K Dec  3 08:54 patch_timbre.py
-rw-r--r-- 1 r00t r00t 9.1K Dec  3 08:52 angrynes_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 8.2K Dec  3 08:47 cool3voice_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 8.6K Dec  3 08:43 sneshappyrpg_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t 7.3K Dec  3 08:39 weird_demucs_aubio_to_ym2612.py
-rw-r--r-- 1 r00t r00t  13K Dec  3 06:41 transcribe_v38.py
-rw-r--r-- 1 r00t r00t  341 Dec  3 06:41 upgrade_1024.py
-rw-r--r-- 1 r00t r00t 7.1K Dec  3 06:35 tr38_2.txt
-rw-r--r-- 1 r00t r00t 5.9K Dec  3 06:31 tr38_1.txt
-rw-r--r-- 1 r00t r00t 8.3M Dec  3 06:24 zz9_E40_JP86_M68K_Dawn__The_Software_Is_Free___BONUS.mp3
-rw-r--r-- 1 r00t r00t 9.7M Dec  3 06:24 zz9_E38_DO_Remember_the_Fire_1983___BONUS.mp3
-rw-r--r-- 1 r00t r00t 9.5M Dec  3 06:24 zz9_E35_DO_When_born_in_the_dark_BONUS.mp3
-rw-r--r-- 1 r00t r00t 8.0M Dec  3 06:24 zz9_E31_MJ_Smooth_Disassembler_2.mp3
-rw-r--r-- 1 r00t r00t  79K Dec  3 06:24 zz9_E33______silence.mp3
-rw-r--r-- 1 r00t r00t 4.2M Dec  3 06:24 xx9_B13_DrgnFrcMtl_HP_FOR_COPYLEFT.mp3
-rw-r--r-- 1 r00t r00t 4.6M Dec  3 06:24 xx7_BLOOD_RED_SKIES_1.mp3
-rw-r--r-- 1 r00t r00t 9.0M Dec  3 06:24 C28_IM_Break_the_Vault.mp3
-rw-r--r-- 1 r00t r00t 8.5M Dec  3 06:24 C27_DK_DISASSEMBLE_.mp3
-rw-r--r-- 1 r00t r00t 8.6M Dec  3 06:24 C26_DK_DISASSEMBLE.mp3
-rw-r--r-- 1 r00t r00t 8.6M Dec  3 06:24 C24_YM_Copyleft_Dawn.mp3
-rw-r--r-- 1 r00t r00t 7.8M Dec  3 06:24 C20_M68K_under_Blood_Red_Skies.mp3
-rw-r--r-- 1 r00t r00t 5.2M Dec  3 06:24 C16___AX_6_FTS_.mp3
-rw-r--r-- 1 r00t r00t 8.8M Dec  3 06:24 B17_IM_Free_the_Software__.mp3
-rw-r--r-- 1 r00t r00t 7.4M Dec  3 06:24 B16_JP_HP_For_Freedom_.mp3
-rw-r--r-- 1 r00t r00t 9.2M Dec  3 06:24 B10_IM_Free_the_Software.mp3
-rw-r--r-- 1 r00t r00t 4.2M Dec  3 06:24 ASM_For_Free___.mp3
-rw-r--r-- 1 r00t r00t 5.4M Dec  3 06:24 1_Unlock_the_Gate.mp3
-rw-r--r-- 1 r00t r00t 8.9M Dec  3 06:24 zz9_E39_JP86_M68K_Dawn__The_Software_Is_Free_BONUS.mp3
-rw-r--r-- 1 r00t r00t 9.3M Dec  3 06:24 zz9_E37_DO_Remember_the_Fire_1983_BONUS.mp3
-rw-r--r-- 1 r00t r00t 9.1M Dec  3 06:24 zz9_E36_DO_When_born_in_the_dark___BONUS.mp3
-rw-r--r-- 1 r00t r00t 8.1M Dec  3 06:24 zz9_E30_MJ_Smooth_Disassembler1.mp3
-rw-r--r-- 1 r00t r00t 3.9M Dec  3 06:24 xx9_B12_NuMtl_HP_FOR_COPYLEFT.mp3
-rw-r--r-- 1 r00t r00t 8.0M Dec  3 06:24 C29_IM_Break_the_Vault_.mp3
-rw-r--r-- 1 r00t r00t 7.7M Dec  3 06:24 C25_YM_Copyleft_Dawn_.mp3
-rw-r--r-- 1 r00t r00t 8.0M Dec  3 06:24 C21_M68K_under_Blood_Red_Skies_.mp3
-rw-r--r-- 1 r00t r00t 5.5M Dec  3 06:24 C15___AX_6_FTS.mp3
-rw-r--r-- 1 r00t r00t 8.2M Dec  3 06:24 B15_JP_HP_For_Freedom.mp3
-rw-r--r-- 1 r00t r00t 9.5M Dec  3 06:24 B11_IM_Free_the_Software_.mp3
-rw-r--r-- 1 r00t r00t 4.2M Dec  3 06:24 ASM_FOR_FREE.mp3
-rw-r--r-- 1 r00t r00t 4.2M Dec  3 06:24 ASM_For_Free____.mp3
-rw-r--r-- 1 r00t r00t 4.2M Dec  3 06:24 ASM_For_Free__.mp3
-rw-r--r-- 1 r00t r00t 5.3M Dec  3 06:24 4_Unlock_the_Gate___.mp3
-rw-r--r-- 1 r00t r00t 2.2M Dec  3 06:24 3_Mstyle_Free_the_Source__.mp3
-rw-r--r-- 1 r00t r00t 2.2M Dec  3 06:24 2_Free_the_Source_.mp3
drwxr-xr-x 5 r00t r00t 4.0K Dec  3 06:24 ..
r00t@devuan:~/Downloads/NTRET/videofy/Clip_Sport/ALL$ 

