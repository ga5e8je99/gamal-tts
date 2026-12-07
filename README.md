# صوتي — نظام TTS بصوتك (عربي مصري + إنجليزي)

واجهة محلية بسيطة: تكتب النص، تسمع صوتك. كل حاجة بتشتغل على جهازك — مفيش API ولا اشتراك ولا تكلفة لكل كلمة.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ga5e8je99/gamal-tts/blob/main/gamal_tts_colab.ipynb)

طريقتين للاستخدام:

| الطريقة | إمتى تستخدمها |
|---|---|
| **Colab (GPU مجاني)** — [افتح النوتبوك](https://colab.research.google.com/github/ga5e8je99/gamal-tts/blob/main/gamal_tts_colab.ipynb) | أسرع بكتير، مفيش تنصيب على جهازك، محتاج إنترنت ومتاح فيه GPU مجاني |
| **محلي (الطريقة التانية تحت)** | شغل دائم بدون إنترنت، بياناتك على جهازك، أبطأ على CPU |

الموديل: **[VoiceTut-TTS](https://huggingface.co/mohammedaly22/VoiceTut-TTS)** — موديل مفتوح (Apache 2.0) متدرّب على حوالي 380 ساعة كلام مصري، بيدعم استنساخ الصوت من مقطع قصير، وبيتعامل مع الخلط بين العربي والإنجليزي في نفس الجملة (`عندي meeting بكرة`).

---

## 1) المتطلبات

| البند | الحد الأدنى | المريح |
|---|---|---|
| نظام التشغيل | Windows 10/11، macOS، Linux | — |
| Python | 3.10+ | 3.11 |
| الرام | 8 جيجا (5–6 فاضية) | 16 جيجا |
| مساحة فاضية | ~6 جيجا (بايثون + الموديل) | — |
| كارت شاشة | مش شرط (بيشتغل على CPU) | NVIDIA بـ 6 جيجا+ (أسرع بمراحل) |

**التكلفة:** صفر. مفيش اشتراك ولا حد استخدام. أول تشغيل بس بينزّل أوزان الموديل (~2 جيجا) من Hugging Face.

**السرعة المتوقعة:** على كارت T4 قدّرها صاحب الموديل بحوالي 1.1× مدة الصوت الحقيقي (جملة 5 ثواني بتاخد ~5–6 ثواني).
على CPU عادي الموضوع أبطأ بكتير — توقع من نص دقيقة لعدة دقايق للجملة القصيرة حسب المعالج، فاستخدمه لتوليد فويس أوفر/فيديوهات مش للمحادثة اللحظية.

---

## 2) التنصيب

**Windows (PowerShell):**
```powershell
.\setup.ps1          # نسخة CPU
.\setup.ps1 -Cuda    # لو عندك كارت NVIDIA
```

**Linux / macOS:**
```bash
chmod +x setup.sh run.sh
./setup.sh           # نسخة CPU
./setup.sh --cuda    # لو عندك كارت NVIDIA
```

السكربت بيعمل بيئة بايثون معزولة (`.venv`) وبيثبّت فيها PyTorch و OmniVoice و VoiceTut-TTS. مفيش حاجة بتتثبت على النظام نفسه.

> لو PowerShell رفض يشغّل `setup.ps1` وطلعلك `running scripts is disabled on this system`، اكتب الأمر ده في نفس النافذة وبعدين شغّل السكربت تاني:
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

---

## 3) التشغيل

```bash
./run.sh          # Linux / macOS
.\run.ps1         # Windows
```

افتح: **http://127.0.0.1:7860**

- اكتب النص (عربي / إنجليزي / خلط) واضغط **اتكلم**.
- أول طلب بياخد وقت أطول لأن الموديل بيتحمّل في الرام.
- الأرقام والتواريخ والعملات بتتحول لكلام تلقائيًا (`3:30` → «تلاتة و نص»).
- الحد 600 حرف للطلب الواحد؛ للنص الطويل قسّمه على كذا طلب.

بدون موديل (لتجربة الواجهة بس):
```bash
python app.py --mock
```

---

## 4) الصوت المرجعي (أهم خطوة)

الصوت اللي الموديل بيقلده جاي من ملفين:

```
voice/ref.wav   ← مقطع صوتك
voice/ref.txt   ← نفس الكلام المكتوب بالحرف
```

**أول مرة بعد الـ clone:** فولدر `voice/` بيكون فاضي، وده مقصود — مش عطل. لازم تحط مقطعك بنفسك قبل أول تشغيل، وإلا الواجهة هتقولك «مفيش مقطع مرجعي» ولو دوست «اتكلم» مش هيطلع صوت.

المقطع المرجعي **مش متخزّن في الريبو** (صوتك ملكك، ومش بننشره). لازم تضيفه مرة واحدة:

- من الواجهة: افتح «تغيير الصوت المرجعي»، ارفع المقطع واكتب النص، واضغط حفظ — بيتحفظ في `voice/ref.wav` و `voice/ref.txt`.
- أو يدويًا: اعمل فولدر `voice/` وحط فيه `ref.wav` و `ref.txt`.
- على Colab: الخلية رقم 3 بتطلب منك ترفع المقطع وتكتب النص كل مرة.

**قواعد المقطع المرجعي:**
- من 10 لـ 30 ثانية كلام متصل، بدون موسيقى ولا ضوضاء خلفية (10.7 ثانية نضيفة كفاية للبداية).
- ميكروفون قريب (الموبايل على وضع تسجيل صوتي كفاية).
- `ref.txt` لازم يكون نفس الكلام بالحرف — الأخطاء فيه بتقلل جودة التقليد.
- لو حابب تغيّر الصوت: من الواجهة، افتح «تغيير الصوت المرجعي» وارفع المقطع + اكتب النص، أو استبدل الملفين يدويًا.

لتحسين الجودة: مقطع أطول وأنضف = تقليد أقرب.

---

## 5) إعدادات سريعة

كل الإعدادات من متغيرات بيئة قبل التشغيل:

| المتغير | القيمة الافتراضية | الاستخدام |
|---|---|---|
| `TTS_DEVICE` | `auto` | `cpu` / `cuda` |
| `TTS_DTYPE` | `auto` | `float32` على CPU، `float16` على CUDA |
| `TTS_MODEL` | `mohammedaly22/VoiceTut-TTS` | تغيير الموديل |

مثال (Windows): `$env:TTS_DEVICE="cuda"; .\run.ps1`

---

## 6) لو حصلت مشكلة

| المشكلة | الحل |
|---|---|
| `Killed` أو الموديل بيقفل فجأة | الرام قليلة. قفل البرامج التانية، أو نزّل `TTS_DTYPE=bfloat16` لتقليل استهلاك الذاكرة (أبطأ شوية). |
| بطيء جدًا | على CPU ده متوقع. الحل الحقيقي كارت NVIDIA، أو تشغيله على Colab GPU. |
| الصوت مش شبهك | المقطع المرجعي مش نضيف أو النص في `ref.txt` مش مطابق. |
| النطق العربي مش مظبوط في كلمة معينة | اكتبها بالتشكيل أو بالإنجليزي لو مصطلح تقني. |
| PowerShell بيرفض يشغّل `setup.ps1` (`running scripts is disabled`) | في نفس نافذة PowerShell اكتب: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` وبعدين شغّل السكربت تاني. |

---

## 7) ملاحظات

- الموديل مفتوح بترخيص Apache 2.0. استخدمه في المحتوى بتاعك، وبموافقة أي حد بتقلد صوته، والأفضل توضّح إن الصوت متولّد.
- المشروع ده واجهة محلية بسيطة حول الموديل؛ الموديل نفسه من [MohammedAly22/VoiceTuT-TTS](https://github.com/MohammedAly22/VoiceTuT-TTS).

## 8) اللي اتجرّب واللي لأ (Tested / not tested)

**اتجرّب فعليًا:**
- الواجهة في وضع التجربة `python app.py --mock`: الصفحة بتفتح، و`/api/state` بيرجّع الحالة صح، و`POST /api/tts` بيرجّع ملف WAV سليم (24kHz، مونو).
- رفع المقطع المرجعي من الواجهة بيحفظ `voice/ref.wav` و `voice/ref.txt`.
- تنصيب الحزم: `voicetut-tts` 0.1.1 + OmniVoice على Python 3.10 من غير أخطاء.
- تحميل الموديل على CPU: `VoiceTutTTS.from_pretrained` اشتغل في حوالي 12 ثانية.

**ماتجرّبش:**
- توليد صوت حقيقي من الموديل. البيئة اللي اتبنى فيها المشروع فيها حوالي 2 جيجا رام ومن غير كارت شاشة، والعملية اتقفلت (exit 137) عند التوليد. يعني جودة الصوت وسرعته عندك لسه محتاجين أول تشغيل منك.
- `setup.sh` و `setup.ps1` ماتنفذوش من الأول للآخر.
- نوتبوك Colab ماتنفذش.
- مفيش عينة صوت متولّدة في الريبو لحد دلوقتي.

الخلاصة: التنصيب والواجهة وربط الملفات متأكدين، والصوت نفسه أول تجربة حقيقية ليه هتكون عندك أو على Colab.

---

## English (short)

Local text-to-speech in your own cloned voice, Egyptian Arabic + English code-switching, running fully offline.

- Install: `./setup.sh` (or `.\setup.ps1` on Windows); add `--cuda` / `-Cuda` for an NVIDIA GPU.
- Run: `./run.sh` then open http://127.0.0.1:7860.
- Voice reference: `voice/ref.wav` (10–30 s clean speech) plus its exact transcript in `voice/ref.txt`.
- Cost: zero. CPU works but is slow; a 6 GB+ NVIDIA GPU is the comfortable path.
- Model: [VoiceTut-TTS](https://huggingface.co/mohammedaly22/VoiceTut-TTS) (Apache 2.0).
- Tested: UI in mock mode (page, /api/state, /api/tts returning a valid WAV), reference upload, package install, CPU model load. Not tested: real synthesis (the build environment had ~2 GB RAM and no GPU and was killed during generation), setup scripts end to end, and the Colab notebook. No generated audio sample exists in the repo yet.
