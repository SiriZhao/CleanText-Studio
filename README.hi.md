<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>कॉपी किया हुआ पाठ साफ़ करें, Markdown को संपादन योग्य Word दस्तावेज़ में बदलें और अपने डिवाइस पर AI के सुझाए बदलाव जाँचें।</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI स्थिति"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="नवीनतम रिलीज़"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="MIT लाइसेंस"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>वेब वर्कस्पेस खोलें</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>डेस्कटॉप संस्करण डाउनलोड करें</strong></a> · <a href="#त्वरित-शुरुआत">त्वरित शुरुआत</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>स्थिर संस्करण डाउनलोड करें · v3.5.0</strong></a> · <a href="docs/README.md">गाइड और उदाहरण</a> · <a href="docs/release/v3.5.1.en.md"><strong>v3.5.1 की झलक</strong></a></p>

<!-- topic:product -->

चैट का जवाब चिपकाएँ या Markdown, TXT या DOCX फ़ाइल खोलें। मूल पाठ और पूर्वावलोकन को साथ रखकर शीर्षक, तालिकाएँ और समीकरण जाँचें। फिर नतीजा कॉपी करें या फ़ाइल में सहेजें। सफ़ाई और रूपांतरण आपके डिवाइस पर ही होते हैं। इनके लिए खाते, API कुंजी या मॉडल की ज़रूरत नहीं है।

