# OCR Notes for Historical Texts (Talkie context)

From the Talkie project report:

- Conventional OCR systems on pre-1931 scans often achieve only ~30 % of the learning efficiency of human-transcribed text.
- Simple regex cleaning can recover a substantial portion of the lost performance.
- Modern vision-language models used for OCR can introduce anachronistic hallucinations (modern facts inserted into historical text). This defeats the purpose of a strict knowledge-cutoff model.
- The Talkie team is developing a dedicated “vintage OCR” system to improve transcription quality without modern contamination.

Practical advice:
1. Prefer post-processed OCR fields when available (Institutional Books provides both original and cleaned versions).
2. Run basic cleaning: normalize whitespace, fix common OCR confusions (rn → m, etc.), remove obvious headers/footers.
3. Keep provenance: always record which OCR version and which source volume you used.
4. For high-stakes classical AI archives, consider human or semi-automated verification of key reference works.
