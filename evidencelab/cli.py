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
        for ev in c.get('evidence', []):
            lines.append('\n> ' + safe(ev['quote']).replace('\n', '\n> ') + f" ({ev['source_id']})")
    if not d['claims']:
        lines.append('\nPendiente: no se emiten veredictos científicos en modo inventario.')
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
              'Fuentes: ' + ', '.join(rec.get('citations', [])), '', '## Limitaciones y cobertura']
    lines += ['- ' + safe(v) for v in d['limitations']]
    lines += ['', '## Detalles de ejecución', '```json', json.dumps(d['run'], ensure_ascii=False, indent=2), '```', '', '## Registro de fuentes']
    for source in d['sources']:
        lines += ['', f"<a id=\"{source['id']}\"></a>", f"### {source['id']}",
                  f"{safe(source['paper_id'])} · {safe(source['file'])} · {safe(source['location'])}", '',
                  '~~~~~~text', safe(source['text']).replace('~~~~~~', '~ ~ ~ ~ ~ ~'), '~~~~~~']
    return '\n'.join(lines) + '\n'


def collection_summary(papers: list) -> dict:
    hashes = defaultdict(list)
    for paper in papers:
        for asset in paper['assets']:
            if asset.get('sha256') and asset.get('bytes', 0) > 0 and asset['file'].lower().endswith(('.csv', '.xlsx', '.xls', '.rda', '.rds')):
                hashes[asset['sha256']].append({'paper_id': paper['paper_id'], 'file': asset['file']})
    shared = [{'sha256': digest, 'files': items} for digest, items in hashes.items()
              if len({item['paper_id'] for item in items}) > 1]
    return {'text': f'{len(papers)} dossiers generados. Coincidencias de archivos de datos detectadas por SHA-256: {len(shared)}. La coincidencia binaria no prueba independencia ni identidad de cohortes. No se evaluaron conflictos científicos entre artículos; no se infiere su ausencia.',
            'shared_assets': shared, 'limitations': ['Conflictos entre estudios y reutilización parcial de cohortes requieren análisis semántico adicional.',
            'Se necesitan datos originales, métodos ejecutables y revisión visual para las comprobaciones que exceden el material extraído.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description='EvidenceLab — revisión trazable de carpetas de papers')
    parser.add_argument('input', type=Path, help='Carpeta de un paper o colección extraída')
    parser.add_argument('--output', type=Path, default=Path('reports'))
    parser.add_argument('--mode', choices=['inventory', 'ai'], default='inventory')
    parser.add_argument('--provider', choices=sorted(PROVIDERS), default='gemini', help='Proveedor del modo ai; la clave se lee de GEMINI_API_KEY, OPENAI_API_KEY o ANTHROPIC_API_KEY')
    parser.add_argument('--model', help='ID exacto del modelo del proveedor; obligatorio en modo ai')
    parser.add_argument('--language', choices=sorted(LANGUAGES), default='es', help='Idioma solicitado a IA y etiquetas del dossier; no traduce fuentes originales')
    parser.add_argument('--docx', action='store_true', help='Exportar Word académico (requiere python-docx)')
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
        calls = [dossier['run'].get('usage', {}), dossier['run'].get('analysis', {}).get('usage', {})]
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
    (output / 'collection-summary.md').write_text('# Resumen de colección\n\n' + collection['summary']['text'] + '\n\n' +
        '\n'.join('- '+v for v in collection['summary']['limitations']) + '\n\n## Archivos idénticos\n\n```json\n' +
        json.dumps(collection['summary']['shared_assets'], ensure_ascii=False, indent=2) + '\n```\n', encoding='utf-8')
    render_dashboard(collection, output / 'index.html')
    print(f"Listo: {len(papers)} dossiers · {collection['run']['elapsed_seconds']} s · {output / 'index.html'}")
    return 0
