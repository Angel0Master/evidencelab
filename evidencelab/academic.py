"""Academic exports: APA-inspired layout, never invented bibliographic metadata.

Technical provenance supplements author-date citations; it does not replace them.
"""
from html import escape
import json
from pathlib import Path
import re

LANGUAGES = {'es':'Español','en':'English','fr':'Français','pt':'Português','de':'Deutsch','it':'Italiano','ar':'العربية','zh':'中文','ja':'日本語','ko':'한국어','ru':'Русский','hi':'हिन्दी'}
KEYS = ['review','summary','claims','checks','documented','missing','questions','recommendation','rhetoric','limits','references','sources','pending','print','notice','language_note']
TRANSLATIONS = {
'es':['Dossier de revisión','Resumen','Afirmaciones principales y evidencia','Comprobación de datos y código','Problemas documentados','Información faltante','Preguntas para los autores','Recomendación','Función retórica de las citas','Limitaciones y cobertura','Referencias bibliográficas','Registro técnico de fuentes','No evaluado','Imprimir / guardar PDF','Formato académico basado en APA 7. Los metadatos bibliográficos incompletos se indican; no se inventan autores ni fechas.','La interfaz cambia de idioma; las citas originales y el contenido ya generado no se traducen automáticamente.'],
'en':['Review dossier','Summary','Main claims and evidence','Data and code checks','Documented issues','Missing information','Questions for authors','Recommendation','Rhetorical function of citations','Limitations and coverage','Bibliographic references','Technical source register','Not assessed','Print / save PDF','Academic layout based on APA 7. Missing bibliographic metadata is disclosed; authors and dates are never invented.','Changing interface language does not automatically translate original quotations or previously generated content.'],
'fr':['Dossier de révision','Résumé','Affirmations et preuves','Vérification des données et du code','Problèmes documentés','Informations manquantes','Questions aux auteurs','Recommandation','Fonction rhétorique des citations','Limites et couverture','Références bibliographiques','Registre technique des sources','Non évalué','Imprimer / enregistrer PDF','Présentation fondée sur APA 7. Les métadonnées manquantes sont signalées; aucun auteur ni date ne sont inventés.','La langue de l’interface ne traduit pas automatiquement les citations originales ni le contenu déjà généré.'],
'pt':['Dossiê de revisão','Resumo','Afirmações e evidências','Verificação de dados e código','Problemas documentados','Informações ausentes','Perguntas aos autores','Recomendação','Função retórica das citações','Limitações e cobertura','Referências bibliográficas','Registro técnico de fontes','Não avaliado','Imprimir / salvar PDF','Apresentação baseada na APA 7. Metadados ausentes são indicados; autores e datas não são inventados.','O idioma da interface não traduz automaticamente citações originais nem conteúdo já gerado.'],
'de':['Prüfdossier','Zusammenfassung','Kernaussagen und Belege','Daten- und Codeprüfung','Dokumentierte Probleme','Fehlende Informationen','Fragen an die Autoren','Empfehlung','Rhetorische Funktion von Zitaten','Grenzen und Abdeckung','Literaturverzeichnis','Technisches Quellenregister','Nicht bewertet','Drucken / PDF speichern','Darstellung nach APA 7. Fehlende Metadaten werden ausgewiesen; Autoren und Daten werden nicht erfunden.','Die Oberflächensprache übersetzt Originalzitate und vorhandene Inhalte nicht automatisch.'],
'it':['Dossier di revisione','Sintesi','Affermazioni e prove','Verifica di dati e codice','Problemi documentati','Informazioni mancanti','Domande agli autori','Raccomandazione','Funzione retorica delle citazioni','Limiti e copertura','Riferimenti bibliografici','Registro tecnico delle fonti','Non valutato','Stampa / salva PDF','Presentazione basata su APA 7. I metadati mancanti sono indicati; autori e date non sono inventati.','La lingua dell’interfaccia non traduce automaticamente citazioni originali o contenuti già generati.'],
'ar':['ملف المراجعة','الملخص','الادعاءات الرئيسية والأدلة','فحص البيانات والشفرة','المشكلات الموثقة','المعلومات المفقودة','أسئلة للمؤلفين','التوصية','الوظيفة البلاغية للاستشهادات','القيود والتغطية','المراجع bibliographic'.replace('bibliographic','الببليوغرافية'),'سجل المصادر التقني','لم يُقيّم','طباعة / حفظ PDF','تنسيق أكاديمي مستند إلى APA 7. يُصرّح بالبيانات المرجعية الناقصة دون اختلاق مؤلفين أو تواريخ.','تغيير لغة الواجهة لا يترجم الاقتباسات الأصلية أو المحتوى المنشأ تلقائيًا.'],
'zh':['审查档案','摘要','主要论点与证据','数据与代码检查','已记录的问题','缺失信息','给作者的问题','建议','引文的修辞功能','限制与覆盖范围','参考文献','技术来源记录','未评估','打印 / 保存 PDF','依据 APA 7 的学术排版。缺失的书目信息会明确说明，不虚构作者或日期。','更改界面语言不会自动翻译原文引文或已生成的内容。'],
'ja':['査読記録','要約','主要な主張と証拠','データとコードの検証','記録された問題','不足情報','著者への質問','推奨','引用の修辞的機能','制限と対象範囲','参考文献','技術的出典記録','未評価','印刷 / PDF 保存','APA 第7版に基づく学術レイアウト。書誌情報の欠落を明示し、著者や日付を捏造しません。','表示言語を変更しても、原文の引用や生成済みの内容は自動翻訳されません。'],
'ko':['검토 보고서','요약','주요 주장과 근거','데이터 및 코드 검증','기록된 문제','누락 정보','저자에게 묻는 질문','권고','인용의 수사적 기능','한계 및 범위','참고문헌','기술 출처 기록','평가되지 않음','인쇄 / PDF 저장','APA 7판에 기반한 학술 형식입니다. 누락된 서지 정보를 명시하며 저자나 날짜를 만들지 않습니다.','표시 언어를 바꾸어도 원문 인용이나 기존 내용은 자동 번역되지 않습니다.'],
'ru':['Досье рецензии','Резюме','Основные утверждения и доказательства','Проверка данных и кода','Документированные проблемы','Недостающие сведения','Вопросы авторам','Рекомендация','Риторическая функция цитат','Ограничения и охват','Библиография','Технический реестр источников','Не оценено','Печать / сохранить PDF','Академическое оформление на основе APA 7. Пробелы в метаданных указаны; авторы и даты не выдумываются.','Изменение языка интерфейса не переводит исходные цитаты или ранее созданный текст автоматически.'],
'hi':['समीक्षा दस्तावेज़','सारांश','मुख्य दावे और साक्ष्य','डेटा और कोड की जाँच','दर्ज समस्याएँ','अनुपलब्ध जानकारी','लेखकों के लिए प्रश्न','अनुशंसा','उद्धरणों की आलंकारिक भूमिका','सीमाएँ और कवरेज','संदर्भ सूची','तकनीकी स्रोत रजिस्टर','मूल्यांकन नहीं हुआ','प्रिंट / PDF सहेजें','APA 7 पर आधारित अकादमिक प्रारूप। अनुपलब्ध संदर्भ जानकारी स्पष्ट की जाती है; लेखक या तिथि गढ़े नहीं जाते।','इंटरफ़ेस की भाषा बदलने से मूल उद्धरण या पहले से निर्मित सामग्री का स्वतः अनुवाद नहीं होता।']}


