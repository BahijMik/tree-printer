# باركود الشهباء للعقارات — Al Shahbaa Real Estate QR

باركود (QR) لإعلان العقار على موقع بيوت، وشعار الشركة في وسطه:
**https://www.bayut.com/l/wwzAcdZE**

## الملفات / Files

كل المخرجات أبيض وأسود.

### مجموعة رابط بيوت المباشر

| الملف | الاستخدام |
|---|---|
| `bayut-listing-qr.png` | الباركود مع الشعار، أسود على أبيض، 980×980 بكسل |
| `alshahbaa-qr-card.png` | البطاقة كاملة كصورة جاهزة — للواتساب والفيسبوك |
| `alshahbaa-qr-card.html` | نفس البطاقة للطباعة — افتحها في المتصفح ثم اطبعها (Ctrl+P) |
| `bayut-listing-qr-plain.svg` | باركود متجه بدون شعار — للتكبير بأي حجم (لافتات، لوحات) |
| `bayut-listing-qr-logo-colour.png` | باركود أسود مع الشعار بألوانه الأصلية |
| `logo-alshahba.png` | شعار المكتب، دائرة 512×512 بخلفية شفافة |
| `alshahba-card-page.html` | صفحة بطاقة العمل الرقمية — بديل صفحة qrco.de، ملف واحد بلا اعتماد خارجي |

### مجموعة الرابط القصير `qrco.de/bcjm5f`

نفس الملفات باسم `qrco-short-*` و `alshahbaa-card-short.*`. الرابط الأقصر
يعني باركوداً أبسط — 29 مربعاً بدل 41، أي مربعات أكبر تُمسح أسرع ومن مسافة أبعد.

## إعادة التوليد / Regenerating

```bash
pip install segno pillow

python3 qr/generate_qr.py --logo qr/logo-alshahba.png
python3 qr/generate_qr.py --url "https://..." --name my-listing --logo qr/logo-alshahba.png

# ثم البطاقة حول الباركود الناتج
python3 qr/make_card.py --qr qr/my-listing-qr.png \
                        --url "https://..." --name my-listing-card
```

`make_card.py` يكتب ملف HTML مستقلاً دائماً، ويضيف صورة PNG إن توفّر
Playwright ومتصفح Chromium؛ وإلا فافتح ملف HTML واطبعه.

السكربت يفكّ ترميز الباركود بعد إضافة الشعار ويطبع `decode check PASS`،
فلا تُسلَّم صورة لا تُقرأ.

## ملاحظات للطباعة / Print notes

- مستوى تصحيح الأخطاء **H (30%)**، والشعار يغطي **22%** فقط من مساحة الباركود،
  فيبقى هامش أمان كافٍ حتى لو خُدش أو اتّسخ جزء من المطبوع.
- لا تقل عن **3 سم × 3 سم** للمطبوعات اليدوية (بطاقات، منشورات)، ولا عن **10 سم**
  للافتات التي تُمسح من مسافة متر أو أكثر — وجود الشعار يتطلب حجماً أكبر قليلاً.
- اترك الهامش الأبيض حول الباركود كما هو — بدونه قد لا تتعرف عليه الكاميرا.
- لا تكبّر الشعار عن ذلك (`LOGO_RATIO` في السكربت)؛ تغطية أكبر تكسر القراءة.

## ملاحظة تقنية / Implementation note

النص العربي يُمرَّر إلى Pillow كما هو ويُشكّله Raqm/HarfBuzz. لا تحوّله إلى
Arabic Presentation Forms عبر `arabic_reshaper` — خطوط Noto العربية لا تتضمن
تلك الكتلة (U+FE70..) وستظهر الحروف مربعات فارغة.
