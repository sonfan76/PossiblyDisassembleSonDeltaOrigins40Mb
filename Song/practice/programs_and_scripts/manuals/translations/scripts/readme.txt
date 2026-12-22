These scripts are for generating the translations, JA is their base.

Commands like this are used: (using the build_lang.py here, and the _ja.py s and the other lang files)
(ja_clean_proxy has these files:
ls ~/prototype/ja_clean_proxy/
build_compendium_and_rom_builder_ja.py    build_rom_menus_ja.py
build_genesis_midi_diy_build_guide_ja.py  build_rom_quickstart_ja.py
build_lang.py                             pack_manual_ja.py
build_rom_editors_ja.py                   quickref_build_manual_ja.py
build_rom_main_hud_ja.py
)

cd ~/prototype
cp -r ja_clean_proxy en_cirno
cd en_cirno
mkdir -p en_cirno_json_strings strings_translated
cp ../maschinetranslatedmaybe/another/en_cirno/*_compact_en_cirno.json en_cirno_json_strings/

for f in en_cirno_json_strings/*_compact_en_cirno.json; do
  base=$(basename "$f" _en_cirno.json).json
  cp "$f" "strings_translated/$base"
done

python3 build_lang.py --lang en_cirno
python3 pack_manual_en_cirno.py
python3 quickref_build_manual_en_cirno.py
python3 build_genesis_midi_diy_build_guide_en_cirno.py
