<div dir="rtl">

<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="شعار CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>مساحة عمل مفتوحة المصدر للمستندات وMarkdown، للأشخاص ووكلاء الذكاء الاصطناعي.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">رخصة MIT</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">افتح مساحة Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">نزّل تطبيق سطح المكتب</a> · <a href="docs/USER_GUIDE.md">دليل المستخدم</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [أحدث إصدار](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![مساحة عمل CleanText Studio لسطح المكتب](assets/screenshots/current/locale-main-ar.png)

يساعد CleanText Studio على تحويل النصوص المنسوخة ومستندات العمل إلى ملفات Markdown وTXT وWord واضحة ومنظمة. يوفّر تطبيق سطح المكتب إمكانات التنظيف والتحويل الكاملة، بينما يعالج إصدار Web الملفات ويصدّرها محليًا داخل المتصفح.

<!-- topic:why -->
## لماذا تستخدم CleanText Studio

- نظّف النصوص المنسوخة ومسودات الذكاء الاصطناعي مع الحفاظ على العناوين والقوائم والجداول والتعليمات البرمجية والروابط والصيغ المدعومة.
- حوّل بين Markdown وTXT وDOCX، وراجع التشخيصات، واستخدم إعداد Agent-ready Markdown للحفاظ على التعليمات والشفرة.
- راجع النتيجة قبل التصدير. كما يستطيع تطبيق سطح المكتب قراءة ملفات DOC الثنائية القديمة عبر LibreOffice المثبّت محليًا.

<!-- topic:features -->
## الميزات

- **تنظيف النص:** تحكّم في معالجة علامات Markdown والفقرات وعناوين URL وتسميات الإجراءات المجزأة.
- **بنية المستند:** تحافظ شجرة مستند موحّدة على العناوين والقوائم والجداول والخلايا المدمجة والروابط وصيغ Word المدعومة أثناء المعاينة والتصدير.
- **تحويل التنسيقات:** يدعم إدخال وإخراج Markdown وTXT وDOCX. يمكن تصدير الصيغ المدعومة كمعادلات Word قابلة للتحرير. تظهر العناصر التي قد تُبسّط في التشخيصات وقد تحتاج إلى مراجعة.
- **تحسين اختياري بالذكاء الاصطناعي:** أعدّ مزوّدًا بمفتاحك الخاص وراجع النص قبل إرساله. لا يستبدل اقتراح الذكاء الاصطناعي النتيجة المحلية تلقائيًا.
- **الواجهة:** 12 لغة، منها العربية باتجاه RTL، وسمات فاتحة أو داكنة أو وفق النظام.

<!-- topic:desktop -->
<!-- topic:web -->
## إصدار سطح المكتب وإصدار Web

| الإمكانية | سطح المكتب | Web |
| --- | --- | --- |
| الإدخال والإخراج | Markdown وTXT وDOCX | Markdown وTXT وDOCX |
| ملف `.doc` ثنائي | يتطلب LibreOffice محليًا | غير مدعوم |
| التحويل الدفعي | قائمة انتظار للملفات | ملف واحد في كل مرة |
| التنظيف | كامل ويحافظ على البنية | سير عمل تنظيف داخل المتصفح |
| حد حجم الملف | وفق موارد النظام المتاحة | 20 MiB لكل ملف |
| بنية Word | جداول أصلية وخلايا مدمجة وصيغ OMML مدعومة | قد تُبسّط عناصر Word الخاصة؛ تُمثّل الصيغ كنص |
| تحسين الذكاء الاصطناعي | مزوّد BYOK اختياري | غير متاح |
| اللغات والسمات | 12 لغة؛ فاتح وداكن ووفق النظام | 12 لغة؛ فاتح وداكن ووفق النظام |

يعالج إصدار Web المستندات داخل Web Worker في المتصفح ولا يرفع الملفات. راجع [دليل التحويل](docs/DOCUMENT_CONVERSION.md) لمعرفة التنسيقات والحدود.

<!-- topic:download -->
## التنزيل والبدء السريع

استخدم [مساحة Web](https://sirizhao.github.io/CleanText-Studio/) دون تثبيت. تتوفر إصدارات سطح المكتب في [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest):

- مثبّت Windows x64 وملف ZIP محمول
- ملف ZIP لنظام macOS Apple Silicon
- ملف tar.gz لنظام Linux x86_64
- ملف Web ZIP للاستخدام دون اتصال

يحتوي الإصدار **v2.5.5-r1** على حزم منقّحة، مع بقاء إصدار التطبيق **2.5.5**. تختلف هذه الملفات عن حزم الوسم الأصلي `v2.5.5`. نزّل `SHA256SUMS.txt` من صفحة الإصدار نفسها وقارن بصمة الملف. حزم Windows غير موقّعة؛ وحزم macOS غير موقّعة وغير موثّقة من Apple.

للتطوير من المصدر، استخدم Python 3.12:

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

<!-- topic:privacy -->
## الخصوصية

يُنفّذ تنظيف النص وتحويل المستندات محليًا. تبقى ملفات إصدار Web داخل المتصفح. لا يرسل تحسين الذكاء الاصطناعي الاختياري على سطح المكتب النص المحدد إلى المزوّد الذي أعددته إلا بعد مراجعته وتأكيد الطلب. تخضع معالجة المزوّد لسياساته. عند الدعم، تُحفظ مفاتيح API في مخزن بيانات الاعتماد الخاص بنظام التشغيل، أو يمكن إبقاؤها في الذاكرة طوال الجلسة فقط. لا تُكتب المفاتيح في ملف إعدادات JSON العادي. راجع [الذكاء الاصطناعي والخصوصية](docs/AI_PRIVACY.md).

<!-- topic:developer -->
## التطوير والمساهمة

يستخدم تطبيق سطح المكتب Python وPySide6، بينما يستخدم إصدار Web الثابت TypeScript وVite وعمّال المتصفح. يوجد المصدر الأساسي في `src/cleantext_studio/` ومصدر Web في `web/src/`. ابدأ بـ[دليل التطوير](docs/DEVELOPMENT.md) و[البنية التقنية](docs/ARCHITECTURE.md) و[إرشادات المساهمة](CONTRIBUTING.md).

شغّل `ruff check .` و`mypy src` و`python -m pytest`. وفي `web/` شغّل `npm ci` و`npm test` و`npm run build` و`npm run e2e`.

<!-- topic:license -->
## المشروع

المشروع متاح بموجب [رخصة MIT](LICENSE). راجع أيضًا [سجل التغييرات](CHANGELOG.md) و[سياسة الأمان](SECURITY.md) و[تراخيص الجهات الخارجية](THIRD_PARTY_LICENSES.md) و[إشعارات الجهات الخارجية](THIRD_PARTY_NOTICES.md). نرحّب ببلاغات الأخطاء والإصلاحات المحددة والمساهمات في الوثائق والترجمات.

</div>
