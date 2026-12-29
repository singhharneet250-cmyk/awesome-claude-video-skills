#!/usr/bin/env python3
"""
Word timings for captions, with a Punjabi model for the owner's talks (2026-12-17, owner: "YES DO ALL FOUR"; it
replaced Whisper's own Punjabi mode, which garbled 4 of the 10 takes of the post-workout R31 reel, and the Hindi
pass whose timings were then matched to hand-written Roman Punjabi).

  --lang pa (default)  AI4Bharat IndicWhisper Punjabi (whisper-medium fine-tuned on Vistaar, MIT licence),
                       CTranslate2 int8: huggingface.co/cutvideogaps/indicwhisper-punjabi-ct2 (769 MB, downloaded once;
                       the environment's setup script fetches it). On the four hard takes it got nearly every word:
                       "workout ton baad samose ya cold drink", "eh calorie taan dinde ne but recovery layi zaroori
                       protein te nutrients nahi dinde". It writes Gurmukhi; each word also gets a draft Roman Punjabi
                       spelling (house spellings for common words, rules for the rest) to polish into the captions.
                       Run as its card says: speech pieces of 8 s or less (VAD), no timestamp tokens, greedy decoding,
                       short or no-speech pieces dropped.
  --lang hi / en        the regular Whisper model (large-v3-turbo) for Hindi or English talks.

    python3 transcribe.py take.mov --out take.words.json            # [{"word" (Roman), "start", "end", "gurmukhi"}]
    python3 transcribe.py take.mov --out take.words.json --srt take.srt   # also a draft Roman .srt, about 3 words a cue
    python3 transcribe.py IMG_*.mov --out-dir words/                # several takes, one json each

The words json is what captions.py reads; check every Roman word against what was said before it goes on screen
(decision 6: Roman Punjabi, short, beside the head).
"""
import argparse
import json
import re
import sys
from pathlib import Path

PA_MODEL = "cutvideogaps/indicwhisper-punjabi-ct2"
STD_MODEL = "large-v3-turbo"

# ---- Gurmukhi -> casual Roman Punjabi (the spelling the reels use) --------------------------------------------------
CONS = {"ਕ": "k", "ਖ": "kh", "ਗ": "g", "ਘ": "gh", "ਙ": "ng", "ਚ": "ch", "ਛ": "chh", "ਜ": "j", "ਝ": "jh", "ਞ": "nj",
        "ਟ": "t", "ਠ": "th", "ਡ": "d", "ਢ": "dh", "ਣ": "n", "ਤ": "t", "ਥ": "th", "ਦ": "d", "ਧ": "dh", "ਨ": "n",
        "ਪ": "p", "ਫ": "ph", "ਬ": "b", "ਭ": "bh", "ਮ": "m", "ਯ": "y", "ਰ": "r", "ਲ": "l", "ਵ": "v", "ੜ": "r",
        "ਸ": "s", "ਹ": "h", "ਸ਼": "sh", "ਖ਼": "kh", "ਗ਼": "gh", "ਜ਼": "z", "ਫ਼": "f", "ਲ਼": "l"}
