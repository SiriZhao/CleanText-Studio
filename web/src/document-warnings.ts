import type { Locale } from "./i18n-catalog";

// Warnings cross the v1 desktop/worker boundary as plain strings. Keep
// identifiers (block, row, column, equation) intact on language changes.
const codes = ["formula", "table", "omml", "html", "link", "image", "import", "htmlTable"] as const;
type WarningCode = typeof codes[number];
type Messages = Record<Locale, readonly [string, string, string, string, string, string, string, string]>;

const messages: Messages = {
  en_US: [
    "No native OMML equivalent. Formula retained as text.", "Inconsistent table width. Rows preserved as text.",
    "Unsupported equation retained as XML code.", "HTML retained as text.", "Link target retained as text.",
    "Image represented by its description.", "Browser import may simplify OMML equations, layout and other Word objects.",
    "Complex table retained as HTML.",
  ],
  zh_CN: [
    "无法转换为 Word 原生公式，已保留公式原文。", "各行列数不一致，已按原文保留。",
    "不支持此公式，已保留 XML 源码。", "已将 HTML 保留为文本。", "已将链接地址保留为文本。",
    "已用图片描述代替图片。", "浏览器导入可能会简化 OMML 公式、版式和其他 Word 对象。", "已将复杂表格保留为 HTML。",
  ],
  zh_TW: [
    "無法轉換為 Word 原生方程式，已保留公式原文。", "各列欄數不一致，已保留原文。",
    "不支援此方程式，已保留 XML 原始碼。", "已將 HTML 保留為文字。", "已將連結位址保留為文字。",
    "已用圖片描述代替圖片。", "瀏覽器匯入可能會簡化 OMML 方程式、版面和其他 Word 物件。", "已將複雜表格保留為 HTML。",
  ],
  ja_JP: [
    "Word 数式に変換できないため、原文を保持しました。", "列数が異なるため、行をテキストで保持しました。",
    "未対応の数式を XML コードで保持しました。", "HTML をテキストで保持しました。", "リンク先をテキストで保持しました。",
    "画像を説明文に置き換えました。", "ブラウザーでの読み込み時に OMML 数式やレイアウトなどが簡略化される場合があります。", "複雑な表を HTML で保持しました。",
  ],
  ko_KR: [
    "Word 수식으로 변환할 수 없어 원문을 유지했습니다.", "열 개수가 달라 행을 텍스트로 유지했습니다.",
    "지원되지 않는 수식을 XML 코드로 유지했습니다.", "HTML을 텍스트로 유지했습니다.", "링크 주소를 텍스트로 유지했습니다.",
    "이미지를 설명으로 대체했습니다.", "브라우저에서 가져오면 OMML 수식, 레이아웃 및 기타 Word 개체가 단순화될 수 있습니다.", "복잡한 표를 HTML로 유지했습니다.",
  ],
  de_DE: [
    "Keine passende Word-Gleichung. Die Formel bleibt als Text erhalten.", "Uneinheitliche Spaltenzahl. Zeilen bleiben als Text erhalten.",
    "Unbekannte Gleichung als XML-Code erhalten.", "HTML als Text erhalten.", "Linkziel als Text erhalten.", "Bild durch Beschreibung ersetzt.",
    "Der Browserimport kann OMML-Gleichungen, Layout und andere Word-Objekte vereinfachen.", "Komplexe Tabelle als HTML erhalten.",
  ],
  es_ES: [
    "No hay una ecuación de Word equivalente. Se conserva el texto original.", "Difiere el número de columnas. Se conservan las filas como texto.",
    "Se conservó la ecuación no admitida como código XML.", "Se conservó el HTML como texto.", "Se conservó el destino del enlace como texto.",
    "Se sustituyó la imagen por su descripción.", "El navegador puede simplificar ecuaciones OMML, diseño y otros objetos de Word al importar.",
    "Se conservó la tabla compleja como HTML.",
  ],
  fr_FR: [
    "Pas d’équation Word équivalente. La formule reste en texte.", "Le nombre de colonnes varie. Les lignes restent en texte.",
    "Équation non prise en charge conservée en code XML.", "HTML conservé en texte.", "Cible du lien conservée en texte.", "Image remplacée par sa description.",
    "Le navigateur peut simplifier les équations OMML, la mise en page et les autres objets Word lors de l’importation.", "Tableau complexe conservé en HTML.",
  ],
  pt_BR: [
    "Sem equação equivalente no Word. A fórmula permanece como texto.", "As linhas têm números diferentes de colunas e foram preservadas como texto.",
    "Equação sem suporte preservada como código XML.", "HTML preservado como texto.", "Destino do link preservado como texto.", "Imagem substituída pela descrição.",
    "A importação no navegador pode simplificar equações OMML, layout e outros objetos do Word.", "Tabela complexa preservada como HTML.",
  ],
  ru_RU: [
    "Нет аналога в Word. Формула сохранена как текст.", "Разное число столбцов. Строки сохранены как текст.",
    "Неподдерживаемая формула сохранена как XML-код.", "HTML сохранён как текст.", "Адрес ссылки сохранён как текст.", "Изображение заменено описанием.",
    "При импорте браузер может упростить формулы OMML, вёрстку и другие объекты Word.", "Сложная таблица сохранена в HTML.",
  ],
  ar: [
    "لا توجد معادلة Word مكافئة. حُفظت الصيغة كنص.", "عدد الأعمدة مختلف. حُفظت الصفوف كنص.",
    "حُفظت المعادلة غير المدعومة كرمز XML.", "حُفظ HTML كنص.", "حُفظ عنوان الرابط كنص.", "استُبدلت الصورة بوصفها.",
    "قد يبسّط المتصفح معادلات OMML والتخطيط وعناصر Word الأخرى عند الاستيراد.", "حُفظ الجدول المعقد بصيغة HTML.",
  ],
  hi_IN: [
    "समान Word समीकरण उपलब्ध नहीं है। सूत्र को टेक्स्ट में रखा गया।", "कॉलम की संख्या अलग है। पंक्तियों को टेक्स्ट में रखा गया।",
    "असमर्थित समीकरण XML कोड में रखा गया।", "HTML टेक्स्ट में रखा गया।", "लिंक का पता टेक्स्ट में रखा गया।", "चित्र की जगह उसका विवरण रखा गया।",
    "ब्राउज़र में आयात से OMML समीकरण, लेआउट और Word के अन्य ऑब्जेक्ट सरल हो सकते हैं।", "जटिल तालिका HTML में रखी गई।",
  ],
};

export function documentWarning(code: WarningCode, location?: string): string {
  return (location ? location + " · " : "") + messages.en_US[codes.indexOf(code)];
}

export function localizeWarning(warning: string, locale: Locale): string {
  const index = messages.en_US.findIndex((text) => warning === text || warning.endsWith(" · " + text));
  return index < 0 ? warning : warning.slice(0, -messages.en_US[index].length) + messages[locale][index];
}
