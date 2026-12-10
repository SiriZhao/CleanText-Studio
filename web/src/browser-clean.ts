import { cleanMarkdown, cleanText } from "./conversion";
import type { CleanOptions } from "./platform";

const FIELD_LABEL = /^(?:填写|输入|点击|打开|进入|选择|上传|等待|确认|保存|提交|复制|粘贴|访问|登录|注册|下载|安装|运行|设置|注意|提示|说明|示例|操作|步骤|Input|Open|Select|Upload|Save|Submit|Example|Step|Entrada|Abrir|Guardar|Ejemplo|Étape|Beispiel|Schritt|入力|開く|保存|例|입력|열기|저장|예|Ввод|Открыть|Сохранить|Пример|إدخال|فتح|حفظ|مثال|इनपुट|खोलें|सहेजें|उदाहरण)\s*[：:]\s*$/i;
const START_PREFIX = /^(?:以下内容|下面内容|我将|根据你的要求|好的|当然|Certainly|Sure|Here is|Por supuesto|Voici|Natürlich|Конечно|بالطبع|もちろん|물론|बिल्कुल)\s*[：:，,!！。]+\s*/i;
const END_PHRASE = /^(?:希望|如果需要|欢迎|感谢阅读|Thanks for reading|Merci de votre lecture|Gracias por leer|Danke fürs Lesen|Спасибо за чтение|شكرا للقراءة|お読みいただきありがとうございます|읽어 주셔서 감사합니다|पढ़ने के लिए धन्यवाद)(?:[：:].*)?[。.!！]?$/i;

export function cleanBrowserText(text: string, options: CleanOptions): string {
  const math = options.preserveMath ? protectMath(text) : undefined;
  const source = math?.text ?? text;
  let output = options.removeMarkdown ? cleanText(source) : cleanMarkdown(source);
  if (options.cleanInstructionalLabels) output = cleanInstructionalScaffolding(output);
  if (options.removeEmoji) output = output.replace(/[\p{Extended_Pictographic}\p{Regional_Indicator}\uFE0E\uFE0F\u200D]/gu, "");
  if (!options.preserveMath) output = removeMathDelimiters(output);
  return (math ? restoreMath(output, math.formulas) : output).trim();
}

function removeMathDelimiters(text: string): string {
  return text
    .replace(/\$\$([\s\S]+?)\$\$/g, "$1")
    .replace(/\$((?:\\.|[^$\\])+?)\$/g, "$1")
    .replace(/\\\[([\s\S]+?)\\\]/g, "$1")
    .replace(/\\\(([\s\S]+?)\\\)/g, "$1");
}

interface ProtectedMath {
  text: string;
  formulas: string[];
}

function protectMath(text: string): ProtectedMath {
  const formulas: string[] = [];
  const protectedText = text.replace(/\$\$[\s\S]+?\$\$|\$(?:\\.|[^$\\])+\$|\\\[[\s\S]+?\\\]|\\\([\s\S]+?\\\)/g, (formula) => {
    const token = `CLEANTEXTMATHTOKEN${formulas.length}END`;
    formulas.push(formula);
    return token;
  });
  return { text: protectedText, formulas };
}

function restoreMath(text: string, formulas: string[]): string {
  return text.replace(/CLEANTEXTMATHTOKEN(\d+)END/g, (_token, index: string) => formulas[Number(index)] ?? "");
}

function cleanInstructionalScaffolding(text: string): string {
  const paragraphs = text.split(/\n\s*\n/);
  const meaningful = paragraphs.flatMap((paragraph, index) => paragraph.trim() ? [index] : []);

  meaningful.forEach((index, offset) => {
    const paragraph = paragraphs[index].trim();
    const next = paragraphs[meaningful[offset + 1]]?.trim() ?? "";
    if (FIELD_LABEL.test(paragraph) && next && (Array.from(next).length < 20 || /^https?:\/\//i.test(next))) {
      paragraphs[index] = "";
    }
  });

  const remaining = paragraphs.flatMap((paragraph, index) => paragraph.trim() ? [index] : []);
  for (const index of remaining.slice(0, 3)) {
    const paragraph = paragraphs[index];
    const cleaned = paragraph.replace(START_PREFIX, "").trim();
    if (cleaned !== paragraph) {
      paragraphs[index] = cleaned;
      break;
    }
  }

  const finalParagraphs = paragraphs.flatMap((paragraph, index) => paragraph.trim() ? [index] : []);
  for (const index of finalParagraphs.slice(-3).reverse()) {
    if (END_PHRASE.test(paragraphs[index].trim())) {
      paragraphs[index] = "";
      break;
    }
  }

  return paragraphs.join("\n\n").replace(/\n{3,}/g, "\n\n").trim();
}