VOW = {"ਅ": "a", "ਆ": "aa", "ਇ": "i", "ਈ": "ee", "ਉ": "u", "ਊ": "oo", "ਏ": "e", "ਐ": "ai", "ਓ": "o", "ਔ": "au"}
SIGN = {"ਾ": "aa", "ਿ": "i", "ੀ": "ee", "ੁ": "u", "ੂ": "oo", "ੇ": "e", "ੈ": "ai", "ੋ": "o", "ੌ": "au"}
NUKTA = "਼"
# the reels' own spellings: Punjabi words as the owner writes them, English loanwords in English
LEX = {
    "ਇਹ": "eh", "ਉਹ": "oh", "ਤਾਂ": "ta", "ਤਾ": "ta", "ਨੇ": "ne", "ਹੈ": "hai", "ਹਨ": "han", "ਹੋ": "ho", "ਨੂੰ": "nu",
    "ਲਈ": "layi", "ਨਹੀਂ": "nahi", "ਨਹੀ": "nahi", "ਤੁਸੀਂ": "tusi", "ਤੁਸੀ": "tusi", "ਤੁਹਾਨੂੰ": "tuhanu", "ਆਪਣੇ": "apne",
    "ਆਪਣਾ": "apna", "ਚਾਹੀਦਾ": "chahida", "ਚਾਹੀਦੀ": "chahidi", "ਕਰੋ": "karo", "ਕਰ": "kar", "ਰਹੇ": "rahe", "ਇਸ": "is",
    "ਤੋਂ": "ton", "ਬਾਅਦ": "baad", "ਇਲਾਵਾ": "alawa", "ਇਲਾਵਾਂ": "alawa", "ਜੇ": "je", "ਦੇ": "de", "ਦਾ": "da", "ਦੀ": "di",
    "ਵਿੱਚ": "vich", "ਵਿਚ": "vich", "ਤੇ": "te", "ਵੀ": "vi", "ਫਿਰ": "phir", "ਪੂਰੀ": "poori", "ਮਿਹਨਤ": "mehnat",
    "ਜ਼ਰੂਰੀ": "zaroori", "ਜਰੂਰੀ": "zaroori", "ਦਿੰਦੇ": "dinde", "ਦਿੰਦਾ": "dinda", "ਜਾਂ": "ya", "ਕਿਤੇ": "kite",
    "ਗਲਤੀਆਂ": "galtiyan", "ਗ਼ਲਤੀਆਂ": "galtiyan", "ਗਲਤੀ": "galti", "ਸਮੋਸੇ": "samose", "ਪਾਣੀ": "paani", "ਭੁੱਖੇ": "bhukhe",
    "ਘੰਟਿਆਂ": "ghanteyan", "ਘੰਟੇ": "ghante", "ਸਹੀ": "sahi", "ਤਰੀਕੇ": "tareeke", "ਨਾਲ": "naal", "ਘੱਟੋ": "ghatto",
    "ਘੱਟ": "ghatt", "ਹਰੇਕ": "harek", "ਰੱਖੋ": "rakho", "ਦੂਰ": "door", "ਰਹੋ": "raho", "ਕਿਉਂਕਿ": "kyunki", "ਹੋਰ": "hor",
    "ਮਸਲ": "muscle", "ਮੱਸਲ": "muscle", "ਜਿੰਮ": "gym", "ਜਿਮ": "gym", "ਬਟ": "but", "ਪ੍ਰੋਟੀਨ": "protein",
    "ਰਿਕਵਰੀ": "recovery", "ਕੈਲੋਰੀ": "calorie", "ਕੈਲੋਰੀਜ਼": "calories", "ਕੈਲੋਰੀਆਂ": "calories", "ਵਰਕਆਊਟ": "workout",
    "ਵਰਕਆਉਟ": "workout", "ਡਾਇਟ": "diet", "ਪਲੈਨ": "plan", "ਪਲਾਨ": "plan", "ਫਿਟਨੈਸ": "fitness", "ਗੋਲ": "goal",
    "ਪਰਸਨਲ": "personal", "ਕੋਲਡ": "cold", "ਡਰਿੰਕ": "drink", "ਮੀਲ": "meal", "ਪੋਸਟ": "post", "ਗਰਾਮ": "gram",
    "ਗ੍ਰਾਮ": "gram", "ਕਰੀਏਟਿਨ": "creatine", "ਕ੍ਰੀਏਟੀਨ": "creatine", "ਵੇਅ": "whey", "ਸਪਲੀਮੈਂਟ": "supplement",
    "ਨਿਊਟ੍ਰੀਸ਼ਨ": "Nutrition", "ਨਿਊਟਰੀਸ਼ਨ": "Nutrition", "ਨਿਊਟਰੇਸ਼ਨ": "Nutrition", "ਹੱਬ": "Hub", "ਖੰਨਾ": "Khanna",
    "ਡੀਐਮ": "DM", "ਗਰੋ": "grow", "ਗਰੋਅ": "grow", "ਪ੍ਰੋਸੈਸ": "process", "ਮਿਨਰਲਜ਼": "minerals", "ਮਿਨਰਲ": "mineral",
    "ਅਲਕੋਹਲ": "alcohol", "ਅਲਕੋਹਲਿਕ": "alcoholic", "ਸਵੈੱਟ": "sweat", "ਐਨਾਬੋਲਿਕ": "anabolic", "ਵਿੰਡੋ": "window",
    "ਨਿਊਟਰੀਐਂਟਸ": "nutrients", "ਰਿਪੇਅਰ": "repair", "ਸਲੋ": "slow", "ਗੁੱਡ": "good", "ਹੈਲਥ": "health",
    # spellings IndicWhisper wrote on the post-workout R31 takes (2026-12-17)
    "ਰਹਿਣਾ": "rehna", "ਸਲੋਅ": "slow", "ਸਲੋਂ": "slow", "ਪ੍ਰੋਪਰ": "proper", "ਐਨੋਬੋਲਿਕ": "anabolic", "ਯੂਸ": "use",
    "ਯੂਜ਼": "use", "ਵਰਕਆਊਡ": "workout", "ਟਕਾਊਟ": "workout", "ਨਿਊਟੁਰੇਟਸ": "nutrients", "ਨਿਊਟ੍ਰੀਐਂਟਸ": "nutrients",
    "ਡਿਊਰਿੰਗ": "during", "ਕਰਕੇ": "karke", "ਆਫਟਰ": "after", "ਡਰਿੰਕਸ": "drinks", "ਅਕੋਡਿੰਗ": "according",
    "ਅਕਾਰਡਿੰਗ": "according", "ਤੁਰਨੂੰ": "tuhanu", "ਮੀਲੋ": "meal lo", "ਗਰੋਹ": "grow", "ਨੀਂਹ": "nahi", "ਲੈਂਦੇ": "lainde",
    "ਲੈਣੇ": "lainde", "ਅੰਦਰ": "andar", "ਸਕੋ": "sako", "ਕਰਨ": "karan", "ਜ਼ਰੂਰ": "zaroor", "ਖੋ": "kho"}


