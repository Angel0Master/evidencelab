"""Offline editorial dashboard; dossier prose stays in its declared language.

Only known export basenames in a strict, single relative folder may become links.
All untrusted content is inert JSON and is rendered with textContent, never HTML.
"""
from __future__ import annotations

import json
from pathlib import Path

# Each locale supplies every UI label. Scientific enum tokens remain canonical.
_KEYS = ('skip brand offline heading intro caution language content_language unchanged '
         'unknown papers sources claims assessed inventory unavailable search all '
         'evidence reporting documented missing questions files inspector select_source '
         'recommendation checks metadata limits more empty academic docx rhetoric '
         'rhetoric_note plan scope analysis data reproduce reference file location kind '
         'quote role stance certainty explanation cited_status confidence generated '
         'status bytes shared no_citations missing_citations verification_note').split()
_ROWS = {
'es': 'Saltar al dossier|DEL DOCUMENTO A LA EVIDENCIA|Local · sin conexión|Observatorio de evidencia|Lee el resultado. Inspecciona la fuente.|La trazabilidad no garantiza verdad científica ni reproducción independiente.|Idioma de la interfaz|Idioma del contenido|La interfaz cambia; el contenido y las fuentes conservan su idioma. No se realiza traducción.|No indicado|Artículos|Fuentes|Afirmaciones|Análisis asistido por IA|Solo inventario · sin verificar|Sin evaluación disponible|Buscar afirmaciones y fuentes|Todas las valoraciones|Afirmaciones y evidencia|Integridad del reporte|Documentado|Faltante / no identificado|Preguntas abiertas|Inventario de archivos|Inspector de fuentes|Selecciona una cita para leer el fragmento original y su ubicación.|Recomendación|Comprobaciones|Metadatos de ejecución|Limitaciones|Más detalles|Sin datos registrados|Lector académico|Descargar Word|Función retórica de las citas|La retórica y el sentimiento no determinan verdad ni intenciones privadas. Se muestra solo el análisis declarado.|Plan de verificación|Alcance de evidencia|Análisis|Datos necesarios|Posibilidad de reproducción|Referencia|Archivo|Ubicación|Tipo|Cita original|Función|Postura|Certeza expresada|Explicación|Obra citada|Confianza declarada|Generado|Estado|Bytes|Archivos compartidos|Sin citas asociadas: no hay respaldo trazable para esta valoración.|Una o más citas no están disponibles en este dossier.|Verified es una valoración declarada, no certificación independiente. Un chequeo correcto no verifica una conclusión científica.',
'en': 'Skip to dossier|FROM DOCUMENT TO EVIDENCE|Local · offline|Evidence observatory|Read the result. Inspect the source.|Traceability does not guarantee scientific truth or independent reproduction.|Interface language|Content language|The interface changes; content and sources keep their language. No translation is performed.|Not specified|Papers|Sources|Claims|AI-assisted analysis|Inventory only · unverified|No assessment available|Search claims and sources|All assessments|Claims and evidence|Reporting completeness|Documented|Missing / not identified|Open questions|File inventory|Source inspector|Select a citation to read the original excerpt and its location.|Recommendation|Checks|Run metadata|Limitations|More details|No recorded data|Academic reader|Download Word|Rhetorical function of citations|Rhetoric and sentiment do not establish truth or private intentions. Only the declared analysis is shown.|Verification plan|Evidence scope|Analysis|Data needed|Reproduction feasibility|Reference|File|Location|Type|Original quote|Role|Stance|Expressed certainty|Explanation|Cited work|Declared confidence|Generated|Status|Bytes|Shared files|No associated citations: this assessment has no traceable support.|One or more citations are unavailable in this dossier.|Verified is a declared assessment, not independent certification. A passing check does not verify a scientific conclusion.',
'fr': 'Aller au dossier|DU DOCUMENT À LA PREUVE|Local · hors ligne|Observatoire des preuves|Lisez le résultat. Examinez la source.|La traçabilité ne garantit ni vérité scientifique ni reproduction indépendante.|Langue de l’interface|Langue du contenu|L’interface change ; le contenu et les sources gardent leur langue. Aucune traduction n’est effectuée.|Non précisé|Articles|Sources|Affirmations|Analyse assistée par IA|Inventaire seul · non vérifié|Aucune évaluation disponible|Rechercher dans les affirmations et sources|Toutes les évaluations|Affirmations et preuves|Complétude du rapport|Documenté|Absent / non identifié|Questions ouvertes|Inventaire des fichiers|Inspecteur des sources|Sélectionnez une citation pour lire l’extrait original et son emplacement.|Recommandation|Contrôles|Métadonnées d’exécution|Limites|Plus de détails|Aucune donnée enregistrée|Lecture académique|Télécharger Word|Fonction rhétorique des citations|La rhétorique et le sentiment n’établissent ni vérité ni intentions privées. Seule l’analyse déclarée est affichée.|Plan de vérification|Portée des preuves|Analyse|Données nécessaires|Faisabilité de reproduction|Référence|Fichier|Emplacement|Type|Citation originale|Fonction|Position|Certitude exprimée|Explication|Travail cité|Confiance déclarée|Généré|État|Octets|Fichiers partagés|Aucune citation associée : cette évaluation n’a pas de support traçable.|Une ou plusieurs citations sont indisponibles dans ce dossier.|Verified est une évaluation déclarée, pas une certification indépendante. Un contrôle réussi ne vérifie pas une conclusion scientifique.',
'pt': 'Ir ao dossiê|DO DOCUMENTO À EVIDÊNCIA|Local · sem conexão|Observatório de evidências|Leia o resultado. Examine a fonte.|A rastreabilidade não garante verdade científica nem reprodução independente.|Idioma da interface|Idioma do conteúdo|A interface muda; o conteúdo e as fontes mantêm seu idioma. Não é realizada tradução.|Não informado|Artigos|Fontes|Afirmações|Análise assistida por IA|Apenas inventário · não verificado|Sem avaliação disponível|Buscar afirmações e fontes|Todas as avaliações|Afirmações e evidências|Integridade do relatório|Documentado|Ausente / não identificado|Perguntas abertas|Inventário de arquivos|Inspetor de fontes|Selecione uma citação para ler o trecho original e sua localização.|Recomendação|Verificações|Metadados da execução|Limitações|Mais detalhes|Sem dados registrados|Leitor acadêmico|Baixar Word|Função retórica das citações|Retórica e sentimento não determinam verdade nem intenções privadas. Mostra-se apenas a análise declarada.|Plano de verificação|Escopo da evidência|Análise|Dados necessários|Viabilidade de reprodução|Referência|Arquivo|Localização|Tipo|Citação original|Função|Posição|Certeza expressa|Explicação|Obra citada|Confiança declarada|Gerado|Estado|Bytes|Arquivos compartilhados|Sem citações associadas: esta avaliação não tem apoio rastreável.|Uma ou mais citações não estão disponíveis neste dossiê.|Verified é uma avaliação declarada, não certificação independente. Uma verificação bem-sucedida não verifica uma conclusão científica.',
'de': 'Zum Dossier|VOM DOKUMENT ZUM BELEG|Lokal · offline|Evidenzübersicht|Lesen Sie das Ergebnis. Prüfen Sie die Quelle.|Nachverfolgbarkeit garantiert weder wissenschaftliche Wahrheit noch unabhängige Reproduktion.|Sprache der Oberfläche|Inhaltssprache|Die Oberfläche ändert sich; Inhalte und Quellen behalten ihre Sprache. Es erfolgt keine Übersetzung.|Nicht angegeben|Artikel|Quellen|Aussagen|KI-gestützte Analyse|Nur Inventar · ungeprüft|Keine Bewertung verfügbar|Aussagen und Quellen durchsuchen|Alle Bewertungen|Aussagen und Belege|Vollständigkeit des Berichts|Dokumentiert|Fehlend / nicht identifiziert|Offene Fragen|Dateiinventar|Quelleninspektor|Wählen Sie ein Zitat, um den Originalauszug und seine Fundstelle zu lesen.|Empfehlung|Prüfungen|Ausführungsmetadaten|Einschränkungen|Weitere Details|Keine Daten erfasst|Akademische Ansicht|Word herunterladen|Rhetorische Funktion der Zitate|Rhetorik und Stimmung belegen weder Wahrheit noch private Absichten. Nur die erklärte Analyse wird angezeigt.|Verifikationsplan|Evidenzumfang|Analyse|Benötigte Daten|Reproduzierbarkeit|Referenz|Datei|Fundstelle|Typ|Originalzitat|Funktion|Haltung|Ausgedrückte Gewissheit|Erklärung|Zitierte Arbeit|Angegebene Konfidenz|Erstellt|Status|Bytes|Gemeinsame Dateien|Keine zugehörigen Zitate: Diese Bewertung hat keine nachverfolgbaren Belege.|Ein oder mehrere Zitate sind in diesem Dossier nicht verfügbar.|Verified ist eine erklärte Bewertung, keine unabhängige Zertifizierung. Eine bestandene Prüfung verifiziert keine wissenschaftliche Schlussfolgerung.',
'it': 'Vai al dossier|DAL DOCUMENTO ALL’EVIDENZA|Locale · offline|Osservatorio delle evidenze|Leggi il risultato. Esamina la fonte.|La tracciabilità non garantisce verità scientifica né riproduzione indipendente.|Lingua dell’interfaccia|Lingua del contenuto|L’interfaccia cambia; contenuti e fonti mantengono la loro lingua. Non viene eseguita alcuna traduzione.|Non indicato|Articoli|Fonti|Affermazioni|Analisi assistita da IA|Solo inventario · non verificato|Nessuna valutazione disponibile|Cerca affermazioni e fonti|Tutte le valutazioni|Affermazioni ed evidenze|Completezza del rapporto|Documentato|Mancante / non identificato|Domande aperte|Inventario dei file|Ispettore delle fonti|Seleziona una citazione per leggere l’estratto originale e la sua posizione.|Raccomandazione|Controlli|Metadati di esecuzione|Limiti|Altri dettagli|Nessun dato registrato|Lettore accademico|Scarica Word|Funzione retorica delle citazioni|Retorica e sentimento non stabiliscono verità né intenzioni private. Viene mostrata solo l’analisi dichiarata.|Piano di verifica|Ambito dell’evidenza|Analisi|Dati necessari|Fattibilità della riproduzione|Riferimento|File|Posizione|Tipo|Citazione originale|Funzione|Posizione espressa|Certezza espressa|Spiegazione|Opera citata|Fiducia dichiarata|Generato|Stato|Byte|File condivisi|Nessuna citazione associata: questa valutazione non ha supporto tracciabile.|Una o più citazioni non sono disponibili in questo dossier.|Verified è una valutazione dichiarata, non una certificazione indipendente. Un controllo superato non verifica una conclusione scientifica.',
'ar': 'انتقل إلى الملف|من الوثيقة إلى الدليل|محلي · دون اتصال|مرصد الأدلة|اقرأ النتيجة. افحص المصدر.|قابلية التتبع لا تضمن الحقيقة العلمية ولا إعادة الإنتاج المستقلة.|لغة الواجهة|لغة المحتوى|تتغير الواجهة؛ يحتفظ المحتوى والمصادر بلغتهم. لا تُجرى ترجمة.|غير محدد|الأبحاث|المصادر|الادعاءات|تحليل بمساعدة الذكاء الاصطناعي|جرد فقط · غير متحقق منه|لا يوجد تقييم متاح|ابحث في الادعاءات والمصادر|جميع التقييمات|الادعاءات والأدلة|اكتمال التقرير|موثق|مفقود / غير محدد|أسئلة مفتوحة|جرد الملفات|فاحص المصادر|اختر اقتباسًا لقراءة المقتطف الأصلي وموقعه.|التوصية|الفحوص|بيانات التشغيل الوصفية|القيود|مزيد من التفاصيل|لا توجد بيانات مسجلة|القارئ الأكاديمي|تنزيل Word|الوظيفة البلاغية للاقتباسات|البلاغة والمشاعر لا تثبت الحقيقة أو النوايا الخاصة. يُعرض التحليل المصرح به فقط.|خطة التحقق|نطاق الأدلة|التحليل|البيانات المطلوبة|إمكانية إعادة الإنتاج|المرجع|الملف|الموقع|النوع|الاقتباس الأصلي|الوظيفة|الموقف|اليقين المعبّر عنه|التفسير|العمل المُستشهد به|الثقة المعلنة|تاريخ الإنشاء|الحالة|بايت|الملفات المشتركة|لا توجد اقتباسات مرتبطة: هذا التقييم بلا دعم قابل للتتبع.|اقتباس واحد أو أكثر غير متاح في هذا الملف.|Verified تقييم معلن وليس شهادة مستقلة. نجاح فحص لا يثبت استنتاجًا علميًا.',
'zh': '跳转到档案|从文献到证据|本地 · 离线|证据观察台|阅读结果，核查来源。|可追溯性不保证科学真实性或独立复现。|界面语言|内容语言|仅更改界面；内容和来源保留原语言。不进行翻译。|未指定|论文|来源|论断|人工智能辅助分析|仅清单 · 未核实|暂无评估|搜索论断和来源|所有评估|论断与证据|报告完整性|已记录|缺失 / 未识别|待解问题|文件清单|来源检查器|选择引文以阅读原文片段及其位置。|建议|检查|运行元数据|局限性|更多详情|暂无记录|学术阅读器|下载 Word|引文的修辞功能|修辞和情感不决定真实性或私人意图。仅显示已声明的分析。|验证计划|证据范围|分析|所需数据|复现可行性|引用|文件|位置|类型|原文引句|功能|立场|表达的确定性|解释|被引文献|声明的置信度|生成时间|状态|字节|共享文件|无关联引文：此评估没有可追溯支持。|本档案中一个或多个引文不可用。|Verified 是声明的评估，而非独立认证。通过检查并不验证科学结论。',
'ja': 'ドシエへ移動|文書からエビデンスへ|ローカル · オフライン|エビデンス観測所|結果を読み、出典を調べる。|追跡可能性は科学的真実や独立した再現を保証しません。|表示言語|内容の言語|表示のみが変わります。内容と出典の言語は保持され、翻訳は行いません。|未指定|論文|出典|主張|AI支援分析|目録のみ · 未検証|評価なし|主張と出典を検索|すべての評価|主張とエビデンス|報告の完全性|記載あり|欠落 / 未特定|未解決の質問|ファイル目録|出典インスペクター|引用を選択し、原文の抜粋と位置を確認してください。|推奨|チェック|実行メタデータ|制約|詳細|記録なし|学術リーダー|Wordをダウンロード|引用の修辞的機能|修辞や感情は真実や個人的意図を決定しません。記載された分析のみを表示します。|検証計画|エビデンスの範囲|分析|必要なデータ|再現の実行可能性|参照|ファイル|位置|種類|原文の引用|機能|立場|表明された確実性|説明|引用文献|申告された確信度|生成日時|状態|バイト|共有ファイル|関連する引用がなく、この評価には追跡可能な裏付けがありません。|このドシエで利用できない引用があります。|Verified は申告された評価であり、独立した認証ではありません。チェックの合格は科学的結論の検証ではありません。',
'ko': '자료집으로 이동|문서에서 근거로|로컬 · 오프라인|근거 관측소|결과를 읽고 출처를 확인하세요.|추적 가능성은 과학적 진실이나 독립적 재현을 보장하지 않습니다.|인터페이스 언어|내용 언어|인터페이스만 바뀝니다. 내용과 출처는 원래 언어를 유지하며 번역되지 않습니다.|미지정|논문|출처|주장|AI 지원 분석|목록만 · 미검증|평가 없음|주장 및 출처 검색|모든 평가|주장과 근거|보고 완전성|기록됨|누락 / 미확인|미해결 질문|파일 목록|출처 검사기|인용을 선택하여 원문 발췌와 위치를 확인하세요.|권고|점검|실행 메타데이터|한계|자세히|기록된 데이터 없음|학술 리더|Word 다운로드|인용의 수사적 기능|수사와 감정은 진실이나 사적 의도를 결정하지 않습니다. 명시된 분석만 표시합니다.|검증 계획|근거 범위|분석|필요 데이터|재현 가능성|참조|파일|위치|유형|원문 인용|기능|입장|표현된 확실성|설명|인용 문헌|명시된 신뢰도|생성 일시|상태|바이트|공유 파일|관련 인용이 없어 이 평가는 추적 가능한 뒷받침이 없습니다.|이 자료집에서 하나 이상의 인용을 사용할 수 없습니다.|Verified는 명시된 평가이며 독립 인증이 아닙니다. 점검 통과는 과학적 결론을 검증하지 않습니다.',
'ru': 'Перейти к досье|ОТ ДОКУМЕНТА К ДОКАЗАТЕЛЬСТВУ|Локально · без сети|Обзор доказательств|Прочитайте результат. Изучите источник.|Прослеживаемость не гарантирует научную истину или независимое воспроизведение.|Язык интерфейса|Язык содержимого|Меняется интерфейс; содержимое и источники сохраняют свой язык. Перевод не выполняется.|Не указано|Статьи|Источники|Утверждения|Анализ с помощью ИИ|Только опись · не проверено|Оценка отсутствует|Поиск утверждений и источников|Все оценки|Утверждения и доказательства|Полнота отчёта|Документировано|Отсутствует / не выявлено|Открытые вопросы|Опись файлов|Просмотр источников|Выберите цитату для чтения исходного фрагмента и его расположения.|Рекомендация|Проверки|Метаданные запуска|Ограничения|Подробнее|Нет записанных данных|Академический просмотр|Скачать Word|Риторическая функция цитат|Риторика и тональность не устанавливают истину или личные намерения. Показан только заявленный анализ.|План проверки|Охват доказательств|Анализ|Необходимые данные|Возможность воспроизведения|Ссылка|Файл|Расположение|Тип|Исходная цитата|Функция|Позиция|Выраженная уверенность|Пояснение|Цитируемая работа|Заявленная уверенность|Создано|Статус|Байты|Общие файлы|Нет связанных цитат: у этой оценки нет прослеживаемой опоры.|Одна или несколько цитат недоступны в этом досье.|Verified — заявленная оценка, а не независимая сертификация. Успешная проверка не подтверждает научный вывод.',
'hi': 'डॉसियर पर जाएँ|दस्तावेज़ से साक्ष्य तक|स्थानीय · ऑफ़लाइन|साक्ष्य वेधशाला|परिणाम पढ़ें। स्रोत जाँचें।|अनुरेखणीयता वैज्ञानिक सत्य या स्वतंत्र पुनरुत्पादन की गारंटी नहीं है।|इंटरफ़ेस की भाषा|सामग्री की भाषा|केवल इंटरफ़ेस बदलता है; सामग्री और स्रोत अपनी भाषा में रहते हैं। अनुवाद नहीं किया जाता।|निर्दिष्ट नहीं|शोधपत्र|स्रोत|दावे|एआई-सहायित विश्लेषण|केवल सूची · अप्रमाणित|कोई आकलन उपलब्ध नहीं|दावों और स्रोतों में खोजें|सभी आकलन|दावे और साक्ष्य|रिपोर्ट की पूर्णता|दर्ज|अनुपस्थित / पहचाना नहीं गया|खुले प्रश्न|फ़ाइल सूची|स्रोत निरीक्षक|मूल अंश और उसका स्थान पढ़ने के लिए उद्धरण चुनें।|अनुशंसा|जाँच|निष्पादन मेटाडेटा|सीमाएँ|अधिक विवरण|कोई डेटा दर्ज नहीं|अकादमिक पाठक|Word डाउनलोड करें|उद्धरणों की अलंकारिक भूमिका|अलंकार और भाव सत्य या निजी इरादों को निर्धारित नहीं करते। केवल घोषित विश्लेषण दिखाया जाता है।|सत्यापन योजना|साक्ष्य का दायरा|विश्लेषण|आवश्यक डेटा|पुनरुत्पादन की व्यवहार्यता|संदर्भ|फ़ाइल|स्थान|प्रकार|मूल उद्धरण|भूमिका|रुख|व्यक्त निश्चितता|स्पष्टीकरण|उद्धृत कार्य|घोषित विश्वास|निर्मित|स्थिति|बाइट|साझा फ़ाइलें|कोई संबंधित उद्धरण नहीं: इस आकलन का अनुरेखणीय समर्थन नहीं है।|इस डॉसियर में एक या अधिक उद्धरण उपलब्ध नहीं हैं।|Verified एक घोषित आकलन है, स्वतंत्र प्रमाणन नहीं। सफल जाँच किसी वैज्ञानिक निष्कर्ष को सत्यापित नहीं करती।',
}
TRANSLATIONS = {}
for _language, _row in _ROWS.items():
    _values = _row.split('|')
    if len(_values) != len(_KEYS):
        raise ValueError(f'Incomplete dashboard locale: {_language}')
    TRANSLATIONS[_language] = dict(zip(_KEYS, _values))
