<div dir="rtl" align="right">

# التحقّق

[English](../verification.md) | **العربية**

## البوابات

يشغّل CI هذه الأوامر عند كل دفع إلى `main` وعند كل طلب سحب. وتنجح الخمسة محليًا
على التزام الإصدار.

```sh
cargo fmt --all -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked --all-targets
cargo test --locked --release --all-targets
RUSTDOCFLAGS="-D warnings" cargo doc --locked --no-deps
```

## الاختبارات

30 اختبارًا: 17 اختبار وحدة في `src/main.rs` و13 اختبارًا على مستوى العملية في
`tests/cli.rs`.

```console
$ cargo test --locked --all-targets
running 17 tests
test result: ok. 17 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
running 13 tests
test result: ok. 13 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

يعيد تشغيل ملف الإصدار الاختبارات الـ 30 نفسها بالنتيجة نفسها.

تغطي اختبارات الوحدة تحليل الكتل (العناوين والقواعد، والسياجات الحرفية، وجمع
القوائم المرقّمة والنقطية، والالتفاف الناعم للفقرات، وترتيب العناوين والفقرات)،
والتنسيق المضمّن، والروابط، ومعالجة الهروب بمحارف متعددة البايتات، وخاصيتَي
متانة:

- `multibyte_utf8_survives_inline` و`invalid_utf8_is_lossily_replaced` تتحققان
  من أن UTF-8 لا يُقسَم في منتصف محرف أبدًا وأن البايتات غير الصالحة تُستبدل لا
  تُعدّ قاتلة.
- `inline_never_panics_on_arbitrary_char_boundaries` يمرّر حدود محارف عشوائية
  عبر الماسح المضمّن.

تشغّل اختبارات سطر الأوامر الملف التنفيذي المبني وتغطي `--help` و`--version`،
والوسائط غير الصالحة التي تخرج بـ 2 بلا مخرج، و`-` التي تقرأ stdin، وعلامات
القوائم المرقّمة، وترتيب العناوين والفقرات، وstdout المغلق الذي يخرج بلا panic،
والهروب عبر نص متعدد البايتات، وصياغة markdown المكبوتة بعد هروب، وUTF-8 غير
الصالح المعروض فاقدًا، والتسلسلات المتعددة البايتات المقطوعة التي لا تسبب panic.

## فحوص الطرفية

شُغّلت هذه مقابل الملف التنفيذي للإصدار.

المخرج الممرَّر إلى عملية أخرى يحتفظ بتسلسلات ANSI:

```console
$ printf '# h\n' | ./target/release/sifr-md - | sed -n l
\033[38;5;111m\033[1m$
# h\033[0m$
```

`NO_COLOR` لا يغيّر شيئًا، لأن المتغير لا يُقرأ أبدًا:

```console
$ printf '# h\n' | NO_COLOR=1 ./target/release/sifr-md - | sed -n l
\033[38;5;111m\033[1m$
# h\033[0m$
```

سطر من 5000 محرف يخرج سطرًا واحدًا من 5000 محرف. لا يُستعلم عن عرض ولا يُطبّق
التاف:

```console
$ python3 -c "print('a'*5000)" | ./target/release/sifr-md - | sed 's/\x1b\[[0-9;]*m//g' | awk '{print length($0)}'
5000
```

المحارف العريضة تمر دون تغيير:

```console
$ printf '你好 🙂 صفر\n' | ./target/release/sifr-md - | sed 's/\x1b\[[0-9;]*m//g'
你好 🙂 صفر
```

المستهلك الذي يتوقف عن القراءة يغلق الأنبوب بلا خطأ:

```console
$ seq 100000 | ./target/release/sifr-md - | head -n 2 >/dev/null; echo "${PIPESTATUS[1]}"
0
```

الملف الغائب يُبلَّغ عنه على stderr ويخرج بـ 2:

```console
$ ./target/release/sifr-md /tmp/opencode/missing.md; echo "exit=$?"
sifr-md: cannot read /tmp/opencode/missing.md: No such file or directory (os error 2)
exit=2
```

## تدقيق أمثلة CommonMark

يعرض التدقيق كل مثال من CommonMark 0.31.2 ويقارن النص المرئي. وهو أداة تطويرية
تستخدم مكتبة Python القياسية فقط.

```sh
curl -fsSL -o /tmp/opencode/spec-0.31.2.json https://spec.commonmark.org/0.31.2/spec.json
python3 scripts/commonmark-audit.py ./target/release/sifr-md /tmp/opencode/spec-0.31.2.json
```

```console
compared: 652
visible-text match: 245
diverged: 407

section,total,match
ATX headings,18,9
Autolinks,19,8
Backslash escapes,13,4
Blank lines,1,1
Block quotes,25,10
Code spans,22,9
Emphasis and strong emphasis,132,61
Entity and numeric character references,17,6
Fenced code blocks,29,8
HTML blocks,44,0
Hard line breaks,15,13
Images,22,1
Indented code blocks,12,10
Inlines,1,1
Link reference definitions,27,6
Links,90,15
List items,48,26
Lists,26,7
Paragraphs,8,8
Precedence,1,1
Raw HTML,20,7
Setext headings,27,12
Soft line breaks,2,2
Tabs,11,6
Textual content,3,3
Thematic breaks,19,11
```

تزيل المقارنة تسلسلات ANSI وعلامات الكتل التي يضيفها glyphmd (علامات `#`
للعنوان، والنقاط، والأرقام المرتّبة، وأشرطة الاقتباس، والقواعد). وتختزل HTML
المتوقع إلى نص مرئي، وتضيف وجهة الرابط بعد تسميته لأن glyphmd يطبع الوجهة،
وتدمج المسافات. يُهمل التنسيق وبنية الكتل والتفاف الأسطر.

هذا مقياس بقاء نص، لا اختبار مطابقة. كتلة شيفرة مزاحة تبقى كلماتها كنص فقرة
تُعد مطابقة، والكسر الصلب يُعد مطابقة لأن الكلمات لم تتغير. يبيّن جدول الأقسام
أين يبقى النص، لا مصفوفة دعم.

تتجمّع الاختلافات الـ 407 حول ميزات مدخل لا تنفّذها المجموعة الفرعية. كل صف يعدّ
الأمثلة التي تحتوي الميزة في Markdown، وكم منها اختلف. المجموعات متداخلة، فلا
تجمع إلى 407:

| الميزة في المثال | الأمثلة | اختلفت |
|---|---:|---:|
| وسوم HTML | 101 | 89 |
| روابط المراجع | 91 | 79 |
| توكيد الشرطة السفلية | 75 | 41 |
| شيفرة مزاحة | 70 | 32 |
| امتدادات شيفرة متعددة backtick | 44 | 33 |
| الصور | 26 | 25 |
| الكيانات | 20 | 15 |
| الروابط التلقائية | 18 | 15 |
| علامات قوائم متداخلة مزاحة | 18 | 14 |
| أسوار التلدة | 9 | 8 |
| Tabs | 13 | 7 |

اختلافات محددة:

| المثال | المدخل | glyphmd |
|---|---|---|
| 121 | امتداد شيفرة بعلامتَي backtick | تبقى العلامتان نصًا |
| 132 | سياج مزاح بمسافتين | ليس سياجًا؛ تُعرض علامات backtick والنص كفقرة |
| 148 | جدول HTML | تُنسخ الوسوم حرفيًا |
| 80 | عنوان setext | يُطبع سطر `=========` السفلي كنص |
| 228 | `> # Foo` | يُضاف شريط الاقتباس ولا يُحلَّل العنوان داخل الاقتباس |
| 307 | قائمة نقطية متداخلة | يبقى `- bar` نص عنصر |
| 351 | `a * foo bar*` | يُعرض كتوكيد، لأن أول `*` غير فارغ يغلقه |
| 482 | رابط بعنوان | يُطبع العنوان جزءًا من الوجهة |
| 572 | صورة | تُطبع `!` ونص alt والوجهة |
| 594 | رابط تلقائي | تُطبع الأقواس الزاوية نصًا |

</div>