def romanize(word):
    """One Gurmukhi word -> casual Roman Punjabi: the house spelling when known, else letter rules (an inherent 'a'
    after a consonant, dropped at the end of the word; tippi/bindi as n; addak doubles the next consonant)."""
    w = word.strip("।,.?!\"' ")
    if not w:
        return word
    if w in LEX:
        return LEX[w]
    if not re.search(r"[\u0A00-\u0A7F]", w):
        return w
    out, i, double = [], 0, False
    while i < len(w):
        ch = w[i]
        nxt = w[i + 1] if i + 1 < len(w) else ""
        if nxt == NUKTA:                                   # ਸ + ਼ = ਸ਼ and so on
            ch, i = ch + NUKTA, i + 1
            nxt = w[i + 1] if i + 1 < len(w) else ""
        if ch in CONS:
            c = CONS[ch]
            out.append(c[0] + c if double else c)
            double = False
            if nxt in SIGN or nxt == "੍":
                pass
            else:
                out.append("a")                            # inherent vowel; the last one is dropped below
        elif ch in SIGN:
            out.append(SIGN[ch])
        elif ch in VOW:
            out.append(VOW[ch])
        elif ch in "ਂੰ":
            out.append("n")
        elif ch == "ੱ":
            double = True
        elif ch in "ੲੳ੍":
            pass
        else:
            out.append(ch)
        i += 1
    # Punjabi drops an inner inherent 'a' between a vowel-bearing syllable and a consonant that has its own vowel
    # (ਕਰਕੇ karake -> karke, ਰਹਿਣਾ rahinaa -> rahnaa); the marker "a" sits alone after each consonant
    vowels = set("aeiou")
    for k in range(2, len(out) - 2):
        if out[k] == "a" and out[k - 1] in CONS.values() and out[k - 2][-1:] in vowels and \
                out[k + 1] in CONS.values() and out[k + 2][:1] in vowels and \
                not (k + 2 == len(out) - 1 and out[k + 2] == "a"):     # not before the word's last, dropped 'a'
            out[k] = ""
    s = "".join(out)
    if s.endswith("a") and len(s) > 2 and not s.endswith("aa") and w[-1] in CONS:
        s = s[:-1]                                          # Punjabi drops the final inherent 'a'
    if s.endswith("ee"):
        s = s[:-2] + "i"                                     # the reels write a final ee as i (nahi, zaroori)
    elif s.endswith("aa") and len(s) > 3:
        s = s[:-1]                                           # and a final aa as a (khaana, chahida)
    return s


