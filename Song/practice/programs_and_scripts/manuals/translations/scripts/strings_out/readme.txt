these are "base" string files, that work with the _ja.py files to be translated, once they are translated something like this occurs:

cd ~/prototype
cp -r ja_clean_proxy ja_tails
cd ja_tails
mkdir -p ja_tails_json_strings strings_translated
cp ../maschinetranslatedmaybe/another/ja_tails/*_compact_ja_tails.json ja_tails_json_strings/

for f in ja_tails_json_strings/*_compact_ja_tails.json; do
  base=$(basename "$f" _ja_tails.json).json
  cp "$f" "strings_translated/$base"
done

python3 build_lang.py --lang ja_tails
python3 pack_manual_ja_tails.py
python3 quickref_build_manual_ja_tails.py
python3 build_genesis_midi_diy_build_guide_ja_tails.py
