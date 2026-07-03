<div align="center">

<img src="assets/banner.svg" alt="glyphmd — عرض Markdown في الطرفية" width="100%">

# glyphmd

```text
 ████ █     █   █ ████  █   █ █   █ ████
█     █     █   █ █   █ █   █ ██ ██ █   █
█  ██ █      ███  ████  █████ █ █ █ █   █
█   █ █       █   █     █   █ █   █ █   █
 ████ █████   █   █     █   █ █   █ ████
```

**عارض Markdown إلى ANSI للطرفية، بلا اعتماديات، لمجموعة فرعية موثّقة من CommonMark.**

</div>

<p align="center">
  <strong>العربية</strong> · <a href="README.md">English</a>
</p>

<div dir="rtl" align="right">

اقرأ ملفات Markdown داخل الطرفية. يعرض glyphmd العناوين والقوائم والاقتباسات
وكتل الشيفرة والخط العريض والمائل والمشطوب والروابط بنص ملوّن. بلا أي اعتماديات.

## التثبيت

```sh
git clone https://github.com/Sifr-Dev/glyphmd.git
cd glyphmd
cargo build --release --locked
```

الملف التنفيذي هو `./target/release/sifr-md`، و`cargo install --path .` يضعه في
`PATH`. اسم الحزمة والأمر `sifr-md`، واسم المستودع glyphmd.

## شغّله

أنشئ الملف `note.md` بهذا المحتوى:

```markdown
# glyphmd

Some **bold**, *italic* and `code` here.

- first item
- second item

> quoted line
```

اعرضه بالأمر `./target/release/sifr-md note.md`. واللون يُكتب على هيئة رموز ANSI،
فتمرّ النسخة التالية عبر `sed` لحذفها وإبقاء النص الذي تراه على الشاشة:

```console
$ ./target/release/sifr-md note.md | sed 's/\x1b\[[0-9;]*m//g'

# glyphmd
Some bold, italic and code here.
• first item
• second item
┃ quoted line
```

العناوين تظهر عريضة بلون التمييز، وللقوائم النقطية والمرقمة لونها، والروابط تحتها
خط والرابط بلون خافت، وما سوى ذلك يبقى كما هو.

```console
$ ./target/release/sifr-md --help
usage: sifr-md [file.md|-]

Render the documented Markdown subset as ANSI text. Reads stdin when no file is given.

$ ./target/release/sifr-md --version
sifr-md 0.1.0
```

## ما الذي يعرضه

| Markdown | النتيجة |
|---|---|
| عناوين `#` إلى `####` و`---` | عناوين وفواصل منسّقة |
| قوائم `-` أو `*` وقوائم `1.` | قوائم نقطية ومرقمة، بلا تداخل |
| كتل الشيفرة المسوّرة | تُطبع كما هي بلون الشيفرة |
| اقتباسات `>` | كتل اقتباس |
| `**عريض**` و`*مائل*` و`` `شيفرة` `` و`~~مشطوب~~` | نص منسّق |
| `[نص](رابط)` | نص بخط تحته والرابط بلون خافت |
| الهروب بـ `\` | يُعرض الحرف التالي حرفيًا |

تُحفظ الحروف متعددة البايتات في UTF-8 كاملة. ويُستبدل الترميز غير الصالح بدل أن
تتوقف الأداة. وإذا أُغلق أنبوب الإخراج (`| head`) تنتهي بهدوء. الوسائط الزائدة
تنتهي بالرمز 2 مع رسالة استخدام.

## الحدود

- ليست CommonMark كاملة: لا قوائم متداخلة ولا جداول ولا صور ولا HTML خام ولا
  حواشٍ ولا عناوين setext ولا مراجع روابط ولا روابط تلقائية.
- لا تلوين لصياغة الشيفرة داخل الكتل.
- تحتفظ الفقرات بفواصل الأسطر في المصدر كمسافات، ولا تُعاد كتابتها حسب عرض
  الطرفية.
- ألوان ثابتة لطرفية داكنة، ولا يوجد وضع فاتح ولا دعم لـ `NO_COLOR`.
- يُقرأ الإدخال كاملًا في الذاكرة قبل العرض.
- التنسيق السطري لا يتبع خوارزمية CommonMark للفواصل: `**عريض**` و`*مائل*`
  يطابقان أول فاصل إغلاق، فقد يختلف التداخل العميق عن عارض مطابق للمواصفة.

## ما لا يفعله

- لا `NO_COLOR` ولا `--plain`، فلا وضع بلا ألوان بعد.
- لا إعادة التفاف حسب عرض الطرفية.
- لا تلوين لصياغة الشيفرة داخل الكتل.
- لا قوائم متداخلة ولا اقتباسات متداخلة.
- لا عرض للجداول.

## الاختبار

```sh
cargo fmt --all -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked --all-targets
cargo test --locked --release --all-targets
RUSTDOCFLAGS="-D warnings" cargo doc --locked --no-deps
```

```console
$ cargo test --locked --all-targets
running 14 tests
test result: ok. 14 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
running 11 tests
test result: ok. 11 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

25 اختبارًا، 14 للوحدة و11 على مستوى العملية، مع rustfmt وclippy وفحص التوثيق في
CI. سجل الاختبارات في [docs/verification.md](docs/verification.md)، وبنية
المحلّل والعارض في [docs/architecture.md](docs/architecture.md).

## الترخيص

MIT، انظر [LICENSE](LICENSE).

---

<p align="center">
  <img src="assets/negative-mark.svg" alt="علامة Negative" width="40" height="40"><br>
  <a href="README.md">English</a>
</p>

</div>