![v3.5.0 का पाठ सफ़ाई वर्कस्पेस: मूल पाठ और संरचित दस्तावेज़ पूर्वावलोकन](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## इस पृष्ठ पर

[नया क्या है](#v350-में-नया-क्या-है) · [विभाजक पंक्ति के बिना एक तालिका आज़माएँ](#विभाजक-पंक्ति-के-बिना-एक-तालिका-आज़माएँ) · [मुख्य वर्कस्पेस](#मुख्य-वर्कस्पेस) · [उत्पाद टूर](#उत्पाद-टूर) · [डेस्कटॉप बनाम वेब](#डेस्कटॉप-बनाम-वेब) · [डाउनलोड और इंस्टॉल](#डाउनलोड-और-इंस्टॉल) · [त्वरित शुरुआत](#त्वरित-शुरुआत) · [CLI & MCP](#cli--mcp) · [निजता](#निजता-और-लोकल-फर्स्ट) · [आर्किटेक्चर](#आर्किटेक्चर) · [गुणवत्ता](#गुणवत्ता-और-इंजीनियरिंग) · [सामान्य प्रश्न](#सामान्य-प्रश्न) · [योगदान](#योगदान) · [डेवलपर्स](#डेवलपर्स-के-लिए)

<!-- topic:whats-new -->

**[v3.5.1 की झलक](docs/release/v3.5.1.en.md)** · Word में निर्यात करते समय माप और उसकी इकाई उसी वाक्य में रहेंगे।

## v3.5.0 में नया क्या है

- Rust में लिखा साझा पार्सर समर्थित तालिकाओं की ग़ायब विभाजक पंक्ति फिर से बनाता है और कोड व समीकरणों में खड़ी रेखाओं को सुरक्षित रखता है। Word में निर्यात करते समय जुड़े हुए सेल, लिंक और पाठ की फ़ॉर्मैटिंग अब बेहतर ढंग से बनी रहती है।
- **AI Writing** में एक पैनल पर ध्यान दें या दोनों संस्करण साथ रखकर बदलाव देखें। **Prompt Studio** में काम का विवरण देकर टेम्पलेट चुनें। ज़रूरत पड़ने पर वेरिएबल और समीक्षा के साधन खोलें।
- `cts` से कई फ़ाइलें एक साथ बदलें या `cts-mcp` से स्थानीय क्लाइंट जोड़ें। दोनों में डेस्कटॉप ऐप वाला ही दस्तावेज़ इंजन काम करता है।

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [बदलावों का विवरण](CHANGELOG.md) · [यूज़र गाइड (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## विभाजक पंक्ति के बिना एक तालिका आज़माएँ

फ़ाइल रूपांतरण में [field-notes.md](evaluation/showcase/field-notes.md?plain=1) खोलें और DOCX के रूप में निर्यात करें। इसकी तुलना [Word के नमूना दस्तावेज़](reports/showcase/automation/direct.docx?raw=1) से करें। तालिका में तीन पंक्तियाँ और तीन स्तंभ हैं। कोड `a|b` एक ही सेल में रहता है। तालिका के दोनों समीकरण और नीचे दिया गया योग Word में संपादित किए जा सकते हैं।

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## मुख्य वर्कस्पेस

### पाठ सफ़ाई

तय करें कि Markdown चिह्न, इमोजी, टूटे क्रिया-लेबल, अकेले URL, अनुच्छेद-विराम और गणित-अंश कैसे प्रबंधित हों। मूल और परिणामी पाठ को सादे या संरचित पूर्वावलोकन में तुलना करें, फिर कॉपी करें अथवा TXT, Markdown, DOCX में निर्यात करें। `Ctrl + Enter` से प्रक्रमण चलता है। सफ़ाई नियतात्मक (deterministic) है; किसी AI सेवा की आवश्यकता नहीं।

### फ़ाइल रूपांतरण

दोनों संस्करणों में रूपांतरण की कतार में 100 फ़ाइलें तक जोड़ सकते हैं। फ़ाइल बदलने पर हर फ़ाइल का मसौदा बना रहता है। Markdown, TXT और DOCX के बीच रूपांतरण के बाद पूर्वावलोकन और चेतावनियाँ जाँचें। पुरानी `.doc` फ़ाइलों के लिए डेस्कटॉप ऐप और स्थानीय LibreOffice चाहिए। [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### AI लेखन (AI Writing)

- **उपकरण-समूह:** शुद्धि, संस्कार, संक्षेप, विस्तार, शैली-परिवर्तन, अनुवाद, भाषा-सुधार और स्वनिर्धारित निर्देश; उन्नत नियंत्रण हर उपकरण के लिए तीव्रता, पाठक-वर्ग, लक्ष्य, लंबाई और आउटपुट-रचना तय करते हैं।
- **सुरक्षाएँ:** शीर्षक, सूची, Markdown, तालिका और नाम fix किए जा सकते हैं ताकि पुनर्लेखन उन्हें चपटा न करे।
- **चयन-प्रधान:** *प्रक्रिया चयनित पाठ* चालू करने पर केवल हाइलाइट किया भाग भेजता है; अनुरोध-पूर्वावलोकन पुष्टि से पहले प्रदाता, मॉडल और आकार दिखाता है।
- **ओवरराइट नहीं, समीक्षा:** परिणाम अलग Result पैनल में आते हैं — Compare और Diff दृश्य; बदलाव स्वीकार/अस्वीकार करें, स्रोत पर लागू करें या निर्यात करें।
- **स्थायी अवस्था:** वर्कस्पेस बदलने पर ड्राफ़्ट बचे रहते हैं; फ़ोकस मोड और साझा पतला सेपरेटर लंबे सत्रों को पठनीय रखते हैं।
- **वेब बनाम डेस्कटॉप:** संपादन, व्यवस्था और निर्यात ब्राउज़र में चलते हैं; मॉडल सेटअप व अनुमान डेस्कटॉप-विशेष हैं।

### प्रॉम्प्ट स्टूडियो (Prompt Studio)

- **संपत्ति-पुस्तकालय:** प्रॉम्प्ट, टेम्पलेट, प्रोजेक्ट, प्रोफ़ाइल, नीति, परीक्षण और वर्कफ़्लो — खोज, पसंदीदा, क्रम, आयात और संपत्ति-पैकेट निर्यात के साथ।
- **संरचित निर्माण:** एक लक्ष्य से आरंभ करें; त्वरित-बिल्डर Objective, Workflow, Requirements और Acceptance Criteria अनुभाग रख देता है; 13 वेरिएबल-प्रकार असेंबली में प्लेसहोल्डर भरते हैं।
- **नौ श्रेणियों के 90 टेम्पलेट:** कोडिंग (फ़ीचर लागू, बग सुधार, आर्किटेक्चर समीक्षा, रिफ़ैक्टर, परीक्षण, कोड-समीक्षा), शोध (साहित्य-समीक्षा, थिसिस, रिविज़र-उत्तर, पद्धति-समीक्षा), मल्टी-एजेंट डेलिगेशन, Codex/Claude Code शैली के डेवलपर कार्य, छवि-जनरेशन, टोकन-अनुकूलन, सामान्य असिस्टेंट और स्वनिर्मित। टेम्पलेट बाहरी कोडिंग-एजेंट के लिए निर्देश तैयार करते हैं; ऐप Codex, Claude Code या किसी एजेंट को न बुलाता है, न नियंत्रित करता है, न उसका आधिकारिक एकीकरण है।
- **संलग्नक व संदर्भ:** टेक्स्ट/फ़ाइल पंक्ति-श्रेणी व सारांश सहित लगाएँ, प्रोजेक्ट-संदर्भ जोड़ें — मॉडल तक क्या जाएगा यह सटीक नियंत्रित करें।
- **टोकन बजट:** डिफ़ॉल्ट 8192; असेंबली-समय अनुमान, अनुभागवार विवरण, सीमा पार पर क्रमिक चेतावनियाँ।
- **गुणवत्ता-द्वार:** स्थिर समीक्षा मुद्दे दिखाकर एक-क्लिक सुधार लगाती है; एसरशन (`contains:`, `json`, `maxLength:`), परीक्षण-इनपुट, temperature और दूसरे-मॉडल तुलना असेंबली परखते हैं।
- **संस्करण व पुन:उपयोग:** पुनरावलोकन-इतिहास field-level diff व restore के साथ; प्रोफ़ाइल, नीति और वर्कफ़्लो-नोड टीम-परंपराओं को संपत्ति बनाते हैं।
- **नियतात्मक असेंबली सर्वत्र:** रचना, निर्यात व एसरशन वेब व डेस्कटॉप दोनों में; दूसरा-मॉडल तुलना व लाइव अनुमान डेस्कटॉप माँगते हैं।

### सेटिंग्स व मॉडल प्रबंधन

- **रूप:** सिस्टम/लाइट/डार्क थीम, बारह इंटरफ़ेस भाषाएँ (अरबी RTL लेआउट सहित)।
- **AI व मॉडल (डेस्कटॉप):** डेस्कटॉप पर Qwen3.5-2B या Qwen3.5-4B (GGUF) और llama.cpp रनटाइम अलग-अलग डाउनलोड करें। मॉडल CPU पर भी चलते हैं। सेटिंग्स में आपके हार्डवेयर के लिए उपयुक्त मॉडल का सुझाव मिलता है।
- **प्रदाता (डेस्कटॉप):** OpenAI, DeepSeek, Anthropic, Gemini या OpenAI-संगत BYOK सेटअप; कुंजियाँ OS क्रेडेंशियल स्टोर में।
- AI की नेटवर्क सेटिंग मॉडल और रनटाइम के डाउनलोड और क्लाउड अनुरोधों को नियंत्रित करती है। अपडेट की जाँच के लिए अलग सेटिंग है।
- **स्टोरेज:** वर्कस्पेस बैकअप निर्यात/आयात, कैश खाली करना।
- **परिचय व अपडेट:** संस्करण, रिलीज़ नोट, चैनल (stable/beta), मैन्युअल जाँच।

<!-- topic:showcase -->

## उत्पाद टूर

ये वेब संस्करण के अंग्रेज़ी इंटरफ़ेस के स्क्रीनशॉट हैं। डेस्कटॉप ऐप में भी यही इंटरफ़ेस है।

| AI लेखन | प्रॉम्प्ट स्टूडियो |
| --- | --- |
| ![शुद्धि, संस्कार, संक्षेप, विस्तार व पुनर्लेखन उपजों वाला AI Writing वर्कस्पेस](assets/screenshots/current/v3-ai-writing.png) | ![Prompt Studio में कार्य, अनुभाग और सहेजा गया संस्करण](assets/screenshots/current/v3-prompt-studio.png) |

| AI Writing में एक अनुच्छेद की समीक्षा करें | पाठ सफ़ाई, डार्क थीम |
| --- | --- |
| ![AI Writing में शब्दों के स्तर पर बदलाव देखना और चुनना](assets/screenshots/current/v3-ai-writing-dark.png) | ![डार्क थीम में पाठ सफ़ाई वर्कस्पेस](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>और दृश्य: रूपांतरण, सेटिंग्स, मोबाइल, RTL</summary>

![मूल फ़ाइल व दस्तावेज़-पूर्वावलोकन वाला फ़ाइल रूपांतरण वर्कस्पेस](assets/screenshots/current/v3-conversion.png)

![रूप व भाषा विकल्पों वाली सेटिंग्स](assets/screenshots/current/v3-settings.png)

![वेब सेटिंग्स में मॉडल चलाने के लिए डेस्कटॉप ऐप की ज़रूरत का संदेश](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![फ़ोन वियूपोर्ट में वेब वर्कस्पेस](assets/screenshots/current/v3-mobile.png)

![फ़ोन वियूपोर्ट में अरबी RTL इंटरफ़ेस](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## डेस्कटॉप बनाम वेब

| क्षमता | डेस्कटॉप | वेब |
| --- | --- | --- |
| नियम-नियंत्रण व पूर्वावलोकन सहित पाठ सफ़ाई | हाँ | हाँ |
| Markdown, TXT, DOCX इन व आउट | हाँ | हाँ |
| पुरानी बाइनरी `.doc` | हाँ, स्थानीय LibreOffice पर | नहीं |
| कई फ़ाइलें | फ़ाइल कतार (100) | फ़ाइल कतार (100) |
| प्रति-फ़ाइल आकार-सीमा | 20 MiB | 20 MiB |
| Word तालिकाएँ व मर्ज-सेल | मूल तालिकाएँ व समर्थित मर्ज | आयातित संरचनाएँ सामान्यीकृत हो सकती हैं |
| Word समीकरण | समर्थित OMML निर्यात में संपादन-योग्य रहते हैं | 3.5 में चुनिंदा OMML समीकरण, अन्य के लिए पाठ और चेतावनी |
| AI Writing संपादन, ड्राफ़्ट, Diff समीक्षा, निर्यात | हाँ | हाँ |
| AI Writing मॉडल-रन | हाँ, आपके मॉडल/प्रदाता से | नहीं |
| Prompt Studio रचना व नियतात्मक असेंबली | हाँ | हाँ |
| दूसरे मॉडल से परीक्षण, लाइव अनुमान | हाँ | नहीं |
| स्थानीय मॉडल डाउनलोड व प्रबंधन | हाँ | नहीं |
| क्लाउड प्रदाता (BYOK) सेटअप | हाँ | नहीं |
| वर्कस्पेस डेटा | ऐप का स्थानीय स्टोरेज; पुनःइंस्टॉल से सुरक्षित (सत्यापित) | इस डिवाइस के ब्राउज़र का स्टोरेज |
| क्लिपबोर्ड व मूल फ़ाइल-संवाद | हाँ | ब्राउज़र अनुमतियाँ लागू |
| अपडेट-जाँच व चैनल | GitHub Releases · stable / beta | `version.json` |
| भाषाएँ व थीम | 12; लाइट, डार्क, सिस्टम | 12; लाइट, डार्क, सिस्टम |

ब्राउज़र हर फ़ाइल को डिवाइस पर ही संसाधित करता है। हर फ़ाइल की सीमा 20 MiB है। आप मसौदे संपादित कर सकते हैं, बदलावों की तुलना कर सकते हैं और प्रॉम्प्ट बना सकते हैं। स्थानीय मॉडल चलाने या पुष्टि के बाद अपने प्रदाता को अनुरोध भेजने के लिए डेस्कटॉप ऐप इस्तेमाल करें।

<!-- topic:download -->

## डाउनलोड और इंस्टॉल

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [नवीनतम रिलीज़](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| मंच | रिलीज़ संपत्ति | इंस्टॉल विधि |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | Setup चलाएँ; प्रति-उपयोगिता या सभी-उपयोगकर्ता चुनें; Windows सेटिंग्स से अनइंस्टॉल |
| macOS Apple Silicon (arm64) | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | DMG खोलकर ऐप Applications में खिसकाएँ; हटाने के लिए delete |
| Linux x86_64 (Ubuntu 24.04) | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`; पैकेज मैनेजर से हटाएँ |
| ऑफ़लाइन Web आर्काइव | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | ZIP खोलें और स्थानीय HTTP सर्वर पर `/CleanText-Studio/` पथ से फ़ाइलें उपलब्ध कराएँ। |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Windows पैकेज अन-साइन्ड हैं; macOS पैकेज ad-hoc साइन्ड है और notarize नहीं — सिस्टम चेतावनी दिखा सकता है। जाँचें कि डाउनलोड आधिकारिक रिलीज़ पृष्ठ से है, और चेकसम सत्यापित करें; सिस्टम-सुरक्षा बंद न करें। पहली बार चलाते समय नेटवर्क तभी दें जब मॉडल डाउनलोड या क्लाउड प्रदाता का इरादा हो।

इसी रिलीज़ की [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) से अखंडता जाँचें। Windows PowerShell उदाहरण:

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

hash प्रकाशित चेकसम से मिलान की पुष्टि करता है; यह कोड-हस्ताक्षर नहीं है। [रिलीज़ व बिल्ड मार्गदर्शिका](docs/RELEASE.md) देखें।

<!-- topic:getting-started -->

## त्वरित शुरुआत

### ब्राउज़र में आज़माएँ

1. [CleanText Studio का वेब वर्कस्पेस](https://sirizhao.github.io/CleanText-Studio/) खोलें। न खाता, न API कुंजी।
2. साइडबार में **पाठ सफ़ाई** या **फ़ाइल रूपांतरण** चुनें।
3. पाठ चिपकाएँ, या 20 MiB तक Markdown, TXT, DOCX फ़ाइल खोलें।
4. **साफ़ करें** या **दस्तावेज़ बदलें** दबाएँ, पूर्वावलोकन व निदान देखें, फिर कॉपी या डाउनलोड करें।

मोटे नाम ऐप की वास्तविक लेबल हैं; ऐप बारह भाषाएँ देता है।

### AI टूल से कॉपी किया पाठ साफ़ करें

**पाठ सफ़ाई** खोलें, ड्राफ़्ट चिपकाएँ, स्रोत के अनुसार नियम चुनें और सफ़ाई चलाएँ। पूर्वावलोकन में शीर्षक, सूचियाँ, URL और समीकरण जाँचें, फिर कॉपी/निर्यात करें। निर्यात जाँचने तक मूल संरक्षित रखें।

### Markdown को संपादन-योग्य Word फ़ाइल बनाएँ

**फ़ाइल रूपांतरण** में `.md` जोड़ें, लक्ष्य DOCX चुनें, संरचना-प्रीसेट लगाएँ और रूपांतरण चलाएँ। सारांश व चेतावनियाँ देखें, निर्यात करें और Word में खोलें; तालिका या समीकरण सरल किए गए हों तो निदान बताएगा।

### AI Writing में एक अनुच्छेद की समीक्षा करें

चुना हुआ अनुच्छेद AI Writing में भेजें। ब्राउज़र में मूल की प्रति बनाकर उसे संपादित करें। डेस्कटॉप पर आप मॉडल से प्रूफ़रीडिंग भी करा सकते हैं। अंतर देखकर तय करें कि कौन से बदलाव मूल पाठ पर लागू करने हैं।

### Prompt Studio में प्रॉम्प्ट बनाएँ

काम का विवरण दें, टेम्पलेट चुनें और प्रॉम्प्ट बनाएँ। पूरा प्रॉम्प्ट देखकर स्थिर जाँच चलाएँ। `Ctrl+S` या `⌘S` से संस्करण सहेजें। बाद में इतिहास में उसकी तुलना कर सकते हैं या उसे वापस ला सकते हैं।

### एजेंट वर्कफ़्लो संदर्भ तैयार करें

फ़ाइल रूपांतरण में **AI एजेंट के लिए Markdown** (Agent-ready) प्रीसेट इस्तेमाल करें: क्रमांकित चरण दोबारा व्यवस्थित होंगे, पर कोड-फ़ेंस, पथ और निर्देश बचे रहेंगे — परिणाम सीधे अपने कोडिंग एजेंट में चिपकाएँ। यह प्रीसेट नियतात्मक है; कोई एजेंट न बुलाता है, न नियंत्रित।

### मॉडल सेट करें (डेस्कटॉप)

**सेटिंग्स व परिचय ← AI व मॉडल** से स्थानीय Qwen3.5 मॉडल डाउनलोड करें (हार्डवेयर-अनुकूल सिफ़ारिश सहित), या **प्रदाता** में अपना OpenAI, DeepSeek, Anthropic, Gemini या OpenAI-संगत कुंजी जोड़ें। नेटवर्क स्विच दोनों पर लगता है।

### CLI & MCP

Python 3.12 के वर्चुअल एनवायरमेंट में अपने प्लेटफ़ॉर्म का wheel पैकेज इंस्टॉल करें। स्थानीय सर्वर के लिए `mcp` विकल्प जोड़ें। डेस्कटॉप इंस्टॉलर इन कमांड को PATH में नहीं जोड़ता। रिपॉज़िटरी के मूल फ़ोल्डर से उदाहरण चलाएँ और आउटपुट के लिए नया फ़ाइल नाम दें।

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## किनके लिए उपयोगी

| अगर आप… | आम कार्य | उपयोगी अगला कदम |
| --- | --- | --- |
| दस्तावेज़-उपकरणों के नए हैं | कॉपी-जनित बिगड़ी लाइनें हटाएँ | चिपकाएँ, पूर्वावलोकन देखें, जाँचा परिणाम कॉपी करें |
| विद्यार्थी हैं | कक्षा-नोट व सामग्री व्यवस्थित करें | शीर्षक-सूचियाँ सुरक्षित रख संपादन-योग्य DOCX निकालें |
| शोधकर्ता हैं | समर्थित समीकरण/तालिकाएँ Word में लाएँ | डेस्कटॉप पर रूपांतरित कर समीकरण-तालिका निदान देखें |
| दफ़्तर में काम करते हैं | मीटिंग-नोट व रिपोर्ट सुधारें | TXT, Markdown या DOCX खोलें, संरचना जाँचकर निर्यात |
| लेखन/प्रकाशन करते हैं | मसौदे आम फ़ॉर्मैटों में ढोने | साझा करने से पहले दस्तावेज़-पूर्वावलोकन से तुलना |
| AI से संपादन करते हैं | अनुच्छेद सुरक्षित शुद्ध/पुनर्लेखित | Diff देखकर बदलाव चयनात्मक स्वीकार |
| प्रॉम्प्ट-इंजीनियर हैं | दोबारा-प्रयोज्य कार्य-प्रॉम्प्ट बनाते-परखते | भेजने से पूर्व स्थिर समीक्षा व एसरशन चलाएँ |
| कोडिंग-एजेंट चलाते हैं | कार्य-निर्देश व प्रोजेक्ट-संदर्भ तैयार | Agent-ready Markdown निर्यात, कोड-पथ जाँचें |
| सॉफ़्टवेयर बनाते हैं | स्पेसिफ़िकेशन व रेपो-नोट संवारें | शीर्षक, लिंक, सूची, कोड-ब्लॉक पठनीय रखें |
| स्थानीय मॉडल चलाते हैं | पाठ बाहर भेजे बिना शुद्धि | मॉडल और रनटाइम डाउनलोड करने के बाद Qwen3.5 ऑफ़लाइन चलाएँ |

<!-- topic:conversion -->

## फ़ॉर्मैट मैट्रिक्स

हर समर्थित स्रोत, दर्शाए क्लाइंट पर सूचित लक्ष्यों में बदलता है। बाइनरी `.doc` पुराना Word फ़ॉर्मैट है; DOCX का दूसरा नाम नहीं।

| स्रोत | डेस्कटॉप लक्ष्य | वेब लक्ष्य | टिप्पणी |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | संरचित पूर्वावलोकन व निर्यात हेतु पार्स |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | संरचना-पहचान विषय व प्रीसेट पर निर्भर |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | ब्राउज़र-आयात Word-वस्तुएँ सरल कर सकता है |
| बाइनरी `.doc` | स्थानीय LibreOffice से Markdown, TXT, DOCX | असमर्थित | अलग से लोकल LibreOffice इंस्टॉल चाहिए |

डेस्कटॉप रूपांतरण संरचित दस्तावेज़-वृक्ष उपयोग करता है। यह मूल तालिकाएँ, समर्थित मर्ज और पहचाने समीकरण संरक्षित कर सकता है; कुछ header/footer, टेक्स्ट-बॉक्स, टिप्पणियाँ, फ़ील्ड, footnotes, चित्र, जटिल तालिका-लेआउट या असमर्थित समीकरण round-trip में न बच सकते। कोई फ़ॉर्मैट-जोड़ा pixel-समान रूपांतरण की गारंटी नहीं देता।

<!-- topic:examples -->

## व्यावहारिक उदाहरण

नियतात्मक Agent-ready प्रीसेट पहचाने गए क्रमांकित चरणों को अर्थ बिगड़े बिना पुनर्व्यवस्थित करता है:

```text
1. परियोजना लक्ष्य
पाठक-वर्ग और दायरा लिखें।
2. प्रतिबंध
स्रोत फ़ाइलें अपरिवर्तित रखें।
```

```markdown
# परियोजना लक्ष्य
पाठक-वर्ग और दायरा लिखें।
## प्रतिबंध
स्रोत फ़ाइलें अपरिवर्तित रखें।
```

Prompt Studio में *बग सुधारें* टेम्पलेट आपके वेरिएबल से Objective, Workflow, Requirements और Acceptance Criteria असेंबल करता है, चुना कोड-रेंज जोड़ता है, बजट के विरुद्ध टोकन-अनुमान रिपोर्ट करता है, और भेजने से पूर्व `contains:पुनरुत्पादन चरण` जैसे एसरशन चलाता है।

<!-- topic:privacy -->

## निजता और लोकल-फर्स्ट

- **डिफ़ॉल्ट डिवाइस पर:** सफ़ाई, संरचित पूर्वावलोकन, रूपांतरण, नियतात्मक प्रॉम्प्ट-असेंबली, स्थिर समीक्षा और निर्यात — न खाता, न कुंजी, न नेटवर्क।
- **ब्राउज़र फ़ाइल को ब्राउज़र में रखता है:** वेब worker चुनी फ़ाइल स्थानीय रूप से प्रबंधित करता है; वर्कफ़्लो सामग्री अपलोड नहीं करता। होस्टेड पृष्ठ खुलना फिर भी अपने होस्ट से संवाद करता है।
- क्लाउड अनुरोध की पुष्टि करने से पहले प्रदाता, मॉडल और चुना हुआ पाठ जाँचें। प्रॉम्प्ट में संलग्न फ़ाइलों से चुने गए अंश भी शामिल हो सकते हैं।
- **कुंजियाँ OS में:** API कुंजियाँ समर्थन पर OS क्रेडेंशियल स्टोर जाती हैं, अन्यथा वर्तमान सत्र तक; सेटिंग JSON में कभी नहीं।
- **क्लाउड प्रदाता क्या सहेजता है** उसकी शर्तें व नीतियाँ तय करती हैं; संवेदनशील-विषय स्कैन best-effort है — भेजने से पहले स्वयं जाँचें।
- **स्थानीय मॉडल** अनुमान आपके मशीन पर चलाते हैं; weights अलग डाउनलोड, pinned SHA-256 सत्यापित, और स्व- Apache-2.0 शर्तों में।
- **डेटा लोकल:** डेस्कटॉप वर्कस्पेस डेटा ऐप-स्टोरेज में (पुनःइंस्टॉल-पersistence सत्यापित), वेब डेटा उसी ब्राउज़र के स्टोरेज में। कोई टेलीमेट्री नहीं, कोई CleanText Studio खाता नहीं।

पढ़ें: [निजता](docs/PRIVACY.md), [AI डेटा-प्रबंधन](docs/AI_PRIVACY.md), [API सेटअप](docs/API_CONFIGURATION.md)।

<!-- topic:architecture -->

## आर्किटेक्चर

नीचे दिए गए आरेख और परीक्षण परिणाम [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0) के हैं।

दोनों संस्करणों का इंटरफ़ेस React और TypeScript से बना है। Tauri 2 और Python इंजन के बीच JSON Lines से डेटा आता-जाता है। ब्राउज़र के Web Workers में Rust का तालिका पार्सर WebAssembly के रूप में चलता है। CLI और MCP सर्वर इसी की नेटिव लाइब्रेरी इस्तेमाल करते हैं। [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[React वर्कस्पेस UI<br/>TypeScript + Vite] --> SHELL{रनटाइम शेल}
    SHELL -->|डेस्कटॉप| TAURI[Tauri 2 Rust होस्ट]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 साइडकार<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|वेब| WORKERS[Web Worker<br/>ब्राउज़र-अंदर सफ़ाई व रूपांतरण]
    SIDECAR --> MODELS[llama.cpp स्थानीय मॉडल<br/>GGUF + pinned SHA-256]
    SIDECAR --> CLOUD[BYOK प्रदाता<br/>OpenAI · DeepSeek · Anthropic · Gemini · संगत]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 React UI, TypeScript workers, स्थानीयकरण
web/src-tauri/           Rust/Tauri 2 डेस्कटॉप होस्ट
web/src-tauri/python/    Python साइडकार से JSON Lines सेतु
src/cleantext_studio/    Python इंजन: cleaners, document, math, intelligence, llm
engine/                  Rust · cts-structure · WASM
evaluation/              Prompt Studio नियतात्मक केस
```

विरासती PySide6 डेस्कटॉप (`python -m cleantext_studio.main`) v2.x का ऐतिहासिक ऐप है, मुख्य regression कवरेज हेतु सुरक्षित; यह जारी v3.5.0 डेस्कटॉप का प्रवेश-बिंदु नहीं है।

<!-- topic:quality -->

## गुणवत्ता और इंजीनियरिंग

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Prompt Studio नियतात्मक मूल्यांकन: 152/152 (`evaluation/intelligence_cases.json`)। यह नियम-व्यवहार मापता है, वास्तविक-मॉडल आउटपुट-गुणवत्ता नहीं।
- बारह अनुवाद-कैटलॉग, 929 कुंजियाँ; UI-भाषा सुसंगति, user-visible-string ऑडिट, frozen-cleaning regression और dependency-security CI में।
- रिलीज़ पेज पर Windows, macOS और Linux की इंस्टॉलेशन जाँच रिपोर्ट, हर प्लेटफ़ॉर्म का बिल्ड विवरण, SHA-256 चेकसम और वेब संस्करण के सॉफ़्टवेयर घटकों की सूची मिलती है।

<!-- topic:faq -->

## सामान्य प्रश्न

**क्या मॉडल या API कुंजी अनिवार्य है?**

नहीं। सफ़ाई, रूपांतरण, पूर्वावलोकन और निर्यात स्थानीय व नियतात्मक हैं; केवल AI अनुमान को स्थानीय मॉडल या आपकी क्लाउड कुंजी चाहिए।

**क्या वेब संस्करण दस्तावेज़ अपलोड करता है?**

सामग्री अपलोड नहीं होती; प्रक्रमण ब्राउज़र worker में चलता है। पर GitHub Pages से पृष्ठ खुलना उस होस्ट से संवाद करता है; पूर्णतः ऑफ़लाइन के लिए डेस्कटॉप या डाउनलोड Web आर्काइव लें।

**क्या वेब व डेस्कटॉप रूपांतरण एक जैसे हैं?**

दोनों संस्करण समर्थित समीकरणों को Word में संपादन योग्य रूप में निर्यात करते हैं। वेब संस्करण OMML के कुछ रूपों का समर्थन करता है और बाक़ी को चेतावनी के साथ पाठ के रूप में रखता है। जटिल दस्तावेज़ डेस्कटॉप ऐप में जाँचें।

**निर्यात Word फ़ाइल अपेक्षा से अलग क्यों?**

Word में ऐसे लेआउट/वस्तुएँ हो सकती हैं जो Markdown या कन्वर्टर अभिव्यक्त नहीं कर पाते। निदान व [फ़ॉर्मैट नोट](docs/DOCUMENT_CONVERSION.md) देखें, फिर DOCX संपादक में जाँचें।

**सिस्टम इंस्टॉलर पर चेतावनी क्यों?**

Windows पैकेज अन-साइन्ड हैं, macOS पैकेज ad-hoc साइन्ड व बिना notarize। आधिकारिक रिलीज़ से डाउनलोड सुनिश्चित करें, चेकसम जाँचें, सुरक्षा-संरक्षण बंद न करें।

**भाषा, थीम और अपडेट कैसे बदलूँ?**

**सेटिंग्स व परिचय** में थीम (सिस्टम/लाइट/डार्क) व बारह भाषाएँ हैं; डेस्कटॉप अपडेट stable/beta चैनल पर मंच-संगत संपत्ति व चेकसम सहित जाँचता है।

<!-- topic:contribute -->

## योगदान

कोड लिखना ज़रूरी नहीं। कोई वर्कफ़्लो आज़माएँ, वास्तविक उपयोग-कथा साझा करें, पुनरुत्पादनीय समस्या रिपोर्ट करें, या अस्वाभाविक अनुवाद बताएँ — दस्तावेज़ व स्थानीयकरण भी योगदान हैं।

1. मौजूदा [issues](https://github.com/SiriZhao/CleanText-Studio/issues) व pull requests देखें; बड़े बदलाव पहले चर्चा करें।
2. bug रिपोर्ट में ऐप-संस्करण, OS, पुनरुत्पादन-चरण और अपेक्षित/वास्तविक परिणाम [bug report](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml) में दें।
3. अनुवाद-सुधार [अनुवाद गाइड](docs/TRANSLATION_GUIDE.md) व [शब्दकोश](docs/TRANSLATION_GLOSSARY.md) का पालन करें; उत्पाद-नाम, फ़ॉर्मैट, कमांड व URLs अपरिवर्तित रखें।
4. दस्तावेज़ों, अनुवादों और उदाहरणों में सुधार के लिए [योगदान गाइड](CONTRIBUTING.md) देखें।

सार्वजनिक issues में निजी दस्तावेज़, API कुंजी, व्यक्तिगत सूचना या unredacted logs न लगाएँ। सुरक्षा-दुर्बलताएँ [SECURITY.md](SECURITY.md) से निजी रिपोर्ट करें। [GitHub स्टार](https://github.com/SiriZhao/CleanText-Studio) दूसरों को खोजने में मदद करता है।

<!-- topic:developer -->

## डेवलपर्स के लिए

> नीचे दिए गए बिल्ड कमांड [v3.5.0 के सोर्स कोड](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0) में चलाएँ। इस ब्रांच में डाउनलोड लिंक, गाइड और उदाहरण हैं। आगे का विकास अलग रिपॉज़िटरी में होता है। MIT लाइसेंस के तहत मिले अधिकार बरकरार हैं। [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

जारी डेस्कटॉप ऐप Tauri 2 (Rust) है, जो React/TypeScript वर्कस्पेस होस्ट करता है और JSON Lines पर Python 3.12 साइडकार चलाता है। CI Node.js 24.14.0 व Rust stable pinned हैं।

Web development, `web/` से:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite dev server, web mode
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desktop development, पहले repo root, फिर `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # आपके OS के लिए native build
npm run tauri:dev                    # डेस्कटॉप ऐप चलाएँ
npm run tauri:build                  # इंस्टॉलर पैकेज
```

Windows desktop builds को WebView2 व MSVC चाहिए; installer हेतु Inno Setup। मुख्य जाँचें `ruff check .`, `mypy src`, `python -m pytest`; CI में localization, frozen-cleanup, conversion-regression, dependency-security व platform-packaging गेट अतिरिक्त। विरासती PySide6 ऐप (`python -m cleantext_studio.main`) core regression हेतु उपलब्ध है — v3.5.0 उत्पाद-प्रवेश नहीं।

<!-- topic:limitations -->

## ज्ञात सीमाएँ

- संरचना-जागरूक रूपांतरण lossless या pixel-समान round-trip की गारंटी नहीं देता; निदान देखें और महत्वपूर्ण निर्यात लक्ष्य-ऐप में खोलें।
- डेस्कटॉप `.doc` रूपांतरण को लोकल LibreOffice इंस्टॉल चाहिए।
- केवल समर्थित समीकरण editable Word समीकरण बनते हैं; विकृत/असमर्थित expressions समीक्षा माँगते हैं।
- क्लाउड-अनुरोध आपके प्रदाता की उपलब्धता, शर्तों व शुल्क पर निर्भर।
- Windows पैकेज अन-साइन्ड; macOS पैकेज ad-hoc साइन्ड, बिना notarize।
- Prompt Studio का नियतात्मक मूल्यांकन rule-व्यवहार मापता है, real-model output गुणवत्ता नहीं।

<!-- topic:license -->

## परियोजना सूचना

CleanText Studio [MIT License](LICENSE) के अंतर्गत वितरित। इतिहास [changelog](CHANGELOG.md) में, दुर्बलता-रिपोर्ट [SECURITY.md](SECURITY.md) से, निर्भरता-स्वीकृतियाँ [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) व [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) में, और जारी builds [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) पर। Model weights Apache-2.0 में, अलग डाउनलोड। Maintainer: SiriZhao। केंद्रित bug reports, documentation और localization योगदान का स्वागत।
