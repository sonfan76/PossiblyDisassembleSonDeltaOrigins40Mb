# CC0 1.0 Public Domain - GNU Binutils build script for 12-Tone Torus M68K ROM
AS          = m68k-linux-gnu-as
LD          = m68k-linux-gnu-ld
OBJCOPY     = m68k-linux-gnu-objcopy
PYTHON      = python3

ROM         = 12t438.bin
ASM         = 12t438.asm
OBJ         = 12t438.o
LDS         = rom.ld
GEN         = generate_12_tone_torus-v438-cc0.py
PDF         = 12_tone_torus_master_grimoire_5pp_clearkeys_140pp-v438.pdf
EXTRA_FLAGS ?=

.PHONY: all rom slave-stub regen-asm regen-asm-album regen-asm-4mb docs docs-full docs-pod clean

all: rom

rom: $(ROM)

$(ROM): $(ASM)
	awk ' \
	BEGIN { g="TOP" } \
	{ \
	  s = $$0; sub(/;.*/, "", s); \
	  if (match(s, /^[A-Za-z_][A-Za-z0-9_]*:/)) { g = substr(s, 1, RLENGTH-1) } \
	  if (match(s, /^[ \t]*org[ \t]+\$$([0-9A-Fa-f]+)/)) { \
	    addr = s; sub(/^[ \t]*org[ \t]+\$$/, "", addr); sub(/[^0-9A-Fa-f].*/, "", addr); \
	    print " section .sec_" addr; next \
	  } \
	  line = $$0; \
	  while (match(line, /(^|[^A-Za-z0-9_])\.[A-Za-z_][A-Za-z0-9_]*/)) { \
	    pre = substr(line, 1, RSTART-1); \
	    tok = substr(line, RSTART, RLENGTH); \
	    sub(/\./, "_L_" g "_", tok); \
	    line = pre tok substr(line, RSTART+RLENGTH) \
	  } \
	  if (s ~ /^[ \t]+[A-Za-z]/ && s !~ /^[ \t]*(dc\.|ds\.|dcb\.|equ|set|if|else|endif|end|org|even|align|section|include|incbin)[ \t\r\n]/i) { \
	    print " even" \
	  } \
	  print line \
	}' $(ASM) | $(AS) -m68000 --mri -o $(OBJ) -
	$(OBJCOPY) \
	  $$(awk '/^[ \t]*org[ \t]+\$$([0-9A-Fa-f]+)/ { \
	    addr=$$0; sub(/^[ \t]*org[ \t]+\$$/, "", addr); sub(/[^0-9A-Fa-f].*/, "", addr); \
	    printf "--set-section-flags .sec_%s=alloc,load,contents ", addr \
	  }' $(ASM)) $(OBJ)
	awk ' \
	BEGIN { print "OUTPUT_FORMAT(binary)\nSECTIONS {" } \
	/^[ \t]*org[ \t]+\$$([0-9A-Fa-f]+)/ { \
	  addr=$$0; sub(/^[ \t]*org[ \t]+\$$/, "", addr); sub(/[^0-9A-Fa-f].*/, "", addr); \
	  vma = strtonum("0x" addr); \
	  if (vma == 512) vma = 514; \
	  printf "  .sec_%s 0x%X : AT(0x%X) { *(.sec_%s) }\n", addr, vma, vma, addr \
	} \
	END { print "}" }' $(ASM) > $(LDS)
	$(LD) -T $(LDS) -o $(ROM) $(OBJ)

# Generate standalone 32 KiB 2nd-console DE-9 link slave stub assembly
slave-stub: $(GEN)
	$(PYTHON) $(GEN) --slave-stub-asm slave_stub.asm

# Regenerate default 256 KiB ROM assembly (synth/theory engine only)
regen-asm: $(GEN)
	$(PYTHON) $(GEN) --no-album $(EXTRA_FLAGS) --genesis-asm $(ASM)

# Regenerate assembly including the built-in chiptune album
regen-asm-album: $(GEN)
	$(PYTHON) $(GEN) $(EXTRA_FLAGS) --genesis-asm $(ASM)

# Regenerate 4.00 MiB flat linear flashcart ROM assembly
regen-asm-4mb: $(GEN)
	$(PYTHON) $(GEN) --no-album --max-rom-mb 4.00 --pad-to-max-rom $(EXTRA_FLAGS) --genesis-asm $(ASM)

# Generate 140-page compact PDF music theory grimoire (5 atlas keys/page)
docs: $(GEN)
	$(PYTHON) $(GEN) --book --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o $(PDF)

# Generate 787-page full-page vertical fretboard atlas grimoire (1 key/page)
docs-full: $(GEN)
	$(PYTHON) $(GEN) --book --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_master_grimoire_clearkeys_787pp-v438.pdf

# Generate print-on-demand color paperback interior + wrap cover PDFs
docs-pod: $(GEN)
	$(PYTHON) $(GEN) --pod color --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_pb_clearkeys_140pp-v438.pdf

clean:
	rm -f $(OBJ) $(ROM) $(LDS) 12t438_gas.bin slave_stub.asm *.pdf