STATUS = {
    'es': {'not_assessed': 'Pre-revisión sin evaluación científica', 'model_review_unconfirmed': 'Revisión del modelo pendiente de confirmación humana',
           'model_output_rejected': 'Respuesta del modelo rechazada por validación', 'model_failed': 'Revisión del modelo no completada',
           'ingestion_failed': 'Lectura de archivos fallida', 'passed': 'Correcto', 'failed': 'Falló', 'not_run': 'No ejecutado', 'info': 'Informativo'},
    'en': {'not_assessed': 'Pre-review without scientific assessment', 'model_review_unconfirmed': 'Model review awaiting human confirmation',
           'model_output_rejected': 'Model output rejected by validation', 'model_failed': 'Model review not completed',
           'ingestion_failed': 'File ingestion failed', 'passed': 'Passed', 'failed': 'Failed', 'not_run': 'Not run', 'info': 'Informational'},
}


def status_label(code, language):
    """Readable label; other languages keep the stable code rather than a guessed translation."""
    return STATUS.get(language, {}).get(code, code)


def labels(language):
    if language not in LANGUAGES:
        raise ValueError('Unsupported language')
    return dict(zip(KEYS, TRANSLATIONS[language], strict=True))


def word_count(text, language='en'):
    # Conservative count for non-space-delimited scripts, NOT a linguistic tokenizer.
    return len(re.findall(r'[\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]|[^\W_]+', text, re.UNICODE)) if language in {'zh','ja','ko'} else len(text.split())


