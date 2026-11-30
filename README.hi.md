<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio लोगो"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>दस्तावेज़ साफ़ करें, फिर आगे के काम के लिए तैयार रहें।</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI स्थिति"></a> · <a href="LICENSE">MIT लाइसेंस</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web कार्यक्षेत्र आज़माएँ</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">डेस्कटॉप ऐप डाउनलोड करें</a> · <a href="docs/USER_GUIDE.md">उपयोगकर्ता मार्गदर्शिका</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [नवीनतम रिलीज़](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio का डेस्कटॉप कार्यक्षेत्र](assets/screenshots/current/locale-main-hi.png)

CleanText Studio एक ओपन-सोर्स दस्तावेज़ कार्यक्षेत्र है, जो कॉपी किए गए पाठ और रोज़मर्रा के दस्तावेज़ों को व्यवस्थित Markdown, TXT और Word फ़ाइलों में बदलने में मदद करता है। इसमें पाठ साफ़ करें, फ़ॉर्मैट बदलें, परिणाम का पूर्वावलोकन करें और दस्तावेज़ की संरचना जाँचें। डेस्कटॉप ऐप कई फ़ाइलों की कतार और Word दस्तावेज़ों के विस्तृत काम के लिए है; Web संस्करण बिना इंस्टॉल किए ब्राउज़र में एक फ़ाइल संभालता है।

