import type { Locale } from "../i18n-catalog";

const copy: Record<Locale, readonly string[]> = {
  en_US: ["Water quality field notes", "A small field survey", "The team collected four samples at the same site. The observations below are illustrative.", "Sample", "Temperature", "Mean and variance", "The mean is", "The sample variance is", "Lab procedure", "Label the containers before collecting water.", "Read the thermometer after the display stabilizes.", "Keep the measurements with their units.", "Preserve the original observations.", "Always report the instrument resolution.", "Reproduce the calculation"],
  zh_CN: ["水质观测笔记", "一次小型野外调查", "团队在同一地点采集了四份样品。下列观测数据仅供演示。", "样品", "温度", "均值和方差", "样本均值为", "样本方差为", "实验步骤", "采样前给容器贴上标签。", "等温度计读数稳定后再记录。", "记录数值时保留单位。", "保留原始观测记录。", "同时注明仪器分辨率。", "复现计算"],
  zh_TW: ["水質觀測筆記", "一次小型野外調查", "團隊在同一地點採集了四份樣本。以下觀測數據僅供示範。", "樣本", "溫度", "平均值與變異數", "樣本平均值為", "樣本變異數為", "實驗步驟", "採樣前先在容器上貼好標籤。", "待溫度計讀數穩定後再記錄。", "記錄數值時保留單位。", "保留原始觀測紀錄。", "請一併註明儀器解析度。", "重現計算"],
  ja_JP: ["水質観測ノート", "小規模な現地調査", "同じ地点で四つの試料を採取しました。以下の測定値は例示用です。", "試料", "温度", "平均と分散", "標本平均は", "不偏分散は", "測定手順", "採水前に容器にラベルを貼る。", "温度計の表示が安定してから記録する。", "数値と単位を一緒に記録する。", "元の観測記録を保管する。", "測定器の分解能も明記する。", "計算を再現する"],
  ko_KR: ["수질 관측 기록", "소규모 현장 조사", "같은 지점에서 시료 네 개를 채취했습니다. 아래 관측값은 예시입니다.", "시료", "온도", "평균과 분산", "표본평균", "표본분산", "측정 절차", "채취 전에 용기에 라벨을 붙입니다.", "온도계 표시가 안정된 후 기록합니다.", "측정값과 단위를 함께 기록합니다.", "원본 관측 기록을 보관합니다.", "측정기의 분해능도 표시합니다.", "계산 재현"],
  es_ES: ["Cuaderno de calidad del agua", "Muestreo de campo", "El equipo tomó cuatro muestras en un mismo lugar. Los datos son ilustrativos.", "Muestra", "Temperatura", "Media y varianza", "Media de la muestra", "Varianza muestral", "Procedimiento", "Etiqueta los recipientes antes del muestreo.", "Espera a que se estabilice el termómetro.", "Registra los valores con sus unidades.", "Conserva las observaciones originales.", "Indica la resolución del instrumento.", "Reproducir el cálculo"],
  fr_FR: ["Carnet de suivi de la qualité de l’eau", "Prélèvements sur le terrain", "Quatre échantillons ont été prélevés au même endroit. Les mesures ci-dessous sont données à titre d’exemple.", "Échantillon", "Température", "Moyenne et variance", "Moyenne de l’échantillon", "Variance de l’échantillon", "Protocole", "Étiqueter les récipients avant le prélèvement.", "Attendre que le thermomètre se stabilise.", "Consigner les valeurs avec leurs unités.", "Conserver les relevés d’origine.", "Indiquer la résolution de l’instrument.", "Reproduire le calcul"],
  de_DE: ["Messprotokoll zur Wasserqualität", "Eine kurze Felduntersuchung", "Das Team nahm vier Proben am selben Ort. Die Messwerte dienen als Beispiel.", "Probe", "Temperatur", "Mittelwert und Varianz", "Stichprobenmittelwert", "Stichprobenvarianz", "Messablauf", "Beschriften Sie die Behälter vor der Probenahme.", "Warten Sie, bis die Anzeige stabil ist.", "Halten Sie Messwerte mit ihren Einheiten fest.", "Bewahren Sie die ursprünglichen Messdaten auf.", "Geben Sie die Auflösung des Geräts an.", "Berechnung nachvollziehen"],
  pt_BR: ["Caderno de qualidade da água", "Coleta de campo", "A equipe coletou quatro amostras no mesmo ponto. Os dados são ilustrativos.", "Amostra", "Temperatura", "Média e variância", "Média da amostra", "Variância amostral", "Procedimento", "Identifique os recipientes antes da coleta.", "Aguarde a estabilização do termômetro.", "Registre os valores com suas unidades.", "Preserve as observações originais.", "Informe a resolução do instrumento.", "Reproduzir o cálculo"],
  ru_RU: ["Журнал наблюдений за качеством воды", "Полевая съёмка", "Четыре пробы взяли в одной точке. Данные приведены для примера.", "Проба", "Температура", "Среднее и дисперсия", "Выборочное среднее", "Выборочная дисперсия", "Порядок измерений", "Пометьте ёмкости до отбора проб.", "Дождитесь устойчивого показания термометра.", "Запишите значения вместе с единицами.", "Сохраните исходные наблюдения.", "Укажите разрешение прибора.", "Воспроизведение расчёта"],
  ar: ["ملاحظات حول جودة المياه", "مسح ميداني قصير", "جمع الفريق أربع عينات من الموقع نفسه. القياسات أدناه لأغراض التوضيح.", "العينة", "درجة الحرارة", "المتوسط والتباين", "متوسط العينة", "تباين العينة", "خطوات القياس", "ضع ملصقات على العبوات قبل جمع العينات.", "انتظر حتى تستقر قراءة مقياس الحرارة.", "سجّل القيم مع وحداتها.", "احتفظ بالملاحظات الأصلية.", "اذكر دقة تمييز أداة القياس.", "إعادة إجراء الحساب"],
  hi_IN: ["जल गुणवत्ता की फ़ील्ड नोटबुक", "एक छोटा क्षेत्रीय सर्वेक्षण", "दल ने एक ही स्थान से चार नमूने लिए। नीचे के माप उदाहरण के लिए हैं।", "नमूना", "तापमान", "माध्य और प्रसरण", "नमूने का माध्य", "नमूने का प्रसरण", "मापन की प्रक्रिया", "नमूना लेने से पहले पात्रों पर लेबल लगाएँ।", "तापमापी का मान स्थिर होने पर उसे दर्ज करें।", "माप को उसकी इकाई के साथ लिखें।", "मूल अवलोकन सुरक्षित रखें।", "उपकरण का विभेदन भी दर्ज करें।", "गणना दोहराएँ"],
};

export function sampleDocument(locale: Locale): string {
  const [title, overview, intro, specimen, temperature, math, mean, variance, method, first, second, unit, retain, quote, code] = copy[locale];
  return [
    "# " + title, "", "", "## " + overview, "", intro + "    📋", "",
    "| " + specimen + " | " + temperature + " (°C) |", "| --- | ---: |",
    "| A | 10 |", "| B | 12 |", "| C | 13 |", "| D | 15 |", "", "## " + math, "",
    "**" + mean + "** ($n=4$)", "", "$$", "\\bar{x}=\\frac{10+12+13+15}{4}=12.5", "$$", "",
    "*" + variance + "*", "", "$$", "s^2=\\frac{\\sum_{i=1}^{n}(x_i-\\bar{x})^2}{n-1}=\\frac{13}{3}\\approx4.333", "$$", "",
    "## " + method, "", "1. " + first, "2. " + second, "", "- " + unit, "- " + retain, "", "> " + quote, "",
    "### " + code, "", "\x60\x60\x60python", "observations = [10, 12, 13, 15]", "print(sum(observations) / len(observations))", "\x60\x60\x60", "",
    "Clean. Transform. Write. Create.",
  ].join("\n");
}
