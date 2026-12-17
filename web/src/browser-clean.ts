import { cleanMarkdown, cleanText } from "./conversion";
import { BLOCK_MATH, INLINE_MATH } from "./document-markdown";
import type { CleanOptions } from "./platform";

const FIELD_LABEL = /^(?:填写|输入|点击|打开|进入|选择|上传|等待|确认|保存|提交|复制|粘贴|访问|登录|注册|下载|安装|运行|设置|注意|提示|说明|示例|操作|步骤|Input|Open|Select|Upload|Save|Submit|Example|Step|Entrada|Abrir|Guardar|Ejemplo|Étape|Beispiel|Schritt|入力|開く|保存|例|입력|열기|저장|예|Ввод|Открыть|Сохранить|Пример|إدخال|فتح|حفظ|مثال|इनपुट|खोलें|सहेजें|उदाहरण)\s*[：:]\s*$/i;
const START_PREFIX = /^(?:以下内容|下面内容|我将|根据你的要求|好的|当然|Certainly|Sure|Here is|Por supuesto|Voici|Natürlich|Конечно|بالطبع|もちろん|물론|बिल्कुल)\s*[：:，,!！。]+\s*/i;
const END_PHRASE = /^(?:希望|如果需要|欢迎|感谢阅读|Thanks for reading|Merci de votre lecture|Gracias por leer|Danke fürs Lesen|Спасибо за чтение|شكرا للقراءة|お読みいただきありがとうございます|읽어 주셔서 감사합니다|पढ़ने के लिए धन्यवाद)(?:[：:].*)?[。.!！]?$/i;

export function cleanBrowserText(text: string, options: CleanOptions): string {
  // Use markers unique to this input, then restore in one pass. A user may
  // legitimately paste strings that look exactly like old cleaner tokens.
  let marker = "\uE000";
  let markerIndex = 0;
  while (text.includes(marker)) marker = "\uE000" + (++markerIndex) + "\uE001";
  const literals: string[] = [];
  const clean = options.removeMarkdown ? cleanText : cleanMarkdown;
  let output = clean(text, (token, value) => {
    const math = token.type === INLINE_MATH || token.type === BLOCK_MATH;
    // Stripping a code boundary must not silently turn literals into math,
    // links or table columns when the cleaned text is parsed for export.
    const code = token.type === "code" || token.type === "codespan";
    if (options.removeMarkdown && code && /[$|\\\x60#[\]*_~<>]/.test(token.text)) value = token.raw.trimEnd();
    literals.push(math && !options.preserveMath ? token.text : value);
    return marker + (literals.length - 1) + "\uE002";
  });
  if (options.cleanInstructionalLabels) output = cleanInstructionalScaffolding(output);
  // Joiners and variation selectors can carry meaning outside emoji, e.g.
  // Persian text or Indic script. Remove them only inside emoji sequences.
  if (options.removeEmoji) output = output.replace(/(?:\p{Extended_Pictographic}[\uFE0E\uFE0F]?\p{Emoji_Modifier}?)(?:\u200D\p{Extended_Pictographic}[\uFE0E\uFE0F]?\p{Emoji_Modifier}?)*|\p{Regional_Indicator}/gu, "");
  return output.trim().replace(new RegExp(marker + "(\\d+)\\uE002", "g"), (_, index: string) => literals[Number(index)]);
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
    if (START_PREFIX.test(paragraph)) {
      paragraphs[index] = paragraph.replace(START_PREFIX, "").trim();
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