def _items(d, key):
    return d.get(key, []) if isinstance(d.get(key, []), list) else []


def source_label(source):
    return f"{source['paper_id']} · {source['file']} · {source['location']}"


def sections(d, language='es'):
    """Renderer-neutral blocks: kind,text; exact technical provenance always shown."""
    t = labels(language)
    by_id = {s['id']: s for s in d.get('sources', [])}
    def provenance(ids):
        return ' | '.join(source_label(by_id[sid]) if sid in by_id else f'UNRESOLVED: {sid}' for sid in ids)
    blocks = [('h1', t['summary']), ('abstract', d.get('summary', '')),
              ('h1', t['claims'])]
    if not d.get('claims'):
        blocks.append(('p', t['pending']))
    for index, claim in enumerate(d.get('claims', []), 1):
        # Required numbered claims are list items, never numbered APA headings.
        blocks += [('claim', f"{index}. {claim['text']}"), ('p', f"{claim['verdict']}: {claim['rationale']}")]
        if claim.get('evidence_scope'):
            blocks.append(('meta', 'evidence_scope: ' + claim['evidence_scope']))
        strength = claim.get('claim_strength')
        if strength:
            blocks.append(('meta', f"claim_strength: {strength['certainty']}"
                                   + (' · overstates_evidence' if strength.get('overstates_evidence') else '')
                                   + f" — {strength['note']}"))
        plan = claim.get('verification_plan')
        if plan:
            blocks.append(('meta', json.dumps(plan, ensure_ascii=False)))
        for evidence in claim.get('evidence', []):
            quote = evidence['quote']
            blocks.append(('quote_block' if word_count(quote, language) >= 40 else 'quote', quote))
            blocks.append(('provenance', provenance([evidence['source_id']])))
        blocks.append(('provenance', provenance(claim.get('citations', []))))
    blocks.append(('h1', t['checks']))
    for check in d.get('checks', []):
        blocks += [('h2', check['name']), ('p', f"{status_label(check['status'], language)}: {check['details']}"), ('provenance', provenance(check.get('citations', [])))]
    if not d.get('checks'):
        blocks.append(('p', t['pending']))
    for key in ['documented','missing']:
        blocks.append(('h1', t[key]))
        items = d.get('reporting_gaps', {}).get(key, [])
        for item in items:
            blocks += [('p', item['text']), ('provenance', provenance(item.get('citations', [])))]
        if not items:
            blocks.append(('p', t['pending']))
    blocks.append(('h1', t['questions']))
    for item in d.get('questions', []):
        blocks += [('p', item['text']), ('provenance', provenance(item.get('citations', [])))]
    if not d.get('questions'):
        blocks.append(('p', t['pending']))
    blocks.append(('h1', t['recommendation']))
    rec = d.get('recommendation', {})
    blocks += [('p', f"{rec.get('decision') or t['pending']} · {rec.get('confidence', '')}"),
               ('meta', rec.get('confidence_adjustment', '')), ('p', rec.get('rationale', '')), ('provenance', provenance(rec.get('citations', [])))]
    blocks.append(('h1', t['rhetoric']))
    for context in d.get('citation_contexts', []):
        blocks += [('quote_block' if word_count(context['quote'], language) >= 40 else 'quote', context['quote']),
                   ('provenance', provenance([context['source_id']])),
                   ('meta', ' / '.join(context.get(k, 'unclear') for k in ['role','stance','certainty'])),
                   ('p', context.get('explanation', ''))]
    if not d.get('citation_contexts'):
        blocks.append(('p', t['pending']))
    blocks.append(('h1', t['limits']))
    blocks.extend(('p', v) for v in d.get('limitations', []))
    blocks += [('h1', t['references']), ('p', t['notice'])]
    # No fabricated APA references: a separate technical register is explicit.
    # Author/date bibliography requires verified metadata; the prototype does not extract it.
    blocks.append(('p', {'es':'Referencias autor-fecha pendientes de metadatos bibliográficos revisados. El registro siguiente permite localizar evidencia, pero no sustituye una bibliografía APA completa.',
                        'en':'Author-date references await reviewed bibliographic metadata. The register below locates evidence but is not a complete APA bibliography.'}.get(language, 'Author-date bibliography: pending reviewed metadata. Technical provenance below is not a complete APA bibliography.')))
    blocks.append(('h1', t['sources']))
    cited = set()
    for claim in d.get('claims', []): cited.update(claim.get('citations', []))
    for check in d.get('checks', []): cited.update(check.get('citations', []))
    for context in d.get('citation_contexts', []):
        cited.add(context['source_id']); cited.update(context.get('citations', []))
    for category in ['documented','missing']:
        for item in d.get('reporting_gaps', {}).get(category, []): cited.update(item.get('citations', []))
    for item in d.get('questions', []): cited.update(item.get('citations', []))
    cited.update(rec.get('citations', []))
    if cited:
        for sid in sorted(cited):
            blocks.append(('reference', source_label(by_id[sid]) + '\n' + sid if sid in by_id else f'UNRESOLVED: {sid}'))
    else:
        blocks.append(('p', t['pending']))
    return [(kind, str(text)) for kind,text in blocks if text]


