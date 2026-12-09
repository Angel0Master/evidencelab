"""Re-apply EvidenceLab's deterministic rules to an existing output, without any API call.

    python -m evidencelab.rerender reports-final-council --output reports-final-council-v2

Recomputes: independent-reproduction scope (row threshold), council adjudication from the stored
objections, confidence calibration, collection summary and every rendered view. The model outputs are
not regenerated; only rules that do not depend on the model are re-applied. Input is never modified.
"""
import argparse
import copy
import json
from pathlib import Path
import shutil

from .academic import render_academic_html, render_docx
from .analysis import rescope_dossier
from .cli import collection_summary, markdown, summary_markdown
from .council import adjudicate
from .dashboard import render_dashboard
from .review import calibrate_confidence


def rerender(source: Path, target: Path) -> dict:
    collection = json.loads((source / 'collection.json').read_text(encoding='utf-8'))
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target)
    papers = []
    for original in collection['papers']:
        dossier = copy.deepcopy(original)
        changed = rescope_dossier(dossier)
        if changed:
            dossier['limitations'].append(f"Reglas deterministas reaplicadas: {', '.join(changed)} reclasificados como aritmética (tabla resumen).")
        council = dossier.get('council')
        if council and council.get('objections'):
            # Undo nothing: adjudication only lowers verdicts, so re-running it on stored objections is safe.
            new_changes = adjudicate(dossier, council['objections'], dossier['checks'])
            for change in new_changes:
                dossier['limitations'].append(f"Consejo crítico: {change['claim_id']} pasó de {change['from']} a {change['to']} ({change['perspectives']}) al reaplicar las reglas.")
            council['changes'] = council.get('changes', []) + new_changes
        calibrate_confidence(dossier)
        folder = target / (dossier['exports']['academic_html'].split('/')[0] if dossier.get('exports') else dossier['paper_id'])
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
    return collection


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Reaplicar reglas deterministas a una salida existente (sin API)')
    parser.add_argument('input', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.input.resolve() == args.output.resolve():
        parser.error('La salida debe ser una carpeta distinta de la entrada')
    rerender(args.input.resolve(), args.output.resolve())
    print(f'Listo: {args.output.resolve() / "index.html"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
