"""Apply the critical council to an existing EvidenceLab output, without redoing ingestion, reproduction or review.

    python -m evidencelab.recouncil reports-final --output reports-final-council --model gemini-3.6-flash

Useful when the council should use a different model than the reviewer, or when re-running the whole
pipeline would exceed an API quota. Writes a NEW output folder; the input folder is never modified.
"""
import argparse
import copy
import json
from pathlib import Path
import shutil

from .academic import render_academic_html, render_docx
from .cli import collection_summary, markdown, summary_markdown
from .council import run_council
from .dashboard import render_dashboard
from .review import PROVIDERS


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Aplicar el consejo crítico a una salida existente de EvidenceLab')
    parser.add_argument('input', type=Path, help='Carpeta con collection.json')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--provider', choices=sorted(PROVIDERS), default='gemini')
    parser.add_argument('--model', required=True)
    parser.add_argument('--input-usd-per-million', type=float)
    parser.add_argument('--output-usd-per-million', type=float)
    args = parser.parse_args(argv)
    source = args.input.resolve(); target = args.output.resolve()
    if source == target:
        parser.error('La salida debe ser una carpeta distinta de la entrada')
    collection = json.loads((source / 'collection.json').read_text(encoding='utf-8'))
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target)  # keeps .docx and other exports; dossiers are rewritten below
    papers = []
    for original in collection['papers']:
        dossier = copy.deepcopy(original)
        if dossier.get('mode') == 'ai' and dossier.get('claims'):
            print(f"Consejo crítico: {dossier['paper_id']}...", flush=True)
            try:
                council, meta = run_council(dossier, dossier['checks'], dossier, args.provider, args.model,
                                            dossier.get('output_language', 'es'))
                dossier['council'] = council
                dossier['run']['council'] = meta
                for change in council['changes']:
                    dossier['limitations'].append(f"Consejo crítico: {change['claim_id']} pasó de {change['from']} a {change['to']} ({change['perspectives']}).")
                if meta.get('validation_error'):
                    dossier['limitations'].append(f"Consejo crítico sin resultado válido: {meta['validation_error']}")
                usage = meta.get('usage') or {}
                totals = dossier['run'].setdefault('total_tokens', {'input_tokens': 0, 'output_tokens': 0})
                for key in ('input_tokens', 'output_tokens'):
                    totals[key] = (totals.get(key) or 0) + (usage.get(key) or 0)
                if args.input_usd_per_million is not None and args.output_usd_per_million is not None and dossier['run'].get('estimated_cost_usd') is not None:
                    dossier['run']['estimated_cost_usd'] = round(dossier['run']['estimated_cost_usd'] + (
                        (usage.get('input_tokens') or 0) * args.input_usd_per_million +
                        (usage.get('output_tokens') or 0) * args.output_usd_per_million) / 1e6, 6)
                dossier['limitations'].append(f"Consejo crítico ejecutado con {args.model} sobre una revisión de {dossier['run'].get('model_requested')}.")
            except Exception as exc:
                detail = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
                dossier['limitations'].append(f'Consejo crítico no completado ({detail}); se conserva la revisión sin él.')
        folder = target / dossier['exports']['academic_html'].split('/')[0] if dossier.get('exports') else target / dossier['paper_id']
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'dossier.json').write_text(json.dumps(dossier, ensure_ascii=False, indent=2), encoding='utf-8')
        (folder / 'dossier.md').write_text(markdown(dossier), encoding='utf-8')
        language = dossier.get('interface_language', 'es')
        render_academic_html(dossier, folder / 'dossier-academic.html', language)
        if (dossier.get('exports') or {}).get('docx'):
            render_docx(dossier, folder / 'dossier.docx', language)
        papers.append(dossier)
    collection['papers'] = papers
    collection['summary'] = collection_summary(papers)
    (target / 'collection.json').write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding='utf-8')
    (target / 'collection-summary.md').write_text(summary_markdown(collection['summary']), encoding='utf-8')
    render_dashboard(collection, target / 'index.html')
    print(f'Listo: {target / "index.html"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