def render_academic_html(d, output: Path, language='es'):
    t = labels(language); direction = 'rtl' if language == 'ar' else 'ltr'
    content = []
    for kind, text in sections(d, language):
        value = escape(text)
        if kind == 'quote': value = '“' + value + '”'
        tag = {'h1':'h2','h2':'h3','quote_block':'blockquote'}.get(kind, 'p')
        content.append(f'<{tag} class="{kind}" dir="auto">{value}</{tag}>')
    html = f'''<!doctype html><html lang="{language}" dir="{direction}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{escape(d['title'])}</title><style>
@page {{size:letter; margin:1in; @top-right {{content:counter(page); font:11pt Arial;}}}}
*{{box-sizing:border-box}}body{{margin:0;background:#edf0f3;color:#182333;font-family:Arial,sans-serif;font-size:11pt;line-height:2;text-align:start}}
.toolbar{{font:14px/1.6 Arial,sans-serif;max-width:8.5in;margin:20px auto;padding:18px 24px;background:#15243a;color:white;border-radius:14px}}
button{{background:#a7efd7;color:#102a27;border:0;border-radius:8px;padding:10px 18px;cursor:pointer;font-weight:700}}
main{{max-width:8.5in;min-height:11in;margin:0 auto 32px;background:white;padding:1in;box-shadow:0 12px 45px #14223816}}
p,blockquote{{margin:0;overflow-wrap:anywhere}}p{{text-indent:.5in}}h1,h2,h3{{font-size:11pt;line-height:2;margin:0;font-weight:bold;break-after:avoid}}h1,h2{{text-align:center}}h3{{text-align:start}}.cover{{min-height:7.5in;display:flex;flex-direction:column;justify-content:center;break-after:page;text-align:center}}.cover p{{text-indent:0}}.abstract,.meta,.provenance,.claim,.quote{{text-indent:0}}.provenance{{font-size:10pt;color:#39465b;unicode-bidi:plaintext}}.reference{{padding-inline-start:.5in;text-indent:-.5in}}blockquote{{margin-inline-start:.5in;text-indent:0}}.quote_block{{white-space:pre-wrap}}.claim{{font-weight:bold;break-after:avoid}}.meta{{font-size:10pt;color:#39465b}}.cover h1{{margin-bottom:22pt}}
@media(max-width:700px){{main{{padding:28px 22px}}.toolbar{{margin:10px}}.cover{{min-height:60vh}}}}
@media print{{body{{background:white;color:black}}main{{padding:0;margin:0;max-width:none;box-shadow:none}}.toolbar{{display:none}}.cover{{min-height:8in}}.provenance,.meta{{color:black}}}}
</style></head><body><div class="toolbar"><button onclick="window.print()">{escape(t['print'])}</button><p style="text-indent:0">{escape(t['notice'])} {escape(t['language_note'])}</p></div>
<main><header class="cover"><h1 dir="auto">{escape(d['title'])}</h1><p>{escape(t['review'])}</p><p>EvidenceLab</p><p dir="auto">{escape(d['paper_id'])}</p><p>{escape(status_label(d.get('review_status','not_assessed'), language))}</p></header>{''.join(content)}</main></body></html>'''
    Path(output).write_text(html, encoding='utf-8')