def transcribe_pa(path, model):
    from faster_whisper.audio import decode_audio
    from faster_whisper.vad import VadOptions, get_speech_timestamps
    audio = decode_audio(str(path), sampling_rate=16000)
    clips = []
    for s in get_speech_timestamps(audio, VadOptions(min_silence_duration_ms=250, max_speech_duration_s=8)):
        clips += [s["start"] / 16000, s["end"] / 16000]
    segs, _ = model.transcribe(audio, language="pa", beam_size=1, without_timestamps=True, clip_timestamps=clips or "0",
                               word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    words = []
    for sg in segs:
        if sg.end - sg.start < 0.3 or sg.no_speech_prob >= 0.6:
            continue
        for w in sg.words or []:
            t = w.word.strip()
            if t and "\ufffd" not in t:                     # a broken token at a piece's edge
                words.append({"word": romanize(t), "start": round(w.start, 3), "end": round(w.end, 3), "gurmukhi": t})
    return words


def transcribe_std(path, model, lang):
    segs, _ = model.transcribe(str(path), language=lang, word_timestamps=True, vad_filter=True, beam_size=5)
    return [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
            for sg in segs for w in (sg.words or []) if w.word.strip()]


def srt(words, out, per=3):
    def ts(t):
        h, m = int(t // 3600), int(t % 3600 // 60)
        return f"{h:02d}:{m:02d}:{t % 60:06.3f}".replace(".", ",")
    cues = [words[i:i + per] for i in range(0, len(words), per)]
    Path(out).write_text("\n\n".join(f"{n}\n{ts(c[0]['start'])} --> {ts(c[-1]['end'])}\n{{low}}" +
                                     " ".join(w["word"] for w in c) for n, c in enumerate(cues, 1)) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("takes", nargs="+")
    ap.add_argument("--lang", default="pa", choices=["pa", "hi", "en"])
    ap.add_argument("--out", help="the words json (one take)")
    ap.add_argument("--out-dir", help="one <take>.words.json per take")
    ap.add_argument("--srt", help="also a draft Roman .srt, about 3 words a cue (one take)")
    a = ap.parse_args()
    if len(a.takes) > 1 and not a.out_dir:
        sys.exit("several takes: give --out-dir")
    from faster_whisper import WhisperModel
    model = WhisperModel(PA_MODEL if a.lang == "pa" else STD_MODEL, device="cpu", compute_type="int8")
    for t in a.takes:
        words = transcribe_pa(t, model) if a.lang == "pa" else transcribe_std(t, model, a.lang)
        out = Path(a.out) if a.out else Path(a.out_dir or ".") / (Path(t).stem + ".words.json")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
        if a.srt:
            srt(words, a.srt)
        print(f"{Path(t).name}: {len(words)} words -> {out}\n  {' '.join(w['word'] for w in words)}")


if __name__ == "__main__":
    main()
