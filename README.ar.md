<div align="center">

<p align="center"><img src="assets/brand/product.svg" alt="glyphmd" width="64" height="64"></p>

# glyphmd

```text
 ████ █     █   █ ████  █   █ █   █ ████
█     █     █   █ █   █ █   █ ██ ██ █   █
█  ██ █      ███  ████  █████ █ █ █ █   █
█   █ █       █   █     █   █ █   █ █   █
 ████ █████   █   █     █   █ █   █ ████
```

**عارض Markdown إلى ANSI للطرفية، بلا اعتماديات، لمجموعة فرعية موثّقة من CommonMark.**

<p>
  <img alt="Rust 2021" src="https://img.shields.io/badge/RUST-2021-dea584?style=for-the-badge&logo=rust&logoColor=white&labelColor=05070a">
  <img alt="Build: Cargo" src="https://img.shields.io/badge/BUILD-CARGO-c8cdd7?style=for-the-badge&labelColor=05070a">
  <img alt="Tests: 30 passing" src="https://img.shields.io/badge/TESTS-30_PASSING-39c5cf?style=for-the-badge&labelColor=05070a">
  <img alt="License MIT" src="https://img.shields.io/badge/LICENSE-MIT-2ea043?style=for-the-badge&labelColor=05070a">
  <img alt="CI" src="https://github.com/Sifr-Dev/glyphmd/actions/workflows/ci.yml/badge.svg">
</p>

</div>

<div dir="rtl" align="right">

يقرأ glyphmd ملفات Markdown ويكتب نصًا ملوّنًا للطرفية. يغطي مجموعة فرعية صغيرة
وموثّقة من CommonMark، بمحلّل يتّسع في ملف مصدري واحد. لا يعتمد الملف التنفيذي
على أي حزمة خارجية ولا على محرّك تعبيرات نمطية.

<p align="center">
  <strong>العربية</strong> · <a href="README.md">English</a>
</p>

## التثبيت

```sh
git clone https://github.com/Sifr-Dev/glyphmd.git
cd glyphmd
cargo build --release --locked
```

الملف التنفيذي هو `./target/release/glyphmd`، و`cargo install --path .` يضعه في
`PATH`. اسم الحزمة والأمر `glyphmd`، واسم المستودع glyphmd.

## البدء السريع

اعرض هذا الملف. يزيل `sed` رموز ANSI ليبقى النص الذي تراه على الشاشة، ويقصّ
`head` المقطع:

```console
$ ./target/release/glyphmd README.ar.md | sed 's/\x1b\[[0-9;]*m//g' | head -n 10
<div align="center">
<p align="center"><img src="assets/brand/product.svg" alt="glyphmd" width="64" height="64"></p>

# glyphmd
 ████ █     █   █ ████  █   █ █   █ ████
█     █     █   █ █   █ █   █ ██ ██ █   █
█  ██ █      ███  ████  █████ █ █ █ █   █
█   █ █       █   █     █   █ █   █ █   █
 ████ █████   █   █     █   █ █   █ ████
عارض Markdown إلى ANSI للطرفية، بلا اعتماديات، لمجموعة فرعية موثّقة من CommonMark.
```

السطران الأولان هما لافتة HTML في أعلى الملف. لا يملك glyphmd وضع HTML، لذلك
تُطبع الوسوم كنص. كتلة الشعار محاطة بأسوار شيفرة فتبقى على شكلها.

الملف [`examples/note.md`](examples/note.md) يعرض التنسيق السطري وعلامات الكتل:

```markdown
# note

Some **bold**, *italic* and `code` here.

- first item
- second item

> quoted line
```

```console
$ ./target/release/glyphmd examples/note.md | sed 's/\x1b\[[0-9;]*m//g'

# note
Some bold, italic and code here.
• first item
• second item
┃ quoted line
```

تبقى علامات `#` في العناوين وتأخذ لون التمييز، وتُلوّن علامات القوائم، ويأخذ
الاقتباس شريطًا خافتًا ونصًا مائلًا، ويأخذ الرابط خطًا تحته ووجهة بلون خافت،
وتُعرض الشيفرة على خلفية داكنة. لوحة الألوان الدقيقة في
[docs/architecture.md](docs/architecture.md).

## ما الذي يعرضه