LANGUAGES = {'es': 'Español', 'en': 'English', 'fr': 'Français', 'pt': 'Português',
             'de': 'Deutsch', 'it': 'Italiano', 'ar': 'العربية', 'zh': '中文',
             'ja': '日本語', 'ko': '한국어', 'ru': 'Русский', 'hi': 'हिन्दी'}


def _inert_json(value: object) -> str:
    result = json.dumps(value, ensure_ascii=False, allow_nan=False)
    for character, escape in (('&', '\\u0026'), ('<', '\\u003c'), ('>', '\\u003e'),
                              ('\u2028', '\\u2028'), ('\u2029', '\\u2029')):
        result = result.replace(character, escape)
    return result


def render_dashboard(collection: dict, output: Path) -> None:
    """Write a standalone panel without mutating the supplied collection."""
    # Replace payload last: user text cannot be interpreted as template tokens.
    document = _TEMPLATE.replace('__I18N__', _inert_json(TRANSLATIONS)).replace(
        '__LANGUAGES__', _inert_json(LANGUAGES)).replace('__COLLECTION_JSON__', _inert_json(collection))
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(document, encoding='utf-8')


_TEMPLATE = r'''<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; img-src 'none'; font-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="color-scheme" content="dark"><title>EvidenceLab</title>
<style>
:root{color-scheme:dark;--bg:#0b1018;--surface:#121c29;--line:#2a394b;--ink:#e8edf3;--muted:#a7b6c8;--accent:#8dddc7;font-family:Inter,system-ui,"Segoe UI",sans-serif}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);line-height:1.55}button,input,select{font:inherit;color:inherit;background:var(--surface);border:1px solid var(--line);border-radius:7px;padding:8px 11px}button,select,summary{cursor:pointer}a{color:var(--accent)}button:hover,a:hover{filter:brightness(1.15)}:focus-visible{outline:2px solid var(--accent);outline-offset:4px}[hidden]{display:none!important}.shell{max-width:1500px;margin:auto;padding:20px 32px 40px}.topbar,.heading,.toolbar,.citations,.exports{display:flex;align-items:center;gap:12px;flex-wrap:wrap}.topbar{justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:14px}.brand{font-size:23px;font-weight:800;letter-spacing:-1px}.brand small,.eyebrow{display:block;color:var(--accent);font-size:10px;font-weight:650;letter-spacing:1.6px}.tools{display:flex;align-items:center;gap:15px}.tools label{font-size:11px;color:var(--muted)}.tools select{max-width:170px;margin-inline-start:8px}.offline{color:var(--accent);font-size:12px}.hero{padding:20px 0 12px;display:flex;justify-content:space-between;gap:24px;align-items:center}.hero h1{font-family:Georgia,serif;font-size:clamp(24px,3vw,36px);font-weight:500;line-height:1.15;margin:0 0 7px}.hero p{margin:0}.hero-note{max-width:380px;font-size:12px;color:var(--muted);border-inline-start:2px solid var(--accent);padding-inline-start:14px}.meta,.muted{color:var(--muted)}.meta{font-size:12px}.metrics{display:flex;flex-wrap:wrap;gap:24px;border-block:1px solid var(--line);padding:11px 0;margin:12px 0}.metric{display:flex;align-items:baseline;gap:8px}.metric b{font-size:23px;font-weight:550}.metric span{font-size:12px;color:var(--muted)}.overview{font-size:13px;margin-bottom:12px}.summary-table{border-collapse:collapse;margin:12px 0;font-size:12.5px;width:100%;max-width:980px}.summary-table th,.summary-table td{border-bottom:1px solid var(--line);padding:6px 10px;text-align:start}.summary-table th{color:var(--muted);font-weight:600}.summary-table td:not(:first-child){font-variant-numeric:tabular-nums}.paper-nav{display:flex;gap:8px;overflow:auto;padding:7px 1px 16px}.paper-tab{flex-shrink:0;max-width:290px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:12px}.paper-tab[aria-pressed=true]{border-color:var(--accent);background:#203a38}.layout{display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:18px}.main,.aside{min-width:0}.aside{align-self:start;position:sticky;top:16px}.card{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:20px;margin-bottom:14px}h2{font-size:19px;font-weight:600;line-height:1.35;margin:0 0 12px}h3{font-size:13px;margin:0 0 8px}p{margin:0 0 10px}.heading{justify-content:space-between;align-items:start}.paper-title{font-family:Georgia,serif;font-size:27px;font-weight:500}.pill,.cite{font-size:11px;border:1px solid var(--line);border-radius:6px;padding:4px 7px;display:inline-block}.pill{color:var(--muted)}.good{border-color:#467869;color:#b6efd7}.bad{border-color:#995a64;color:#ffbac2}.neutral{border-color:#82704a;color:#e2c995}.notice{border-inline-start:2px solid #c7a877;padding:9px 12px;background:#27251f;border-radius:0 6px 6px 0;font-size:12px;margin-bottom:14px;color:#e5d4b5}.notice p{margin:5px 0}.notice summary{margin-top:4px}.toolbar{margin:14px 0}.field{display:grid;gap:5px;font-size:11px;color:var(--muted);flex:1;min-width:150px}.field input,.field select{width:100%;min-width:0}.claim{border-top:1px solid var(--line);padding:16px 0 3px}.claim-text{font-size:16px;font-weight:550;margin-top:10px}.rationale{font-size:13px;color:var(--muted)}.citations{gap:5px;margin:10px 0}.cite{color:var(--accent);overflow-wrap:anywhere;max-width:100%;text-align:start}.cite:disabled{color:var(--muted);cursor:default}.two-cols{display:grid;grid-template-columns:1fr 1fr;gap:20px}.list{padding-inline-start:20px;font-size:13px}.list li{margin:7px 0}.source-text{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.7 ui-monospace,Consolas,monospace;background:#0c141f;padding:12px;border-radius:7px;max-height:470px;overflow:auto}.source-detail{font-size:12px;overflow-wrap:anywhere}.source-card{border-color:#3c685f}.asset,.check,.context{padding:11px 0;border-top:1px solid var(--line);font-size:12px;overflow-wrap:anywhere}.asset span{display:block;color:var(--muted)}.empty{color:var(--muted);font-size:13px}.text,[dir=auto]{unicode-bidi:plaintext;overflow-wrap:anywhere}.text{white-space:pre-wrap}bdi{unicode-bidi:isolate}.exports{margin:12px 0 0;font-size:12px}.exports a{border:1px solid #3c685f;border-radius:6px;padding:6px 10px;text-decoration:none}details>summary{font-size:13px;color:var(--muted)}details[open]>summary{margin-bottom:12px}.plan{padding:10px 12px;background:#0e1722;border-radius:7px;margin-top:12px}.kv{font-size:12px;margin:7px 0}.kv b{color:var(--muted);font-weight:500}blockquote{border-inline-start:2px solid var(--accent);padding-inline-start:12px;margin:12px 0}footer{border-top:1px solid var(--line);padding-top:16px;margin-top:14px;display:flex;justify-content:space-between;font-size:11px;color:var(--muted)}.skip{position:absolute;top:-70px;inset-inline-start:16px;background:var(--surface);padding:10px;z-index:9}.skip:focus{top:10px}[dir=rtl] .brand{letter-spacing:0}
@media(max-width:1100px){.shell{padding:18px}.layout{grid-template-columns:minmax(0,1fr) 290px}.hero-note{max-width:300px}}
@media(max-width:800px){.layout{grid-template-columns:1fr}.aside{position:static}.hero{align-items:start;flex-direction:column;gap:12px}.hero-note{max-width:none}.two-cols{grid-template-columns:1fr}.topbar{align-items:start}.tools{flex-direction:column;align-items:end;gap:4px}.brand small{font-size:8px}.card{padding:16px}.metrics{gap:16px}.paper-title{font-size:24px}}
@media(max-width:480px){.shell{padding:14px 12px}.toolbar{align-items:stretch;flex-direction:column}.offline{display:none}.tools label{display:grid;gap:4px}.tools select{margin:0}.brand{font-size:21px}}
@media(prefers-reduced-motion:no-preference){button,a{transition:background .15s}}
</style></head><body>
<a class="skip" href="#workspace" data-i18n="skip"></a><div class="shell">
<header class="topbar"><div class="brand">EvidenceLab<small data-i18n="brand"></small></div><div class="tools"><span class="offline" data-i18n="offline"></span><label><span data-i18n="language"></span><select id="ui-language"></select></label></div></header>
<section class="hero"><div><p class="eyebrow" data-i18n="heading"></p><h1 id="collection-name" dir="auto"></h1><p class="meta" id="generated"></p></div><p class="hero-note" data-i18n="caution"></p></section>
<div class="metrics" id="metrics"></div><div class="overview text" id="collection-summary" dir="auto"></div><div id="collection-limits" class="notice"></div>
<nav class="paper-nav" id="paper-tabs"></nav><main id="workspace" tabindex="-1"><div class="layout" id="paper-layout"><div class="main">
<section class="card"><div class="heading"><span class="eyebrow">DOSSIER</span><span class="pill" id="paper-mode"></span></div><h2 class="paper-title text" id="paper-title" dir="auto"></h2><p class="meta" id="paper-id" dir="auto"></p><p class="text" id="paper-summary" dir="auto"></p><p class="meta" id="content-language"></p><p class="meta" data-i18n="unchanged"></p><div class="exports" id="exports"></div></section>
<section class="notice" id="paper-limits"></section>
<section class="card"><div class="heading"><h2 data-i18n="evidence"></h2><span class="meta" id="claim-count" aria-live="polite"></span></div><p class="meta" data-i18n="verification_note"></p><div class="toolbar"><label class="field"><span data-i18n="search"></span><input id="search" type="search" autocomplete="off"></label><label class="field"><span data-i18n="all"></span><select id="verdict-filter"><option value="all" data-i18n="all"></option><option>Verified</option><option>Contradicted</option><option>Cannot be assessed</option></select></label></div><div id="claims"></div></section>
<section class="card" id="rhetoric-card"><details><summary data-i18n="rhetoric"></summary><p class="meta" data-i18n="rhetoric_note"></p><div id="rhetoric"></div></details></section>
<section class="card"><h2 data-i18n="reporting"></h2><div class="two-cols"><div><h3 data-i18n="documented"></h3><div id="documented"></div></div><div><h3 data-i18n="missing"></h3><div id="missing"></div></div></div></section>
<section class="card"><h2 data-i18n="questions"></h2><div id="questions"></div></section>
<section class="card"><details><summary id="sources-summary" data-i18n="sources"></summary><div id="source-list"></div></details></section>
<section class="card"><details><summary data-i18n="files"></summary><div id="assets"></div></details></section>
</div><aside class="aside"><section class="card source-card" id="source-panel" tabindex="-1"><p class="eyebrow" data-i18n="inspector"></p><div id="source-content" aria-live="polite"></div></section><section class="card"><h2 data-i18n="recommendation"></h2><div id="recommendation"></div></section><section class="card"><h2 data-i18n="checks"></h2><div id="checks"></div></section><section class="card"><details><summary data-i18n="metadata"></summary><pre class="source-text" id="run-meta" dir="auto"></pre></details></section></aside></div><div id="no-papers" class="card" hidden data-i18n="empty"></div></main>
<footer><span>EvidenceLab</span><span data-i18n="offline"></span></footer></div>
<noscript>EvidenceLab — JavaScript required / JavaScript necesario. Offline.</noscript>
<script id="collection-data" type="application/json">__COLLECTION_JSON__</script>
<script>
'use strict';
const I18N = __I18N__;
const LANGUAGES = __LANGUAGES__;
const collection = JSON.parse(document.getElementById('collection-data').textContent);
const byId = id => document.getElementById(id);
const arr = value => Array.isArray(value) ? value : [];
const obj = value => value && typeof value === 'object' && !Array.isArray(value) ? value : {};
const txt = value => value == null ? '' : typeof value === 'object' ? (value.text == null ? JSON.stringify(value) : String(value.text)) : String(value);
let language = 'es';
const t = key => I18N[language][key];
function node(tag, text, className) { const element = document.createElement(tag); if (text != null) element.textContent = txt(text); if (className) element.className = className; return element; }
function original(tag, text, className) { const element = node(tag,text,className); element.setAttribute('dir','auto'); return element; }
function clear(element) { element.replaceChildren(); }
function empty(element, message = t('empty')) { element.append(node('p',message,'empty')); }
const papers = arr(collection.papers);
let current = null, currentIndex = 0;
const paperMode = paper => txt(obj(paper).mode) || txt(collection.mode);
const paperAssessed = paper => paperMode(paper) === 'ai';
let sourceMap = new Map();
function citationButtons(parent, ids) {
 const references = arr(ids); if (!references.length) return;
 const row = node('div',null,'citations');
 for (const id of references) {
  const found = sourceMap.get(txt(id)); const button = original('button',found ? '↗ '+txt(found.file)+' · '+txt(found.location) : '? '+txt(id),'cite');
  button.type='button'; button.disabled=!found; button.title=found ? txt(id) : t('missing_citations');
  button.addEventListener('click',()=>inspectSource(found)); row.append(button);
 }
 parent.append(row);
}
function kv(parent,key,value) { if (value == null || value === '') return; const line=node('p',null,'kv'); line.append(node('b',t(key)+': '),original('bdi',txt(value))); parent.append(line); }
function inspectSource(source) {
 if (!source) return; const target=byId('source-content'); clear(target);
 for (const [key,value] of [['reference',source.id],['file',source.file],['location',source.location],['kind',source.kind]]) kv(target,key,value);
 target.append(original('pre',txt(source.text)||t('empty'),'source-text'),node('p',t('caution'),'meta')); byId('source-panel').focus();
}
function listContent(target,values) {
 clear(target); if (!arr(values).length) {empty(target);return;}
 const list=node('ul',null,'list'); for (const item of arr(values)) {const li=original('li',txt(item));citationButtons(li,obj(item).citations);list.append(li);} target.append(list);
}
function limitations(target,values) {
 clear(target); const items=arr(values);target.hidden=!items.length;if (!items.length)return;
 target.append(node('strong',t('limits')),original('p',txt(items[0]),'text'));
 if(items.length>1){const details=node('details');details.append(node('summary',t('more')+' · '+(items.length-1)));const list=node('ul',null,'list');for(const item of items.slice(1))list.append(original('li',txt(item)));details.append(list);target.append(details);}
}
function safeExportPath(value,kind) {
 if(typeof value !== 'string')return null;
 const pattern = kind === 'academic_html' ? /^[A-Za-z0-9][A-Za-z0-9_-]*\/dossier-academic\.html$/ : kind === 'docx' ? /^[A-Za-z0-9][A-Za-z0-9_-]*\/dossier\.docx$/ : null;
 return pattern && pattern.test(value) && !/[\r\n]/.test(value) ? value : null;
}
function renderExports(paper) {
 const target=byId('exports');clear(target);
 for(const [kind,label] of [['academic_html','academic'],['docx','docx']]){
  const path=safeExportPath(obj(paper.exports)[kind],kind);if(!path)continue;
  const link=node('a',t(label));link.setAttribute('href',path);if(kind==='docx')link.setAttribute('download','dossier.docx');target.append(link);
 }
 target.hidden=!target.children.length;
}
function renderClaims() {
 if(!current)return;const target=byId('claims');clear(target);
 const search=byId('search').value.toLocaleLowerCase(language);const filter=byId('verdict-filter').value;
 const all=arr(current.claims);const matches=all.filter(claim=>{
  const sourceText=arr(claim.citations).map(id=>{const s=sourceMap.get(txt(id));return s?[s.file,s.location,s.text].map(txt).join(' '):'';}).join(' ');
  return(filter==='all'||claim.verdict===filter)&&[claim.id,claim.text,claim.rationale,sourceText].map(txt).join(' ').toLocaleLowerCase(language).includes(search);
 });byId('claim-count').textContent=matches.length+' / '+all.length;if(!matches.length)empty(target);
 for(const claim of matches){
  const item=node('article',null,'claim');const header=node('div',null,'heading');const assessed=paperAssessed(current);
  const style=assessed&&claim.verdict==='Verified'?'good':assessed&&claim.verdict==='Contradicted'?'bad':'neutral';
  header.append(original('span',txt(claim.id),'meta'),node('span',assessed?txt(claim.verdict)||t('unavailable'):t('inventory'),'pill '+style));item.append(header);
  item.append(original('p',txt(claim.text)||t('empty'),'claim-text text'),original('p',txt(claim.rationale)||t('empty'),'rationale text'));citationButtons(item,claim.citations);
  if(!arr(claim.citations).length)item.append(node('p',t('no_citations'),'meta'));else if(arr(claim.citations).some(id=>!sourceMap.has(txt(id))))item.append(node('p',t('missing_citations'),'meta'));
  if(claim.evidence_scope)kv(item,'scope',claim.evidence_scope);
  const strength=obj(claim.claim_strength);if(strength.certainty){kv(item,'certainty',txt(strength.certainty)+(strength.overstates_evidence===true?' ⚠':''));kv(item,'explanation',strength.note);}
  const plan=obj(claim.verification_plan);if(Object.keys(plan).length){const details=node('details',null,'plan');details.append(node('summary',t('plan')));for(const [key,value] of [['analysis',plan.analysis],['data',plan.data_needed],['reproduce',plan.can_reproduce],['limits',plan.limitations]])kv(details,key,value);item.append(details);}
  target.append(item);
 }
}
function renderRhetoric(){
 const target=byId('rhetoric');clear(target);const contexts=arr(current.citation_contexts);byId('rhetoric-card').hidden=!contexts.length;
 for(const context of contexts){const item=node('article',null,'context');item.append(original('blockquote',txt(context.quote),'text'));
  for(const [key,value] of [['role',context.role],['stance',context.stance],['certainty',context.certainty],['explanation',context.explanation],['cited_status',context.cited_work_status]])kv(item,key,value);
  citationButtons(item,[...new Set([context.source_id,...arr(context.citations)].filter(Boolean))]);target.append(item);
 }
}
function selectPaper(index,reset=true){
 currentIndex=index;current=obj(papers[index]);sourceMap=new Map(arr(current.sources).map(source=>[txt(source.id),source]));const assessed=paperAssessed(current);
 byId('verdict-filter').disabled=!assessed;Array.from(byId('paper-tabs').children).forEach((tab,i)=>tab.setAttribute('aria-pressed',String(i===index)));
 byId('paper-title').textContent=txt(current.title)||t('unknown');byId('paper-id').textContent=txt(current.paper_id);byId('paper-summary').textContent=txt(current.summary)||t('empty');
 byId('paper-mode').textContent=assessed?t('assessed'):paperMode(current)==='inventory'?t('inventory'):t('unavailable');
 const contentLanguage=txt(current.output_language);byId('content-language').replaceChildren(node('span',t('content_language')+': '),original('bdi',Object.hasOwn(LANGUAGES,contentLanguage)?LANGUAGES[contentLanguage]:contentLanguage||t('unknown')));
 for(const id of ['paper-summary','paper-title']){if(Object.hasOwn(LANGUAGES,contentLanguage))byId(id).setAttribute('lang',contentLanguage);else byId(id).removeAttribute('lang');}
 const paperLimits=arr(current.limitations).slice();if(!assessed)paperLimits.unshift(t('inventory'));limitations(byId('paper-limits'),paperLimits);
 if(reset){byId('search').value='';byId('verdict-filter').value='all';}renderClaims();renderExports(current);renderRhetoric();
 const gaps=obj(current.reporting_gaps);listContent(byId('documented'),gaps.documented);listContent(byId('missing'),gaps.missing);listContent(byId('questions'),current.questions);
 const rec=obj(current.recommendation);const recommendation=byId('recommendation');clear(recommendation);
 recommendation.append(original('p',assessed?txt(rec.decision)||t('unavailable'):t('unavailable'),'text'));
 if(assessed){kv(recommendation,'confidence',rec.confidence);recommendation.append(original('p',txt(rec.rationale)||t('empty'),'rationale text'));citationButtons(recommendation,rec.citations);}
 const checks=byId('checks');clear(checks);if(!arr(current.checks).length)empty(checks);
 for(const check of arr(current.checks)){const item=node('div',null,'check');item.append(original('strong',txt(check.name)));kv(item,'status',check.status);item.append(original('p',txt(check.details),'text'));citationButtons(item,check.citations);checks.append(item);}
 const sources=byId('source-list');clear(sources);byId('sources-summary').textContent=t('sources')+' · '+arr(current.sources).length;if(!arr(current.sources).length)empty(sources);
 for(const source of arr(current.sources)){const item=node('div',null,'asset');const button=original('button',txt(source.file)+' · '+txt(source.location),'cite');button.type='button';button.addEventListener('click', () => inspectSource(source));item.append(button,original('span',txt(source.id)));sources.append(item);}
 const assets=byId('assets');clear(assets);if(!arr(current.assets).length)empty(assets);
 for(const asset of arr(current.assets)){const item=node('div',null,'asset');item.append(original('strong',txt(asset.file)||t('unknown')));kv(item,'status',asset.status);kv(item,'bytes',asset.bytes);if(asset.sha256)item.append(original('span','SHA-256: '+txt(asset.sha256)));if(asset.details)item.append(original('span',txt(asset.details)));assets.append(item);}
 byId('run-meta').textContent=JSON.stringify({collection:obj(collection.run),paper:obj(current.run)},null,2);clear(byId('source-content'));empty(byId('source-content'),t('select_source'));
}
function renderUI(){
 document.documentElement.lang=language;document.documentElement.dir=language==='ar'?'rtl':'ltr';
 document.querySelectorAll('[data-i18n]').forEach(element=>{element.textContent=t(element.dataset.i18n);});
 byId('collection-name').textContent=txt(collection.name)||t('heading');byId('generated').textContent=t('generated')+': '+(txt(collection.generated_at)||t('unknown'));
 byId('paper-tabs').setAttribute('aria-label',t('papers'));byId('source-panel').setAttribute('aria-label',t('inspector'));
 const summary=obj(collection.summary);byId('collection-summary').textContent=txt(summary.text);limitations(byId('collection-limits'),summary.limitations);
 if(arr(summary.table).length){const table=node('table',null,'summary-table');const head=node('tr');for(const label of [t('papers'),'Verified','Contradicted','Cannot be assessed',t('checks'),t('recommendation')])head.append(node('th',label));table.append(head);
  for(const row of arr(summary.table)){const tr=node('tr');for(const value of [row.paper_id,row.verified,row.contradicted,row.cannot_be_assessed,txt(row.reproductions_passed)+' / '+txt(row.reproductions_failed),(row.decision?txt(row.decision)+' · '+txt(row.confidence):t('unavailable'))])tr.append(node('td',txt(value)));table.append(tr);}
  byId('collection-summary').append(table);}
 if(arr(summary.shared_assets).length){const details=node('details');details.append(node('summary',t('shared')));const list=node('ul',null,'list');for(const asset of arr(summary.shared_assets))list.append(original('li',txt(asset)));details.append(list);byId('collection-summary').append(details);}
 const metrics=byId('metrics');clear(metrics);for(const [key,value] of [['papers',papers.length],['sources',papers.reduce((n,p)=>n+arr(p.sources).length,0)],['claims',papers.reduce((n,p)=>n+arr(p.claims).length,0)]]){const metric=node('div',null,'metric');metric.append(node('b',value),node('span',t(key)));metrics.append(metric);}
 clear(byId('paper-tabs'));papers.forEach((paper,index)=>{const button=original('button',String(index+1).padStart(2,'0')+' / '+(txt(paper.title)||txt(paper.paper_id)||t('unknown')),'paper-tab');button.type='button';button.setAttribute('aria-controls','paper-layout');button.addEventListener('click',()=>selectPaper(index));byId('paper-tabs').append(button);});
 if(papers.length)selectPaper(currentIndex,false);else{byId('paper-layout').hidden=true;byId('no-papers').hidden=false;}
}
for(const [code,name] of Object.entries(LANGUAGES)){const option=original('option',name);option.value=code;option.lang=code;byId('ui-language').append(option);}
byId('ui-language').value=language;byId('ui-language').addEventListener('change',()=>{const selected=byId('ui-language').value;if(Object.hasOwn(I18N,selected)){language=selected;renderUI();}});
byId('search').addEventListener('input',renderClaims);byId('verdict-filter').addEventListener('change',renderClaims);renderUI();
</script></body></html>
'''
