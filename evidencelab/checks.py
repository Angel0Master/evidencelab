"""Deterministic checks. Passing a check is NOT verifying a paper."""
import csv
import math
from pathlib import Path


def run_checks(folder: Path, inventory: dict) -> list[dict]:
    checks = []
    sources = inventory['sources']
    for asset in inventory['assets']:
        rel = asset['file']
        if not rel.lower().endswith('.csv') or asset.get('details', {}).get('coverage') != 'full':
            continue
        path = folder / rel
        if path.is_symlink() or not path.resolve().is_relative_to(folder.resolve()):
            continue
        refs = [s['id'] for s in sources if s['file'] == rel]
        if not refs:
            continue
        try:
            with path.open(encoding='utf-8-sig', newline='') as stream:
                rows = list(csv.DictReader(stream))[:10000]
            if not rows:
                continue
            fields = list(rows[0])
            def add(name, status, details):
                checks.append({'id': f'check-{len(checks)+1}', 'name': name, 'status': status,
                               'details': details, 'citations': refs,
                               'scope': 'Supplied CSV only; not independent raw-data reproduction.'})
            if {'participants_at_risk', 'incident_diabetes_cases'} <= set(fields):
                counts = [(float(r['participants_at_risk']), float(r['incident_diabetes_cases'])) for r in rows]
                valid = all(math.isfinite(n) and math.isfinite(k) and n > 0 and 0 <= k <= n and n.is_integer() and k.is_integer() for n,k in counts)
                if valid:
                    n = sum(n for n,k in counts); k = sum(k for n,k in counts)
                    rates = [round(100*k/n, 4) for n,k in counts]
                    add('Incidencia recalculada desde conteos', 'passed',
                        f'{rel}: participantes={n:g}, casos={k:g}, incidencia total={100*k/n:.4f}%; por fila={rates}%. Fórmula: 100 × casos / participantes. No reproduce ajustes ni seguimiento individual.')
                else:
                    add('Validez de conteos', 'failed', f'{rel}: conteos no finitos, fraccionarios o fuera de rango.')
            if {'c_statistic_without_score', 'c_statistic_with_score'} <= set(fields):
                differences = []
                for row in rows:
                    a, b = float(row['c_statistic_without_score']), float(row['c_statistic_with_score'])
                    if not (math.isfinite(a) and math.isfinite(b) and 0 <= a <= 1 and 0 <= b <= 1):
                        raise ValueError('C-statistic outside [0,1]')
                    differences.append(f"{row.get('model', '?')}: {b-a:+.3f}")
                add('Diferencias de C-statistic', 'passed', f"{rel}: " + '; '.join(differences) + '. Resta aritmética de valores publicados; no recalcula AUC ni significancia.')
            freq_cols = [f for f in fields if f and f.endswith('_frequency')]
            if 'allele' in fields and freq_cols:
                results = []
                invalid = False
                for col in freq_cols:
                    vals = [float(row[col]) for row in rows]
                    total = sum(vals)
                    invalid |= any(not math.isfinite(v) or not 0 <= v <= 1 for v in vals)
                    results.append(f'{col}: suma={total:.4f}')
                add('Suma descriptiva de frecuencias alélicas', 'failed' if invalid else 'info',
                    f'{rel}: ' + '; '.join(results) + '. Una suma distinta de 1 puede deberse al redondeo; no se etiqueta como contradicción. No se reconstruyen conteos enteros desde frecuencias redondeadas.')
        except Exception as exc:
            checks.append({'id': f'check-{len(checks)+1}', 'name': f'Lectura de {rel}', 'status': 'not_run',
                           'details': f'No se pudo completar el cálculo ({type(exc).__name__}).', 'citations': refs})
    return checks