| الصيغة | الناتج |
|---|---|
| عناوين `#` إلى `####` | عناوين منسّقة مع إبقاء العلامات |
| فقرات | سطر واحد، وتُوصل أسطر المصدر بمسافة |
| قوائم نقطية `-` أو `*` | نقطة ونص العنصر، بلا تداخل |
| قوائم مرقمة `1.` | رقم المصدر ونص العنصر، بلا تداخل |
| شيفرة مسوّرة بثلاث علامات backtick | أسطر كما هي، بلا تلوين للصياغة |
| اقتباسات `>` | شريط خافت ونص مائل، بلا كتل متداخلة |
| فواصل `---` أو `***` أو `___` | خط خافت بطول 32 محرفًا |
| `**عريض**` و`*مائل*` و`` `شيفرة` `` و`~~مشطوب~~` | نص منسّق |
| `[نص](رابط)` | نص بخط تحته ووجهة بلون خافت |
| هروب `\` | يُطبع الحرف التالي حرفيًا |

المجموعة الكاملة، بما فيها قواعد أسطر المتابعة والفواصل الفارغة، في
[docs/limits.md](docs/limits.md).

## ما لا يفعله

- لا يدعم HTML. تُنسخ الوسوم كنص، ولا تُفكّ الكيانات مثل `&amp;`.
- لا جداول ولا صور ولا حواشٍ ولا عناوين setext ولا شيفرة بمسافة بادئة. الصورة
  تُطبع كعلامة تعجب ثم نصها البديل ثم وجهتها.
- لا روابط مرجعية ولا روابط تلقائية ولا عناوين للروابط. لا يُحلّل نص الرابط
  داخليًا.
- لا قوائم متداخلة ولا اقتباسات متداخلة، ولا مربعات مهام.
- لا وعي بعرض الطرفية. لا يُعاد لفّ النثر، ولا تُحشى الشيفرة، ولا يُقاس عرض
  الأحرف الصينية أو الرموز التعبيرية. الأسطر الطويلة والأحرف العريضة تمر كما هي.
- لا تحكّم في اللون. تُكتب ANSI دائمًا، حتى في الأنبوب أو الملف، ويُتجاهل
  `NO_COLOR` و`TERM` وحجم الطرفية.
- لا تلوين للصياغة ولا أرقام أسطر.
- لا يعمل بالبث. يُقرأ الإدخال كاملًا في الذاكرة قبل العرض.
- لا تنقية للمدخلات. رموز التحكم والهروب في المصدر تصل إلى الطرفية.

## سلوك الطرفية

| الحالة | النتيجة |
|---|---|
| الإخراج إلى أنبوب أو ملف | تبقى رموز ANSI، والبايتات مطابقة لإخراج الطرفية |
| إغلاق الإخراج مبكرًا (`\| head`) | رمز الخروج 0 بلا خطأ |
| سطر أطول من النافذة | يُكتب كاملًا، والطرفية تلفّه |
| أحرف صينية أو رموز تعبيرية | تمر كما هي، ولا يُحاذى شيء |
| UTF-8 غير صالح | يُستبدل بـ U+FFFD ويتابع العرض |
| ملف مفقود أو غير قابل للقراءة | رسالة على stderr ورمز الخروج 2 |
| أكثر من وسيط واحد | رسالة استخدام على stderr ورمز الخروج 2 |

لا يوجد `--plain` ولا وضع بلا ألوان. استخدم
`sed 's/\x1b\[[0-9;]*m//g'` عند الحاجة إلى نص عادي.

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
running 17 tests
test result: ok. 17 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
running 13 tests
test result: ok. 13 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

30 اختبارًا: 17 للوحدة و13 على مستوى العملية، مع rustfmt وclippy وفحص التوثيق
في CI. سجل الاختبارات في [docs/verification.md](docs/verification.md).

من بين 652 مثالًا في CommonMark 0.31.2، يعيد glyphmd إنتاج النص المرئي في 245
مثالًا. تتجاهل المقارنة التنسيق وبنية الكتل والتفاف الأسطر، فهي تقيس بقاء النص
لا مطابقة المواصفة. الطريقة وجدول الأقسام والأوامر في
[docs/verification.md](docs/verification.md).

الوثائق العميقة متاحة أيضًا بالعربية في [docs/ar/](docs/ar/).

<p align="center"><picture><source media="(prefers-color-scheme: light)" srcset="assets/brand/lockup-horizontal-light.svg"><img src="assets/brand/lockup-horizontal-dark.svg" alt="Sifr" width="240"></picture><br><sub><a href="https://sifr.is-a.dev/p/glyphmd/">glyphmd</a> · part of <a href="https://sifr.is-a.dev">Sifr</a> · <a href="assets/brand/README.md">Brand assets</a></sub></p>

## الترخيص

MIT، انظر [LICENSE](LICENSE). حقوق النشر (c) 2026 Mohamed Salahy.

</div>
