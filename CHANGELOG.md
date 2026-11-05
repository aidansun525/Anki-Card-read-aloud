# Changelog

## 1.11.1 (2026-11-05)

- **Fixes updates failing on Windows** with "Access is denied ... user_files". The natural voice keeps its own Python in the add-on's user_files folder, and Windows won't let Anki move that folder aside while it's running. The add-on now closes the voice just before Anki installs an update (or deletes the add-on), and it starts again on the next card.

## 1.11 (2026-11-05)

Anatomy update, checked against every anatomical term in a full anatomy atlas.

- **About 860 new anatomy pronunciations** (2,345 in total): muscles, nerves, bones, ligaments, foramina and spaces, for example pterygoid, brachial, splanchnic, inguinal, psoas, azygos, glenoid, sternocleidomastoid's neighbours (omohyoid, sternothyroid, mylohyoid), the carpal and tarsal bones, the cranial fossae and the eponyms (Calot, Hesselbach, Kiesselbach, Denonvilliers, Morgagni).
- **Latin endings are stressed the Latin way:** tibi*AL*is, palm*AR*is, semitendin*OS*us, infraspin*AT*us, pirif*OR*mis. This rule also covers names not in the list.
- **Latin plurals** are read as plurals: rami "RAY-my", gyri "JY-ry", fasciae, papillae, sulci.
- **Joined anatomy terms** (sternocleidomastoid, pterygopalatine, thoracoacromial, iliotibial) are read in their parts, with the stress where it belongs.
- Also in this version: the **Read wrong?** button on the review screen (and Shift+T) for words the voice still gets wrong.

## 1.10 (2026-11-05)

- **Mark words the voice gets wrong.** While you review, click the new **Read wrong?** button next to Edit (or press **Shift+T**), click the words that were read wrong and press "Add to fix-it list". That's all: nothing else to do while you study.
- **Fix them yourself if you like.** In the same window, pick a word on your list and write how it sounds, in parts, with the stressed part in capitals: `im-peh-TIE-go`, `GRAN-yools`. Both voices read it that way from then on, plurals included.
- **Send the list to improve the add-on.** "Copy list" copies your fix-it list so you can paste it into a GitHub issue; the fixes then go into the next version for everyone.
- Your list is kept in `user_files/my_pronunciations.json`, so updates don't erase it. The key can be changed, and the button hidden, in Settings.

## 1.9 (2026-11-01)

- **Choose where the natural voice plays.** Settings has a new "Play on" list with your speakers and headphones (for example AirPods). If the chosen device is unplugged, the voice uses the computer's default output instead. The built-in voice always uses the default output.

## 1.8 (2026-10-30)

- **Fixes cards being read two or three times.** This happened when the add-on was installed twice, for example once from AnkiWeb and once from a file: each copy read every card, often one with the built-in voice and one with the natural voice. Now only one copy reads, and it offers to turn the extra copy off (your settings come along).
- If the copy you keep hasn't downloaded the natural voice but the other copy has, it uses that download instead of fetching 500 MB again.

## 1.7 (2026-10-29)

Pronunciation update, checked against all 51,794 notes of a real AnKing collection.

- **Joined medical words are read in their parts.** *neoantigen* is "neo antigen", *oncofetal* is "onco fetal", *autoantibody* is "auto antibody", *preeclampsia* is "pre eclampsia", *thromboembolism* is "thrombo embolism", *hepatosplenomegaly* is "hepato spleno megaly". More than 100 combining forms (neo-, onco-, auto-, thrombo-, hepato-, immuno-, cardio-…) are recognised; everyday words such as *present* or *protein* are left alone.
- **Spelled-out abbreviations sound right.** A final "A" was being read as the word "a" (DNA, CEA, MRSA); letters are now always said as letter names, with the stress on the last one ("eye gee EM" for IgM).
- **Any capitalised abbreviation is spelled out** (SIADH, ECF, AUB, UTIs), except ones said as words (AIDS, GABA, STEMI, ELISA, HAART…) and ordinary words in capitals (NOT, ALL).
- **Roman numerals on their own are numbers.** "II" and "VII" no longer come out as "Roman two".
- **New readings:** CEA, ADCC, ADCP, ADC, EGFR, AFP, PSA, HER2, VEGF, dsDNA/ssRNA as letters; Ig as "I G"; Treg as "T reg"; CAR T as "car T"; /mL as "per M L".
- **About 640 new exact pronunciations** (1,481 in total) for words the voice misread, including impetigo, granules, edema, syncope, biliary, renin, alveoli, parietal, duodenum, emphysema, erythema, angiotensin, benzodiazepine, bronchiectasis, pheochromocytoma, hematopoiesis, Kaposi, Raynaud, Sjögren, Charcot and Wernicke.
- **Word families:** every "-iasis" word (candidiasis, cholelithiasis, psoriasis) and every virus family ending in "-viridae" now has the right stress.
- Words with accents (Müllerian, Sjögren, Schönlein) are no longer broken apart.

## 1.6

- Keeps the pronunciations added on the developer's Mac (818 in total).
- Fixes G3P, R5P, CoQ10 and dUMP.

## 1.5 and earlier

- Natural Kokoro voice, medical abbreviations and units, biochemistry rules, cloze-aware reading, AnKing timer fix, espeak path fix on macOS.