def render_docx(d, output: Path, language='es'):
    """Optional python-docx export with real Word PAGE field, not fake pagination."""
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    t = labels(language)
    doc = Document(); section = doc.sections[0]
    section.page_width=Inches(8.5); section.page_height=Inches(11)
    section.top_margin=section.bottom_margin=section.left_margin=section.right_margin=Inches(1)
    section.header_distance=Inches(.5)
    styles = doc.styles
    for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Heading 4','Heading 5']:
        style = styles[name]; style.font.name='Arial'; style.font.size=Pt(11)
        style.paragraph_format.line_spacing=2
        style.paragraph_format.space_before=Pt(0); style.paragraph_format.space_after=Pt(0)
        style.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.RIGHT if language=='ar' else WD_ALIGN_PARAGRAPH.LEFT
        if name != 'Normal': style.font.bold=True
        if name in ['Heading 3','Heading 5']: style.font.italic=True
        if name in ['Heading 1','Title']: style.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
        if name in ['Heading 4','Heading 5']: style.paragraph_format.first_line_indent=Inches(.5)
    styles['Normal'].paragraph_format.first_line_indent=Inches(.5)
    if language=='ar':
        for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Heading 4','Heading 5']:
            bidi=OxmlElement('w:bidi'); styles[name].element.get_or_add_pPr().append(bidi)
    header=section.header.paragraphs[0]; header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.first_line_indent=Inches(0)
    field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); header._p.append(field)
    title=doc.add_paragraph(d['title'], 'Title'); title.paragraph_format.space_before=Pt(88)
    for text in [t['review'],'EvidenceLab',d['paper_id'],status_label(d.get('review_status','not_assessed'), language)]:
        p=doc.add_paragraph(text); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Inches(0)
    doc.add_page_break()
    for kind,text in sections(d, language):
        p=doc.add_paragraph(style={'h1':'Heading 1','h2':'Heading 2'}.get(kind,'Normal'))
        if kind=='quote': text='“'+text+'”'
        run=p.add_run(text)
        if kind in {'abstract','meta','provenance','claim','quote'}:
            p.paragraph_format.first_line_indent=Inches(0)
        if kind=='claim': run.bold=True
        if kind=='reference':
            p.paragraph_format.left_indent=Inches(.5); p.paragraph_format.first_line_indent=Inches(-.5)
        if kind=='quote_block':
            p.paragraph_format.left_indent=Inches(.5); p.paragraph_format.first_line_indent=Inches(0)
        if kind in {'provenance','meta'}:
            run.font.size=Pt(10)
        # Unicode is preserved; actual glyph coverage depends on installed fonts.
        lang=OxmlElement('w:lang'); lang.set(qn('w:val'),language); run._r.get_or_add_rPr().append(lang)
    doc.save(output)