[**Web कार्यक्षेत्र आज़माएँ**](https://sirizhao.github.io/CleanText-Studio/) · [**डेस्कटॉप ऐप डाउनलोड करें**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [उपयोगकर्ता मार्गदर्शिका पढ़ें](docs/USER_GUIDE.md)

यदि CleanText Studio पढ़ाई, काम या विकास में उपयोगी हो, तो [GitHub पर स्टार दें](https://github.com/SiriZhao/CleanText-Studio), ताकि दूसरे लोग भी इस परियोजना को खोज सकें।

<!-- topic:toc -->
## इस पृष्ठ पर

[इसे क्यों चुनें](#cleantext-studio-क्यों-उपयोग-करें) · [सुविधाएँ](#सुविधाएँ) · [डेस्कटॉप या-web](#डेस्कटॉप-या-web) · [शुरुआत](#पाँच-मिनट-में-शुरू-करें) · [किसके लिए](#किन-लोगों-के-लिए-उपयोगी) · [फ़ॉर्मैट](#फ़ॉर्मैट-सहायता-तालिका) · [उदाहरण](#दोहराए-जा-सकने-वाले-उदाहरण) · [आर्किटेक्चर](#आर्किटेक्चर-एक-नज़र-में) · [गोपनीयता](#गोपनीयता-और-डेटा-पर-नियंत्रण) · [सवाल](#अक्सर-पूछे-जाने-वाले-सवाल) · [योगदान](#परियोजना-में-योगदान)

<!-- topic:why -->
## CleanText Studio क्यों उपयोग करें

वेब पेज, चैट या AI टूल से कॉपी किए गए पाठ में अक्सर अटपटे line breaks, बेकार Markdown चिह्न और असंगत सूचियाँ होती हैं। Word में शीर्षक, तालिका का सेल और गणितीय सूत्र केवल अक्षरों की शृंखला नहीं हैं। साधारण खोज और बदलने की सुविधा उपयोगी संरचना और फ़ॉर्मैटिंग के अवशेषों में भरोसेमंद अंतर नहीं कर पाती।

CleanText Studio से दस्तावेज़ साफ़ करें और रूपांतरित करें, फिर निर्यात से पहले संरचित पूर्वावलोकन और जाँच-सूचनाएँ देखें। Markdown एक पाठ फ़ॉर्मैट है जिसमें शीर्षक, सूची, लिंक, कोड और तालिकाओं के लिए सरल चिह्न होते हैं; DOCX Word का संपादन योग्य दस्तावेज़ फ़ॉर्मैट है। इनके बीच रूपांतरण से दस्तावेज़ पर आगे काम करना, साझा करना या AI कार्यप्रवाह के लिए संदर्भ व्यवस्थित करना आसान होता है।

Web संस्करण बिना डेस्कटॉप ऐप इंस्टॉल किए आज़माया जा सकता है। किसी भी संस्करण के लिए CleanText Studio खाते की ज़रूरत नहीं है। परियोजना MIT लाइसेंस के अंतर्गत है। सामान्य सफ़ाई और रूपांतरण के लिए AI सेवा, API key या मॉडल प्रदाता को भुगतान आवश्यक नहीं है।

<!-- topic:features -->
## सुविधाएँ

- **पाठ की सफ़ाई:** Markdown चिह्नों, अनुच्छेदों और line breaks, URL तथा टूटे हुए action labels को कैसे संभालना है, चुनें। कॉपी या निर्यात से पहले स्रोत और परिणाम देखें।
- **दस्तावेज़ संरचना:** शीर्षक, अनुच्छेद, सूचियाँ, लिंक, कोड, तालिकाएँ और समर्थित सूत्र दस्तावेज़ के हिस्सों के रूप में संभाले जाते हैं; चिह्न बिना सोचे-समझे नहीं हटाए जाते।
- **Markdown, TXT और Word रूपांतरण:** Markdown, UTF-8 पाठ और DOCX आयात व निर्यात करें। जाँच-सूचनाएँ उन हिस्सों को दिखाती हैं जिन्हें देखना चाहिए।
- **तालिकाएँ और सूत्र:** डेस्कटॉप संस्करण Word की मूल तालिकाएँ, समर्थित merged cells और पहचाने गए LaTeX-जैसे या Word OMML सूत्र संभालता है। समर्थित सूत्र संपादन योग्य Word equations के रूप में निर्यात हो सकते हैं; इसका अर्थ पूरे LaTeX का समर्थन नहीं है।
- **Agent-ready Markdown:** नियम-आधारित preset पहचाने जा सकने वाले चरणों और सूचियों को व्यवस्थित करता है तथा code fences, paths और निर्देश बनाए रखता है। यह Codex, Claude Code या किसी अन्य Agent को चलाता, नियंत्रित या आधिकारिक रूप से एकीकृत नहीं करता।
- **वैकल्पिक AI सुधार:** डेस्कटॉप पर अपना provider और key सेट करें, चुने गए पाठ और अनुरोध की जानकारी जाँचें, फिर भेजने की पुष्टि करें। सुझाव स्वीकार करने से पहले उसकी समीक्षा करें।
- **बहुभाषी इंटरफ़ेस:** दोनों संस्करण अरबी RTL सहित 12 भाषाएँ तथा हल्की, गहरी और सिस्टम के अनुसार थीम देते हैं।

<!-- topic:desktop -->
<!-- topic:web -->
## डेस्कटॉप या Web

| सुविधा | डेस्कटॉप | Web |
| --- | --- | --- |
| Markdown, TXT, DOCX इनपुट और आउटपुट | हाँ | हाँ |
| पुराना binary `.doc` | हाँ, स्थानीय LibreOffice के साथ | नहीं |
| एक से अधिक फ़ाइलें | फ़ाइल कतार | एक समय में एक फ़ाइल |
| फ़ाइल आकार सीमा | उपलब्ध सिस्टम संसाधनों पर निर्भर | प्रति फ़ाइल 20 MiB |
| Word तालिकाएँ और merged cells | मूल तालिकाएँ और समर्थित merges | आयातित संरचना सामान्यीकृत हो सकती है |
| Word सूत्र | समर्थित OMML संपादन योग्य रह सकता है | सूत्र पाठ के रूप में दिखते हैं |
| वैकल्पिक AI सुधार | अपने configured provider के साथ | उपलब्ध नहीं |
| भाषाएँ और थीम | 12; हल्की, गहरी, सिस्टम | 12; हल्की, गहरी, सिस्टम |

Web क्लाइंट एक static browser app है। Web Worker चुनी गई फ़ाइल को ब्राउज़र में स्थानीय रूप से संसाधित करता है; सफ़ाई और रूपांतरण के दौरान फ़ाइल की सामग्री अपलोड नहीं होती। होस्ट की गई साइट खोलने पर सामान्य hosting अनुरोध होते हैं और offline उपलब्धता की गारंटी नहीं है। जल्दी एक फ़ाइल के काम के लिए Web चुनें; फ़ाइल कतार, पुराने `.doc`, Word संरचना के विस्तृत काम या वैकल्पिक AI सुधार के लिए डेस्कटॉप चुनें।

![CleanText Studio का दस्तावेज़ रूपांतरण कार्यक्षेत्र](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## पाँच मिनट में शुरू करें

### Web संस्करण आज़माएँ

1. [CleanText Studio Web कार्यक्षेत्र](https://sirizhao.github.io/CleanText-Studio/) खोलें। खाते या API key की आवश्यकता नहीं है।
2. साइडबार में **Text Cleaning** या **Document Conversion** चुनें।
3. स्रोत क्षेत्र में पाठ चिपकाएँ, या **Open file** से 20 MiB तक की Markdown, TXT या DOCX फ़ाइल खोलें।
4. रूपांतरण के लिए आउटपुट फ़ॉर्मैट और ज़रूरत के अनुसार **Agent-ready Markdown** जैसा preset चुनें।
5. **Clean text** या **Convert** चलाएँ। पूर्वावलोकन और जाँच-सूचनाएँ देखें, फिर **Copy** या **Download** चुनें।

गाढ़े अक्षरों में दिए नाम अंग्रेज़ी इंटरफ़ेस के मौजूदा लेबल हैं; ऐप में 12 भाषाएँ हैं। Web binary `.doc`, batch processing या AI सुधार नहीं करता। Word के कुछ विशेष हिस्से सरल किए जा सकते हैं और सूत्र मूल Word equation के बजाय पाठ के रूप में निर्यात होते हैं। विवरण के लिए [रूपांतरण मार्गदर्शिका](docs/DOCUMENT_CONVERSION.md) देखें।

### पाठ 1: AI टूल से कॉपी किए पाठ को साफ़ करें

**Text Cleaning** खोलें, मसौदा चिपकाएँ, उसके स्रोत के अनुसार सफ़ाई विकल्प चुनें और प्रक्रिया चलाएँ। पाठ या दस्तावेज़ पूर्वावलोकन में स्रोत और परिणाम की तुलना करें। शीर्षक, सूचियाँ, लिंक और सूत्र जाँचें; फिर Markdown, TXT या DOCX में कॉपी अथवा निर्यात करें। निर्यात की समीक्षा होने तक मूल दस्तावेज़ सुरक्षित रखें।

### पाठ 2: Markdown को संपादन योग्य Word दस्तावेज़ में बदलें

**Document Conversion** में `.md` फ़ाइल खोलें, लक्ष्य DOCX चुनें और सामग्री के अनुकूल संरचना preset सेट करें। रूपांतरण के बाद पूर्वावलोकन, जाँच-सूचनाएँ, तालिकाएँ और सूत्र देखें। DOCX डाउनलोड करके Word या किसी संगत संपादक में खोलें। पृष्ठ-विभाजन और लेआउट बिल्कुल समान होना आवश्यक नहीं है।

### पाठ 3: Agent कार्यप्रवाह के लिए Markdown तैयार करें

डेस्कटॉप के **Document Conversion** में TXT या DOCX खोलें, Markdown आउटपुट चुनें और **Agent-ready Markdown** preset लागू करें। निर्यात से पहले शीर्षक, चरण, सूचियाँ, code blocks, paths और जाँच-सूचनाएँ देखें। फिर Markdown को अपने Agent के संदर्भ या निर्देशों में शामिल करें। CleanText Studio दस्तावेज़ तैयार करता है; Agent अलग से चलाया जाता है।

<!-- topic:download -->
## डाउनलोड और इंस्टॉल

पैकेज [नवीनतम GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) में उपलब्ध हैं:

- **Windows x64:** सामान्य इंस्टॉल के लिए Setup installer या extract करके चलाने के लिए Portable ZIP।
- **macOS Apple Silicon:** Apple Silicon Mac के लिए ZIP।
- **Linux x86_64:** tar.gz पैकेज।
- **Web:** offline ZIP; कुछ browser सुविधाओं या integrations को फिर भी नेटवर्क की आवश्यकता हो सकती है।

डेस्कटॉप पैकेज में runtime शामिल है, अलग से Python इंस्टॉल करने की ज़रूरत नहीं। ऐप का वर्तमान संस्करण **2.5.5** है; संशोधित रिलीज़ **v2.5.5-r1** की अपनी फ़ाइलें हैं, जो मूल `v2.5.5` tag की फ़ाइलों से अलग हैं। पुराने नाम खोजने के बजाय नवीनतम रिलीज़ लिंक चुनें।

Windows पैकेज हस्ताक्षरित नहीं हैं। macOS पैकेज भी हस्ताक्षरित और notarized नहीं है, इसलिए सिस्टम सुरक्षा चेतावनी दिखा सकता है। आधिकारिक रिलीज़ स्रोत और checksum जाँचें; सिस्टम सुरक्षा बंद न करें। Windows installer को सिस्टम सेटिंग से हटाएँ। Portable संस्करण हटाने के लिए extract किया हुआ फ़ोल्डर मिटाएँ। macOS पर ZIP खोलने के बाद सामान्य सुरक्षा निर्देशों का पालन करें। Linux में सिस्टम लाइब्रेरी की कमी बताए तो रिलीज़ नोट देखें।

उसी रिलीज़ से `SHA256SUMS.txt` डाउनलोड करें और पैकेज का hash मिलाएँ। Windows PowerShell उदाहरण:

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-r1-Windows-x64-Setup.exe -Algorithm SHA256
```

Hash का मिलान यह बताता है कि फ़ाइल प्रकाशित checksum से मेल खाती है; यह code signature नहीं है। अधिक जानकारी के लिए [build और release मार्गदर्शिका](docs/RELEASE.md) देखें।

<!-- topic:privacy -->
## गोपनीयता और डेटा पर नियंत्रण

बुनियादी सफ़ाई, पूर्वावलोकन और दस्तावेज़ रूपांतरण स्थानीय रूप से चलते हैं। Web Worker चुनी गई फ़ाइल को ब्राउज़र में संसाधित करता है; सफ़ाई और रूपांतरण सामग्री अपलोड नहीं करते। होस्ट किया हुआ Web पृष्ठ खोलने के लिए सामान्य वेब अनुरोध होते हैं और offline संचालन की गारंटी नहीं है।

AI सुधार वैकल्पिक है और केवल डेस्कटॉप पर उपलब्ध है। Provider सेट करने, पाठ चुनने, अनुरोध देखने और भेजने की पुष्टि करने के बाद चुना हुआ पाठ configured सेवा को भेजा जाता है। सेवा उसे कैसे रखती या उपयोग करती है, यह उसकी नीति पर निर्भर है। जहाँ समर्थित हो, API key ऑपरेटिंग सिस्टम के credential store में रहती है; इसे केवल मौजूदा session तक भी रखा जा सकता है। यह सामान्य settings JSON में नहीं लिखी जाती। संवेदनशील जानकारी की जाँच best-effort है, गारंटी नहीं। भेजने से पहले पाठ और provider जाँचें।

[गोपनीयता](docs/PRIVACY.md), [AI डेटा प्रबंधन](docs/AI_PRIVACY.md), [API सेटिंग](docs/API_CONFIGURATION.md) और [सुरक्षा नीति](SECURITY.md) पढ़ें।

<!-- topic:scenarios -->
## किन लोगों के लिए उपयोगी

| उपयोगकर्ता | आम काम | शुरुआत कैसे करें |
| --- | --- | --- |
| सामान्य कंप्यूटर उपयोगकर्ता | वेब या चैट से कॉपी किए पाठ की पंक्तियाँ ठीक करना | पाठ चिपकाएँ, पूर्वावलोकन देखें, फिर कॉपी या डाउनलोड करें |
| विद्यार्थी | कक्षा नोट्स और अध्ययन सामग्री व्यवस्थित करना | शीर्षक और सूचियाँ रखें, संपादन योग्य DOCX निर्यात करें |
| शोधकर्ता | समर्थित सूत्र और तालिकाएँ Word में ले जाना | डेस्कटॉप पर रूपांतरण करें और जाँच-सूचनाएँ देखें |
| कार्यालय कर्मी | मीटिंग नोट्स और रिपोर्ट व्यवस्थित करना | TXT, Markdown या DOCX खोलें, संरचना जाँचें और निर्यात करें |
| लेखक | मसौदे को दूसरे फ़ॉर्मैट में उपयोग करना | साझा करने से पहले पूर्वावलोकन की तुलना करें |
| AI उपयोगकर्ता | कार्य निर्देश और परियोजना संदर्भ तैयार करना | Agent-ready Markdown निर्यात कर code और paths जाँचें |
| डेवलपर | विनिर्देश और repository नोट्स व्यवस्थित करना | शीर्षक, लिंक, सूचियाँ और code blocks पठनीय रखें |

<!-- topic:conversion -->
## फ़ॉर्मैट सहायता तालिका

तालिका में दिए स्रोत फ़ॉर्मैट संबंधित आउटपुट में बदले जा सकते हैं। Binary `.doc` पुराना Word फ़ॉर्मैट है; यह DOCX का दूसरा नाम नहीं है।

| स्रोत | डेस्कटॉप आउटपुट | Web आउटपुट | टिप्पणी |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | पूर्वावलोकन और निर्यात के लिए संरचना parse होती है |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | संरचना पहचान सामग्री और preset पर निर्भर है |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Web Word के विशेष हिस्सों को सरल कर सकता है |
| Binary `.doc` | Markdown, TXT, DOCX; स्थानीय LibreOffice आवश्यक | समर्थित नहीं | LibreOffice अलग से इंस्टॉल करें |

डेस्कटॉप रूपांतरण समर्थित सामग्री के लिए संरचित document tree का उपयोग करता है और मूल तालिकाएँ, समर्थित merged cells तथा पहचाने गए सूत्र सुरक्षित रख सकता है। Header, footer, text box, comment, field, footnote, image, जटिल तालिका या असमर्थित सूत्र पूरी तरह जस के तस न रहें। Markdown हर Word layout व्यक्त नहीं कर सकता। जाँच-सूचनाएँ पढ़ें और महत्वपूर्ण निर्यात को लक्ष्य ऐप में खोलें। कोई रूपांतरण पूर्णतः lossless या pixel-समान होने की गारंटी नहीं देता। सीमाओं के लिए [रूपांतरण मार्गदर्शिका](docs/DOCUMENT_CONVERSION.md) देखें।

<!-- topic:examples -->
## दोहराए जा सकने वाले उदाहरण

Agent-ready Markdown preset पहचाने जा सकने वाले क्रमांकित चरणों को नियमों के अनुसार व्यवस्थित करता है; यह किसी मॉडल से पाठ दोबारा नहीं लिखवाता।

**इनपुट पाठ**

```text
1. परियोजना का लक्ष्य
पाठक और दायरा बताएँ।
2. सीमाएँ
स्रोत फ़ाइलों में बदलाव न करें।
```

**डेस्कटॉप कन्वर्टर का वास्तविक आउटपुट**

```markdown
# परियोजना का लक्ष्य
पाठक और दायरा बताएँ।
## सीमाएँ
स्रोत फ़ाइलों में बदलाव न करें।
```

सामान्य कार्रवाई सूची की सामग्री जस की तस रहती है:

```text
- स्रोत की समीक्षा करें
- चेतावनियाँ जाँचें
- परिणाम निर्यात करें
```
Markdown में भी यह सूची ही रहती है; इसे शीर्षक में नहीं बदला जाता और कोई मॉडल इसे दोबारा नहीं लिखता।

डेस्कटॉप DOCX प्रक्रिया में `$x^2 + y^2 = z^2$` जैसा समर्थित सूत्र संपादन योग्य Word equation बन सकता है। जाँच-सूचना और वास्तविक फ़ाइल देखें। यह उदाहरण पूरे LaTeX के समर्थन का दावा नहीं है; Web में सूत्र पाठ के रूप में दिखते हैं।

<!-- topic:architecture -->
## आर्किटेक्चर एक नज़र में

डेस्कटॉप और ब्राउज़र क्लाइंट की processing pipelines अलग हैं। उत्पाद की अवधारणाएँ और localization साझा हैं, एक ही cross-platform runtime नहीं।

```mermaid
flowchart LR
  U["उपयोगकर्ता"] --> D["डेस्कटॉप: Python / PySide6"]
  U --> W["Web: TypeScript / Vite"]
  D --> DC["सफ़ाई और दस्तावेज़ रूपांतरण"]
  DC --> DT["Document tree / import / export / सूत्र"]
  DT --> DP["पूर्वावलोकन और जाँच"]
  D --> AI["वैकल्पिक provider interface"]
  AI --> EXT["उपयोगकर्ता की पुष्टि के बाद अनुरोध"]
  W --> WW["Browser Web Worker"]
  WW --> WC["ब्राउज़र में सफ़ाई और रूपांतरण"]
  WC --> WP["पूर्वावलोकन और डाउनलोड"]
```

डेस्कटॉप ऐप में cleaners, document models और adapters, converters, import/export, formula handling, PySide6 UI तथा वैकल्पिक AI providers अलग-अलग हैं। Static Web app की अपनी TypeScript Worker pipeline और browser libraries हैं; इसमें डेस्कटॉप LibreOffice bridge या AI provider layer नहीं है।

```text
src/cleantext_studio/  डेस्कटॉप ऐप और दस्तावेज़ processing
web/src/               ब्राउज़र workspace, Worker, conversion, localization
tests/                 unit, document, integration, regression और UI tests
docs/                  उपयोग, conversion, privacy, architecture और development guides
```

<!-- topic:limitations -->
## ज्ञात सीमाएँ

- संरचना को ध्यान में रखकर किया गया रूपांतरण भी पूर्णता से lossless या pixel-समान layout की गारंटी नहीं देता।
- Web एक बार में एक फ़ाइल, अधिकतम 20 MiB तक संभालता है; `.doc` और AI सुधार समर्थित नहीं हैं।
- Web का DOCX import Word के विशेष हिस्सों को सरल कर सकता है। सूत्र editable OMML के बजाय पाठ के रूप में निर्यात होते हैं।
- डेस्कटॉप पर binary `.doc` बदलने के लिए स्थानीय LibreOffice चाहिए।
- केवल समर्थित सूत्र editable Word equations बन सकते हैं। गलत या असमर्थित सूत्रों की समीक्षा आवश्यक है।
- कुछ दस्तावेज़ हिस्से सरल या छूट सकते हैं; जाँच-सूचनाएँ देखें और महत्वपूर्ण परिणाम लक्ष्य ऐप में जाँचें।
- वैकल्पिक AI सुधार के लिए अपना provider सेट करना होगा और शुल्क लग सकता है। परियोजना सार्वजनिक API key नहीं देती।

<!-- topic:faq -->
## अक्सर पूछे जाने वाले सवाल

**क्या यह मुफ़्त है? क्या खाता बनाना होगा?**

परियोजना MIT लाइसेंस के तहत है। Web या डेस्कटॉप उपयोग के लिए CleanText Studio खाते की ज़रूरत नहीं है।

**क्या AI या API key अनिवार्य है?**

नहीं। सफ़ाई और रूपांतरण AI के बिना चलते हैं। अपनी key केवल तब सेट करें जब डेस्कटॉप का AI सुधार इस्तेमाल करना चाहें।

**क्या मेरी फ़ाइलें अपलोड होती हैं?**

सफ़ाई और रूपांतरण सामग्री को स्थानीय रूप से संसाधित करते हैं; Web में browser Worker काम करता है। AI अनुरोध की पुष्टि करने पर चुना हुआ पाठ configured provider को भेजा जाता है।

**क्या Word दस्तावेज़ और सूत्र समर्थित हैं?**

दोनों संस्करण DOCX संभालते हैं, पर संरचना सुरक्षित रखने की क्षमता अलग है। डेस्कटॉप समर्थित संरचनाएँ रख सकता है और पहचाने गए सूत्र editable Word equations के रूप में निर्यात कर सकता है। Web Word हिस्सों को सरल कर सकता है और सूत्र पाठ बनते हैं। Binary `.doc` के लिए डेस्कटॉप और स्थानीय LibreOffice चाहिए।

**Word का layout क्यों बदल गया?**

Word में ऐसे layout और objects हो सकते हैं जिन्हें Markdown या browser converter व्यक्त नहीं कर सकता। जाँच-सूचनाएँ और [conversion notes](docs/DOCUMENT_CONVERSION.md) देखें, फिर DOCX editor में फ़ाइल जाँचें।

**सिस्टम डाउनलोड के बारे में चेतावनी क्यों देता है?**

मौजूदा Windows पैकेज हस्ताक्षरित नहीं हैं; macOS पैकेज भी हस्ताक्षरित और notarized नहीं है। आधिकारिक Release से डाउनलोड करें, checksum जाँचें और सिस्टम निर्देशों का पालन करें। सुरक्षा बंद न करें।

**भाषा या थीम कैसे बदलें?**

**Settings** खोलें और भाषा या **Light**, **Dark**, **System** चुनें। दोनों क्लाइंट 12 भाषाएँ और ये तीन थीम देते हैं।

<!-- topic:contribute -->
## परियोजना में योगदान

योगदान के लिए प्रोग्रामिंग जानना ज़रूरी नहीं। कोई workflow आज़माएँ, वास्तविक उपयोग का उदाहरण साझा करें, दोहराई जा सकने वाली समस्या बताएँ या अनुवाद को बेहतर बनाने में मदद करें। दस्तावेज़ और localization सुधार भी उपयोगी हैं।

1. [मौजूदा Issues](https://github.com/SiriZhao/CleanText-Studio/issues) और Pull Requests देखें; बड़े बदलाव शुरू करने से पहले चर्चा करें।
2. Bug report में संस्करण, ऑपरेटिंग सिस्टम, समस्या दोहराने के चरण, अपेक्षित और वास्तविक परिणाम [रिपोर्ट फ़ॉर्म](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml) में दें।
3. डेवलपर repository का Fork लेकर केंद्रित branch बना सकते हैं, बदलाव के लिए tests जोड़ या अपडेट कर सकते हैं और Pull Request भेज सकते हैं।
4. [योगदान मार्गदर्शिका](CONTRIBUTING.md), [विकास मार्गदर्शिका](docs/DEVELOPMENT.md) और [अनुवाद मार्गदर्शिका](docs/TRANSLATION_GUIDE.md) पढ़ें।

सार्वजनिक Issues में निजी दस्तावेज़, API keys, व्यक्तिगत जानकारी या बिना छाँटे logs न डालें। सुरक्षा कमज़ोरियों की सूचना [SECURITY.md](SECURITY.md) के अनुसार निजी तौर पर दें। परियोजना उपयोगी लगे तो [GitHub पर स्टार](https://github.com/SiriZhao/CleanText-Studio) देकर दूसरों तक पहुँचाएँ।

<!-- topic:developer -->
## डेवलपर जानकारी

डेस्कटॉप क्लाइंट Python 3.12 और PySide6 पर चलता है। Static Web क्लाइंट TypeScript, Vite और browser Web Workers का उपयोग करता है; CI में Node.js 24.14.0 तय है। [विकास](docs/DEVELOPMENT.md), [आर्किटेक्चर](docs/ARCHITECTURE.md), [दस्तावेज़ रूपांतरण](docs/DOCUMENT_CONVERSION.md) और [योगदान](CONTRIBUTING.md) से शुरुआत करें।

Windows पर environment बनाएँ और डेस्कटॉप ऐप चलाएँ:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

Repository root से Web development server शुरू करें:

```sh
cd web
npm ci
npm run dev
```

मुख्य जाँचें हैं `ruff check .`, `mypy src` और `python -m pytest`। `web/` में `npm test`, `npm run build` और `npm run e2e` चलाएँ। CI localization, स्थिर सफ़ाई व्यवहार, conversion regressions, dependency security और समर्थित प्लेटफ़ॉर्म के packages भी जाँचता है। सही प्लेटफ़ॉर्म matrix और thresholds workflow में देखें; स्थानीय परीक्षण दूसरे ऑपरेटिंग सिस्टम का सत्यापन नहीं है।

<!-- topic:license -->
## परियोजना जानकारी

CleanText Studio [MIT लाइसेंस](LICENSE) के तहत वितरित है। परियोजना का इतिहास [CHANGELOG](CHANGELOG.md) में, सुरक्षा रिपोर्ट का तरीका [SECURITY.md](SECURITY.md) में, निर्भरताओं का श्रेय [तृतीय-पक्ष लाइसेंस](THIRD_PARTY_LICENSES.md) और [सूचनाओं](THIRD_PARTY_NOTICES.md) में, और प्रकाशित पैकेज [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) में हैं। अनुरक्षक: SiriZhao। स्पष्ट bug reports, दस्तावेज़ सुधार और localization योगदान का स्वागत है।
