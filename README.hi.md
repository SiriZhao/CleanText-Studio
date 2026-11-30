<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio लोगो"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>लोगों और AI Agent के लिए खुला दस्तावेज़ और Markdown कार्यस्थल।</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT लाइसेंस</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web कार्यस्थल खोलें</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">डेस्कटॉप ऐप डाउनलोड करें</a> · <a href="docs/USER_GUIDE.md">उपयोगकर्ता मार्गदर्शिका</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [नवीनतम रिलीज़](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio डेस्कटॉप कार्यस्थल](assets/screenshots/current/locale-main-hi.png)

CleanText Studio कॉपी किए गए पाठ और काम के दस्तावेज़ों को स्पष्ट, व्यवस्थित Markdown, TXT और Word फ़ाइलों में बदलने में मदद करता है। डेस्कटॉप ऐप में सफ़ाई और रूपांतरण की पूरी सुविधाएँ हैं; Web संस्करण ब्राउज़र में फ़ाइलों को स्थानीय रूप से संसाधित और निर्यात करता है।

<!-- topic:why -->
## CleanText Studio क्यों चुनें

- कॉपी किए गए पाठ या AI से बने मसौदे साफ़ करें और शीर्षक, सूचियाँ, तालिकाएँ, कोड, लिंक तथा समर्थित सूत्र सुरक्षित रखें।
- Markdown, TXT और DOCX के बीच रूपांतरण करें, निदान देखें और निर्देशों व कोड को जस का तस रखने वाला Agent-ready Markdown प्रीसेट चुनें।
- निर्यात से पहले परिणाम जाँचें। डेस्कटॉप ऐप स्थानीय रूप से इंस्टॉल किए गए LibreOffice की मदद से पुराने बाइनरी DOC दस्तावेज़ भी खोलता है।

<!-- topic:features -->
## मुख्य सुविधाएँ

- **पाठ की सफ़ाई:** Markdown चिह्नों, अनुच्छेदों, URL और बिखरे हुए कार्य-लेबल के व्यवहार को अपनी ज़रूरत के अनुसार तय करें।
- **दस्तावेज़ संरचना:** साझा दस्तावेज़ ट्री शीर्षक, सूचियाँ, तालिकाएँ, मर्ज किए गए सेल, लिंक और समर्थित Word सूत्रों को पूर्वावलोकन तथा निर्यात में बनाए रखता है।
- **रूपांतरण:** Markdown, TXT और DOCX को इनपुट और आउटपुट के रूप में इस्तेमाल करें। समर्थित सूत्र संपादन योग्य Word समीकरण बन सकते हैं। जिन तत्वों का रूप सरल हो सकता है, वे निदान में दिखते हैं और उनकी समीक्षा ज़रूरी हो सकती है।
- **वैकल्पिक AI सुधार:** अपनी कुंजी से सेवा प्रदाता सेट करें और भेजने से पहले पाठ जाँचें। AI का सुझाव स्थानीय परिणाम को अपने आप नहीं बदलता।
- **इंटरफ़ेस:** अरबी RTL सहित 12 भाषाएँ और हल्की, गहरी या सिस्टम के अनुसार थीम।

<!-- topic:desktop -->
<!-- topic:web -->
## डेस्कटॉप और Web

| सुविधा | डेस्कटॉप | Web |
| --- | --- | --- |
| इनपुट और आउटपुट | Markdown, TXT, DOCX | Markdown, TXT, DOCX |
| बाइनरी `.doc` | स्थानीय LibreOffice आवश्यक | समर्थित नहीं |
| बैच रूपांतरण | फ़ाइल कतार | एक बार में एक फ़ाइल |
| सफ़ाई | पूरी संरचना सहित | ब्राउज़र में सफ़ाई प्रक्रिया |
| फ़ाइल सीमा | उपलब्ध सिस्टम संसाधनों पर निर्भर | हर फ़ाइल 20 MiB तक |
| Word संरचना | मूल तालिकाएँ, समर्थित मर्ज सेल और OMML सूत्र | Word-विशेष तत्व सरल हो सकते हैं; सूत्र पाठ के रूप में दिखते हैं |
| AI सुधार | वैकल्पिक BYOK सेवा प्रदाता | उपलब्ध नहीं |
| भाषाएँ और थीम | 12 भाषाएँ; हल्की, गहरी, सिस्टम | 12 भाषाएँ; हल्की, गहरी, सिस्टम |

