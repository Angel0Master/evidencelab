"""One-command collection runner. Offline output is deliberately a pre-review."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import time

from . import __version__
from .checks import run_checks
from .ingest import ingest_paper
from .resources import discover_resources, resource_check
from .analysis import reproduce_analyses
from .council import run_council
from .review import PROVIDERS, api_key, request_review
from .dashboard import render_dashboard
from .academic import LANGUAGES, render_academic_html, render_docx


def discover(root: Path) -> list[Path]:
    root = root.resolve()
    if (root / 'paper.pdf').is_file():
        return [root]
    return sorted({p.parent for p in root.rglob('paper.pdf')
                   if not p.is_symlink() and p.resolve().is_relative_to(root)
                   and not any(part.startswith('.') for part in p.relative_to(root).parts)})


def baseline(inv: dict, checks: list) -> dict:
    return {**inv, 'summary': 'Pre-revisión local: fuentes indexadas y comprobaciones aritméticas cuando son aplicables. No se han extraído ni juzgado las afirmaciones científicas con un modelo. Este resultado NO es una revisión completa para entregar al concurso.',
            'claims': [], 'checks': checks, 'reporting_gaps': {'documented': [], 'missing': []},
            'questions': [], 'recommendation': {'decision': None, 'confidence': 'not_assessed',
            'rationale': 'Pendiente de revisión científica; no corresponde recomendar aceptación o rechazo con un inventario.'},
            'mode': 'inventory', 'review_status': 'not_assessed',
            'limitations': inv['limitations'] + ['No se ejecuta código suministrado ni se inspeccionan visualmente figuras. La extracción de tablas no reproduce los análisis originales.'], 'run': {}}


def markdown(d: dict) -> str:
    # Embedded source text is fenced and never executed.
    def safe(value):
        return str(value).replace('<', '&lt;').replace('>', '&gt;')
    lines = [f"# {safe(d['title'])}", '', f"Paper ID: `{d['paper_id']}`", '',
             f"**Estado: {d['review_status']} · modo: {d['mode']}**", '', '## Resumen', '', safe(d['summary']), '', '## Afirmaciones y evidencia']
    for c in d['claims']:
        lines.extend(['', f"### {c['id']} — {safe(c['text'])}", f"**{c['verdict']}**", '', safe(c['rationale']),
                      '', 'Fuentes: ' + ', '.join(f"[{r}](#{r})" for r in c['citations'])])
        strength = c.get('claim_strength')
        if strength:
            warn = ' ⚠ la redacción excede la evidencia' if strength.get('overstates_evidence') else ''
            lines.append(f"\n_Fuerza de la afirmación: {strength['certainty']}{warn}. {safe(strength['note'])}_")
        for ev in c.get('evidence', []):
            lines.append('\n> ' + safe(ev['quote']).replace('\n', '\n> ') + f" ({ev['source_id']})")
    if not d['claims']:
        lines.append('\nPendiente: no se emiten veredictos científicos en modo inventario.')
    lines += ['', '## Función retórica de las citas', '',
              '_Describe cómo el texto usa sus referencias; no determina la verdad ni las intenciones del autor._']
    for ctx in d.get('citation_contexts', []):
        lines.append(f"\n- **{ctx['role']} · {ctx['stance']} · certeza {ctx['certainty']}**: {safe(ctx['explanation'])}\n"
                     f"  > {safe(ctx['quote'])} ([{ctx['source_id']}](#{ctx['source_id']}))")
    if not d.get('citation_contexts'):
        lines.append('\nNo evaluada en este dossier.')
    lines += ['', '## Recursos externos citados (no consultados)', '',
              '| Tipo | Identificador | Archivo | Ubicación | Estado |', '|---|---|---|---|---|']
    for r in d.get('external_resources', []):
        lines.append(f"| {r['type']} | {safe(r['identifier']).replace('|', '%7C')} | {safe(r['file'])} | {safe(r['location'])} | {r['status']} |")
    if not d.get('external_resources'):
        lines.append('| — | Ninguno detectado en el texto extraído | | | |')
    lines += ['', '## Comprobación de datos y código']
    for check in d['checks']:
        lines.extend(['', f"- **{safe(check['name'])}** ({check['status']}): {safe(check['details'])}",
                      '  Fuentes: ' + ', '.join(f"[{r}](#{r})" for r in check['citations'])])
    if not d['checks']:
        lines.append('No se aplicaron comprobaciones aritméticas especializadas.')
    for key, title in [('documented', 'Problemas documentados'), ('missing', 'Información faltante')]:
        lines += ['', f'## {title}']
        for item in d['reporting_gaps'][key]:
            lines.append(f"- {safe(item['text'])} — " + ', '.join(item['citations']))
        if not d['reporting_gaps'][key]:
            lines.append('Ninguno evaluado/documentado; no significa que no existan.')
    lines += ['', '## Preguntas para los autores']
    for item in d['questions']:
        lines.append(f"- {safe(item['text'])} — " + ', '.join(item['citations']))
    rec = d['recommendation']
    lines += ['', '## Recomendación', f"{rec['decision'] or 'Pendiente'} · confianza: {rec['confidence']}",
              *( [f"_{safe(rec['confidence_adjustment'])}_"] if rec.get('confidence_adjustment') else [] ), safe(rec['rationale']),
              'Fuentes: ' + ', '.join(rec.get('citations', []))]
    council = d.get('council')
    if council is not None:
        lines += ['', '## Debate del consejo crítico', '',
                  '_Cuatro perspectivas (métodos, estadística, lógica, citas) desafían los veredictos. Cada objeción cita la fuente '
                  'literalmente. Un código determinista decide: el consejo puede rebajar un veredicto, nunca elevarlo._']
        for o in council.get('objections', []):
            quotes = '; '.join(f"«{safe(e['quote'])}» ([{e['source_id']}](#{e['source_id']}))" for e in o['evidence'])
            rejected = ' — _rechazada: la crítica no puede elevar un veredicto_' if o.get('rejected_upgrade') else ''
            lines.append(f"\n- **{o['claim_id']} · {o['perspective']} · {o['severity']}** (propone {o['proposed_verdict']}){rejected}: "
                         f"{safe(o['objection'])}\n  Evidencia: {quotes}")
        if not council.get('objections'):
            lines.append('\nEl consejo no planteó objeciones con evidencia verificable.')
        for c in council.get('changes', []):
            lines.append(f"\n**Decisión:** {c['claim_id']} pasó de {c['from']} a {c['to']} ({c['perspectives']}).")
        if council.get('dropped'):
            lines.append(f"\n_{len(council['dropped'])} objeciones descartadas por no citar evidencia literal o por formato inválido._")
    lines += ['', '## Limitaciones y cobertura']
    lines += ['- ' + safe(v) for v in d['limitations']]
    lines += ['', '## Detalles de ejecución', '```json', json.dumps(d['run'], ensure_ascii=False, indent=2), '```', '', '## Registro de fuentes']
    for source in d['sources']:
        lines += ['', f"<a id=\"{source['id']}\"></a>", f"### {source['id']}",
                  f"{safe(source['paper_id'])} · {safe(source['file'])} · {safe(source['location'])}", '',
                  '~~~~~~text', safe(source['text']).replace('~~~~~~', '~ ~ ~ ~ ~ ~'), '~~~~~~']
    return '\n'.join(lines) + '\n'


COHORT_TERMS = ['Framingham', 'UK Biobank', 'ROSMAP', 'Religious Orders Study', 'Rush Memory and Aging', 'TCGA',
                'The Cancer Genome Atlas', 'NHANES', 'ADNI', 'GTEx', 'gnomAD', '1000 Genomes', 'HapMap', 'WTCCC',
                'DIAGRAM', "Nurses' Health Study", 'ARIC', 'MESA', 'Rotterdam Study']


def collection_summary(papers: list) -> dict:
    """Deterministic cross-paper synthesis from the dossiers: verdicts, shared data, evidence still needed.

    Only facts already present (with citations) in the dossiers are aggregated; nothing new is inferred.
    """
    hashes = defaultdict(list)
    for paper in papers:
        for asset in paper['assets']:
            if asset.get('sha256') and (asset.get('bytes') or 0) > 0 and asset['file'].lower().endswith(('.csv', '.xlsx', '.xls', '.rda', '.rds', '.tsv')):
                hashes[asset['sha256']].append({'paper_id': paper['paper_id'], 'file': asset['file']})
    shared = [{'sha256': digest, 'files': items} for digest, items in hashes.items()
              if len({item['paper_id'] for item in items}) > 1]
    # Same external dataset/repository identifier cited by more than one paper.
    by_identifier = defaultdict(list)
    for paper in papers:
        for res in paper.get('external_resources', []):
            if res['type'] in ('dataset', 'code', 'registry'):
                by_identifier[res['identifier'].lower().rstrip('/')].append(
                    {'paper_id': paper['paper_id'], 'identifier': res['identifier'], 'file': res['file'], 'location': res['location']})
    shared_resources = [{'identifier': items[0]['identifier'], 'citations': items} for items in by_identifier.values()
                        if len({i['paper_id'] for i in items}) > 1]
    # Named cohorts mentioned in more than one paper's PDF text (a lead for possible sample overlap, not proof).
    cohorts = []
    for term in COHORT_TERMS:
        hits = []
        for paper in papers:
            for src in paper.get('sources', []):
                if src.get('kind') == 'pdf' and term.lower() in src.get('text', '').lower():
                    hits.append({'paper_id': paper['paper_id'], 'file': src['file'], 'location': src['location']})
                    break
        if len({h['paper_id'] for h in hits}) > 1:
            cohorts.append({'cohort': term, 'citations': hits})
    table, needed, contradicted, failed = [], [], [], []
    for paper in papers:
        counts = defaultdict(int)
        for claim in paper.get('claims', []):
            counts[claim['verdict']] += 1
            if claim['verdict'] == 'Contradicted':
                contradicted.append({'paper_id': paper['paper_id'], 'claim': claim['text'], 'citations': claim.get('citations', [])})
            if claim['verdict'] == 'Verified':
                continue  # evidence already sufficient; only list what unverified claims still need
            for item in (claim.get('verification_plan') or {}).get('data_needed', [])[:2]:
                needed.append({'paper_id': paper['paper_id'], 'claim_id': claim['id'], 'data_needed': item})
        reproductions = [c for c in paper.get('checks', []) if c['id'].startswith('analysis-')]
        failed += [{'paper_id': paper['paper_id'], 'check': c['name'], 'details': c['details'][:240]}
                   for c in reproductions if c['status'] == 'failed']
        rec = paper.get('recommendation', {})
        table.append({'paper_id': paper['paper_id'], 'status': paper.get('review_status'),
                      'verified': counts['Verified'], 'contradicted': counts['Contradicted'],
                      'cannot_be_assessed': counts['Cannot be assessed'],
                      'reproductions_passed': sum(c['status'] == 'passed' for c in reproductions),
                      'independent': sum(c['status'] == 'passed' and c.get('scope') == 'independent_reproduction' for c in reproductions),
                      'reproductions_failed': sum(c['status'] == 'failed' for c in reproductions),
                      'decision': rec.get('decision'), 'confidence': rec.get('confidence')})
    total = defaultdict(int)
    for row in table:
        for key in ('verified', 'contradicted', 'cannot_be_assessed', 'reproductions_passed', 'independent'):
            total[key] += row[key]
    text = (f"{len(papers)} artículos revisados de forma independiente. Afirmaciones: {total['verified']} Verified, "
            f"{total['contradicted']} Contradicted, {total['cannot_be_assessed']} Cannot be assessed; "
            f"{total['reproductions_passed']} cálculos rehechos con éxito a partir de los datos, de los cuales "
            f"{total['independent']} son reproducciones independientes sobre datos a nivel de muestra y el resto "
            "comprobaciones aritméticas sobre tablas resumen. "
            f"Datos compartidos: {len(shared)} archivos idénticos (SHA-256) y {len(shared_resources)} conjuntos de datos o "
            f"repositorios citados por más de un artículo; {len(cohorts)} cohortes nombradas en más de un artículo. "
            + ('No se detectaron hallazgos contradictorios entre artículos dentro de lo comprobado; '
               'como los artículos abordan preguntas distintas, la ausencia de conflicto no se interpreta como confirmación mutua.'
               if not contradicted else f'{len(contradicted)} afirmaciones contradichas requieren atención (ver tabla).'))
    return {'text': text, 'table': table, 'shared_assets': shared, 'shared_resources': shared_resources,
            'shared_cohorts': cohorts, 'contradicted_claims': contradicted, 'failed_reproductions': failed,
            'further_evidence_needed': needed,
            'limitations': ['Conflictos entre estudios: solo se comparan los veredictos y datos extraídos; no se evaluó la compatibilidad científica de resultados de distintas preguntas.',
                            'Una cohorte nombrada en dos artículos sugiere posible solapamiento de muestras; confirmarlo requiere los identificadores de participantes.']}


def summary_markdown(summary: dict) -> str:
    lines = ['# Resumen de la colección', '', summary['text'], '', '## Veredictos por artículo', '',
             '| Artículo | Verified | Contradicted | Cannot be assessed | Análisis rehechos (ok/fallidos) | Recomendación |',
             '|---|---:|---:|---:|---:|---|']
    for r in summary['table']:
        lines.append(f"| {r['paper_id']} | {r['verified']} | {r['contradicted']} | {r['cannot_be_assessed']} | "
                     f"{r['reproductions_passed']}/{r['reproductions_failed']} | {r['decision'] or 'Pendiente'} ({r['confidence']}) |")
    lines += ['', '## Hallazgos en conflicto', '']
    lines += [f"- {c['paper_id']}: {c['claim']} — fuentes {', '.join(c['citations'])}" for c in summary['contradicted_claims']] or \
             ['Ninguna afirmación quedó como Contradicted. Los artículos responden preguntas distintas; no se infiere confirmación mutua.']
    if summary['failed_reproductions']:
        lines += ['', 'Reproducciones que no coincidieron (pueden deberse a la reconstrucción del análisis):', '']
        lines += [f"- {f['paper_id']}: {f['check']}. {f['details']}" for f in summary['failed_reproductions']]
    lines += ['', '## Estudios que comparten datos', '']
    shared_lines = [f"- Archivo idéntico (SHA-256 {s['sha256'][:12]}…): " + '; '.join(f"{i['paper_id']}/{i['file']}" for i in s['files']) for s in summary['shared_assets']]
    shared_lines += [f"- Recurso {s['identifier']}: " + '; '.join(f"{i['paper_id']} ({i['file']}, {i['location']})" for i in s['citations']) for s in summary['shared_resources']]
    shared_lines += [f"- Cohorte «{c['cohort']}» nombrada en: " + '; '.join(f"{i['paper_id']} ({i['file']}, {i['location']})" for i in c['citations']) for c in summary['shared_cohorts']]
    lines += shared_lines or ['No se detectaron archivos idénticos, repositorios comunes ni cohortes nombradas en más de un artículo.']
    lines += ['', '## Evidencia adicional necesaria', '']
    lines += [f"- {n['paper_id']} ({n['claim_id']}): {n['data_needed']}" for n in summary['further_evidence_needed']] or ['No registrada.']
    lines += ['', '## Límites', ''] + [f'- {v}' for v in summary['limitations']]
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description='EvidenceLab — revisión trazable de carpetas de papers')
    parser.add_argument('input', type=Path, help='Carpeta de un paper o colección extraída')
    parser.add_argument('--output', type=Path, default=Path('reports'))
    parser.add_argument('--mode', choices=['inventory', 'ai'], default='inventory')
    parser.add_argument('--provider', choices=sorted(PROVIDERS), default='gemini', help='Proveedor del modo ai; la clave se lee de GEMINI_API_KEY, OPENAI_API_KEY o ANTHROPIC_API_KEY')
    parser.add_argument('--model', help='ID exacto del modelo del proveedor; obligatorio en modo ai')
    parser.add_argument('--language', choices=sorted(LANGUAGES), default='es', help='Idioma solicitado a IA y etiquetas del dossier; no traduce fuentes originales')
    parser.add_argument('--docx', action='store_true', help='Exportar Word académico (requiere python-docx)')
    parser.add_argument('--no-council', action='store_true', help='Omitir el consejo crítico (una llamada menos por artículo)')
    parser.add_argument('--council-model', help='Modelo distinto para el consejo crítico (por defecto, el mismo --model)')
    parser.add_argument('--max-source-chars', type=int, default=100000)
    parser.add_argument('--input-usd-per-million', type=float)
    parser.add_argument('--output-usd-per-million', type=float)
    args = parser.parse_args(argv)
    if args.docx:
        try:
            import docx
        except ImportError:
            parser.error('--docx requiere python-docx instalado; HTML académico funciona sin él')
    if not args.input.is_dir():
        parser.error('La carpeta de entrada no existe. Extrae el ZIP primero.')
    if args.mode == 'ai' and not args.model:
        parser.error('--mode ai requiere --model explícito; no se elige un modelo silenciosamente.')
    if not 1000 <= args.max_source_chars <= 500000:
        parser.error('--max-source-chars debe estar entre 1000 y 500000')
    for rate in [args.input_usd_per_million, args.output_usd_per_million]:
        if rate is not None and (rate < 0 or rate != rate or rate == float('inf')):
            parser.error('Las tarifas deben ser finitas y no negativas')
    folders = discover(args.input)
    if not folders:
        parser.error('No se encontraron carpetas con paper.pdf')
    if len({p.name for p in folders}) != len(folders):
        parser.error('Los nombres de carpetas de papers deben ser únicos')
    output = args.output.resolve()
    for folder in folders:
        if output == folder.resolve() or output.is_relative_to(folder.resolve()):
            parser.error('La salida debe estar fuera de las carpetas de los papers para no alterar las fuentes')
    if args.mode == 'ai':
        variable, name = PROVIDERS[args.provider]
        if not api_key(args.provider):
            parser.error(f'Configura {variable} localmente, sin compartirla, o usa --mode inventory')
        print(f'Modo IA: se enviarán extractos de los archivos a {name} ({args.model}); puede generar costes.', flush=True)
    output.mkdir(parents=True, exist_ok=True)
    papers = []
    started = time.perf_counter()
    for folder in folders:
        print(f'Procesando {folder.name}...', flush=True)
        start = time.perf_counter()
        try:
            inventory = ingest_paper(folder)
            resources = discover_resources(inventory)
            dossier = baseline(inventory, run_checks(folder, inventory) + [resource_check(resources)])
            dossier['external_resources'] = resources
            if args.mode == 'ai':
                # Step 1: redo quantitative analyses on the full data files (restricted execution).
                try:
                    analysis_checks, analysis_meta = reproduce_analyses(folder, inventory, args.provider, args.model, args.language)
                    dossier['checks'].extend(analysis_checks)
                    dossier['run']['analysis'] = analysis_meta
                    if analysis_meta.get('validation_error'):
                        dossier['limitations'].append(f"Agente de reproducción sin resultados válidos: {analysis_meta['validation_error']}")
                except Exception as exc:
                    detail = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
                    dossier['limitations'].append(f'Agente de reproducción no completado ({detail}); la revisión continúa sin esos cálculos.')
                # Step 2: review claims with all checks, including reproductions, as evidence.
                try:
                    review, meta = request_review(inventory, dossier['checks'], args.model, args.max_source_chars,
                                                 args.input_usd_per_million, args.output_usd_per_million, output_language=args.language,
                                                 provider=args.provider)
                    dossier['run'].update(meta)
                    if review:
                        dossier.update(review)
                        dossier['mode'] = 'ai'; dossier['review_status'] = 'model_review_unconfirmed'
                        dossier['limitations'].append('Citas y citas textuales validadas mecánicamente; el respaldo semántico y los veredictos requieren revisión humana.')
                        for item in review.get('validation_dropped', []):
                            dossier['limitations'].append(f"Descartado por validación ({item['section']} {item['item']}): {item['reason']}. No se incluye en el dossier.")
                        dossier['limitations'].append(json.dumps(meta['coverage'], ensure_ascii=False))
                        if not dossier.get('citation_contexts'):
                            dossier['limitations'].append('El modelo no aportó un análisis retórico válido de las citas.')
                        # Step 3: critical council challenges the verdicts; deterministic adjudication.
                        if not args.no_council:
                            try:
                                council, council_meta = run_council(inventory, dossier['checks'], dossier, args.provider,
                                                                    args.council_model or args.model, args.language)
                                dossier['council'] = council
                                dossier['run']['council'] = council_meta
                                if council_meta.get('validation_error'):
                                    dossier['limitations'].append(f"Consejo crítico sin resultado válido: {council_meta['validation_error']}")
                                for change in council['changes']:
                                    dossier['limitations'].append(f"Consejo crítico: {change['claim_id']} pasó de {change['from']} a {change['to']} ({change['perspectives']}).")
                            except Exception as exc:
                                detail = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
                                dossier['limitations'].append(f'Consejo crítico no completado ({detail}); se conserva la revisión sin él.')
                    else:
                        dossier['review_status'] = 'model_output_rejected'
                        dossier['limitations'].append('Respuesta del modelo rechazada: ' + meta.get('validation_error', 'formato inválido'))
                except Exception as exc:
                    dossier['review_status'] = 'model_failed'
                    # Our RuntimeError messages are built without credentials (status code only).
                    detail = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
                    dossier['limitations'].append(f'La revisión IA no se completó ({detail}); no se inventó una revisión sustituta.')
        except Exception as exc:
            dossier = baseline({'paper_id': folder.name, 'title': folder.name, 'sources': [], 'assets': [],
                                'limitations': [f'Ingesta fallida ({type(exc).__name__}); requiere diagnóstico.']}, [])
            dossier['review_status'] = 'ingestion_failed'
        dossier['run']['elapsed_seconds'] = round(time.perf_counter()-start, 3)
        dossier['run']['version'] = __version__
        dossier['run']['python'] = sys.version.split()[0]
        # Total per paper = analysis call + review call; unknown stays unknown, never guessed.
        calls = [dossier['run'].get('usage', {}), (dossier['run'].get('analysis') or {}).get('usage', {}),
                 (dossier['run'].get('council') or {}).get('usage', {})]
        totals = {k: sum((c.get(k) or 0) for c in calls) for k in ('input_tokens', 'output_tokens')}
        dossier['run']['total_tokens'] = totals
        if args.mode == 'inventory':
            dossier['run']['estimated_cost_usd'] = 0
        elif args.input_usd_per_million is not None and args.output_usd_per_million is not None:
            dossier['run']['estimated_cost_usd'] = round((totals['input_tokens'] * args.input_usd_per_million +
                                                          totals['output_tokens'] * args.output_usd_per_million) / 1e6, 6)
        else:
            dossier['run']['estimated_cost_usd'] = None
        dossier['run']['cost_scope'] = 'Solo API; excluye equipo y electricidad. Tarifa explícita del usuario si modo IA.'
        safe_name = re.sub(r'[^A-Za-z0-9_.-]', '_', folder.name)
        target = output / safe_name
        target.mkdir(exist_ok=True)
        dossier['output_language'] = args.language if dossier['mode'] == 'ai' else 'es'
        dossier['interface_language'] = args.language
        dossier['exports'] = {'academic_html': f'{safe_name}/dossier-academic.html'}
        render_academic_html(dossier, target / 'dossier-academic.html', args.language)
        if args.docx:
            render_docx(dossier, target / 'dossier.docx', args.language)
            dossier['exports']['docx'] = f'{safe_name}/dossier.docx'
        (target / 'dossier.json').write_text(json.dumps(dossier, ensure_ascii=False, indent=2), encoding='utf-8')
        (target / 'dossier.md').write_text(markdown(dossier), encoding='utf-8')
        papers.append(dossier)
    collection = {'name': 'EvidenceLab', 'generated_at': datetime.now(timezone.utc).isoformat(),
                  'mode': args.mode, 'papers': papers, 'summary': collection_summary(papers),
                  'run': {'elapsed_seconds': round(time.perf_counter()-started, 3), 'version': __version__}}
    (output / 'collection.json').write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding='utf-8')
    (output / 'collection-summary.md').write_text(summary_markdown(collection['summary']), encoding='utf-8')
    render_dashboard(collection, output / 'index.html')
    print(f"Listo: {len(papers)} dossiers · {collection['run']['elapsed_seconds']} s · {output / 'index.html'}")
    return 0