Web संस्करण ब्राउज़र के Web Worker में दस्तावेज़ संसाधित करता है और फ़ाइलें अपलोड नहीं करता। प्रारूपों और सीमाओं के लिए [रूपांतरण मार्गदर्शिका](docs/DOCUMENT_CONVERSION.md) देखें।

<!-- topic:download -->
## डाउनलोड और जल्दी शुरू करें

[Web कार्यस्थल](https://sirizhao.github.io/CleanText-Studio/) बिना इंस्टॉलेशन के इस्तेमाल करें। डेस्कटॉप बिल्ड [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest) पर उपलब्ध हैं:

- Windows x64 इंस्टॉलर और पोर्टेबल ZIP
- macOS Apple Silicon ZIP
- Linux x86_64 tar.gz
- ऑफ़लाइन उपयोग के लिए Web ZIP

**v2.5.5-r1** रिलीज़ में संशोधित पैकेज हैं; ऐप का संस्करण **2.5.5** ही है। ये पैकेज मूल `v2.5.5` टैग के पैकेज से अलग हैं। उसी रिलीज़ पेज से `SHA256SUMS.txt` डाउनलोड करके फ़ाइल का हैश मिलाएँ। Windows पैकेज हस्ताक्षरित नहीं हैं; macOS पैकेज भी हस्ताक्षरित और नोटराइज़्ड नहीं हैं।

सोर्स कोड से विकास के लिए Python 3.12 इस्तेमाल करें:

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
## गोपनीयता

पाठ की सफ़ाई और दस्तावेज़ रूपांतरण स्थानीय रूप से चलते हैं। Web संस्करण की फ़ाइलें ब्राउज़र में ही रहती हैं। डेस्कटॉप का वैकल्पिक AI सुधार चुना हुआ पाठ आपके कॉन्फ़िगर किए गए सेवा प्रदाता को तभी भेजता है जब आप अनुरोध की समीक्षा करके पुष्टि करते हैं। आगे का डेटा प्रबंधन उस प्रदाता की नीतियों पर निर्भर है। जहाँ सुविधा उपलब्ध है, API कुंजियाँ ऑपरेटिंग सिस्टम के क्रेडेंशियल स्टोर में रखी जाती हैं; उन्हें केवल मौजूदा सत्र तक भी सीमित रखा जा सकता है। कुंजी सामान्य सेटिंग्स JSON में नहीं लिखी जाती। अधिक जानकारी के लिए [AI और गोपनीयता](docs/AI_PRIVACY.md) देखें।

<!-- topic:developer -->
## विकास और योगदान

डेस्कटॉप ऐप Python और PySide6 पर बना है; स्थिर Web ऐप TypeScript, Vite और ब्राउज़र Worker का उपयोग करता है। मुख्य कोड `src/cleantext_studio/` और Web कोड `web/src/` में है। [विकास मार्गदर्शिका](docs/DEVELOPMENT.md), [आर्किटेक्चर](docs/ARCHITECTURE.md) और [योगदान निर्देश](CONTRIBUTING.md) से शुरुआत करें।

`ruff check .`, `mypy src` और `python -m pytest` चलाएँ। `web/` में `npm ci`, `npm test`, `npm run build` और `npm run e2e` चलाएँ।

<!-- topic:license -->
## परियोजना

यह परियोजना [MIT लाइसेंस](LICENSE) के अंतर्गत उपलब्ध है। [बदलाव सूची](CHANGELOG.md), [सुरक्षा नीति](SECURITY.md), [तृतीय-पक्ष लाइसेंस](THIRD_PARTY_LICENSES.md) और [तृतीय-पक्ष सूचनाएँ](THIRD_PARTY_NOTICES.md) भी देखें। बग रिपोर्ट, केंद्रित सुधार तथा दस्तावेज़ और अनुवाद में योगदान का स्वागत है।
