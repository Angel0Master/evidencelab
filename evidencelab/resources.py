"""Discover external resources the paper itself cites (rule 5(a)(ii)).

Deterministic and traceable: every identifier points to the source ID, file and
location where it appears. Discovery never contacts the network. Third-party
evaluation sites are flagged as prohibited (rule 5(b)), never fetched.
"""
import re
from urllib.parse import urlparse

# (type, label, regex, resolver template). Accessions are deliberately specific to
# avoid matching ordinary words; a match is a candidate, not proof of availability.
PATTERNS = [
    ('dataset', 'GEO series', r'\bGSE\d{3,8}\b', 'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={}'),
    ('dataset', 'SRA', r'\b[SED]R[APRX]\d{6,9}\b', 'https://www.ncbi.nlm.nih.gov/sra/{}'),
    ('dataset', 'BioProject', r'\bPRJ(?:NA|EB|DB)\d{4,9}\b', 'https://www.ncbi.nlm.nih.gov/bioproject/{}'),
    ('dataset', 'dbGaP', r'\bphs\d{6}(?:\.v\d+(?:\.p\d+)?)?\b', 'https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id={}'),
    ('dataset', 'ArrayExpress', r'\bE-[A-Z]{4}-\d{1,6}\b', 'https://www.ebi.ac.uk/biostudies/arrayexpress/studies/{}'),
    ('dataset', 'Synapse', r'\bsyn\d{6,9}\b', 'https://www.synapse.org/#!Synapse:{}'),
    ('dataset', 'PRIDE', r'\bPXD\d{6}\b', 'https://www.ebi.ac.uk/pride/archive/projects/{}'),
    ('dataset', 'EGA', r'\bEGA[SD]\d{11}\b', 'https://ega-archive.org/search/{}'),
    ('dataset', 'GenBank', r'\b(?:NM|NR|NC|NG|XM)_\d{6,9}(?:\.\d+)?\b', 'https://www.ncbi.nlm.nih.gov/nuccore/{}'),
    ('registry', 'ClinicalTrials.gov', r'\bNCT\d{8}\b', 'https://clinicaltrials.gov/study/{}'),
    ('doi', 'DOI', r'\b10\.\d{4,9}/[^\s"<>()\[\]{}]+', 'https://doi.org/{}'),
]
URL_RE = re.compile(r'https?://[^\s"<>()\[\]{}]+', re.I)
CODE_HOSTS = {'github.com', 'gitlab.com', 'bitbucket.org', 'codeocean.com', 'cran.r-project.org', 'bioconductor.org', 'pypi.org'}
DATA_HOSTS = {'zenodo.org', 'figshare.com', 'datadryad.org', 'osf.io', 'dataverse.harvard.edu', 'synapse.org',
              'ncbi.nlm.nih.gov', 'ebi.ac.uk', 'ega-archive.org', 'portal.gdc.cancer.gov', 'cbioportal.org'}
# Rule 5(b): third-party reviews, comments, corrections or post-publication evaluation are prohibited.
PROHIBITED_HOSTS = {'pubpeer.com', 'retractionwatch.com', 'publons.com', 'f1000research.com', 'sciety.org',
                    'hypothes.is', 'altmetric.com', 'scite.ai', 'reddit.com', 'twitter.com', 'x.com'}
SUPPLEMENT_HINT = re.compile(r'\b(supplementary|supporting information|data availability|code availability|available at|deposited)\b', re.I)


def _host(url: str) -> str:
    host = (urlparse(url).hostname or '').lower()
    return host[4:] if host.startswith('www.') else host


def _matches(host: str, allowed: set) -> bool:
    return any(host == h or host.endswith('.' + h) for h in allowed)


PAPER_COPY_HOSTS = {'pmc.ncbi.nlm.nih.gov', 'europepmc.org', 'pubmed.ncbi.nlm.nih.gov'}


def _clean(token: str) -> str:
    # PDF text often glues sentence punctuation to identifiers.
    return token.rstrip('.,;:\'"')


def _truncated(identifier: str, text: str, end: int) -> bool:
    """PDF line breaks split URLs/DOIs: a trailing hyphen or a glued word signals an incomplete identifier."""
    if identifier.endswith(('-', '#!Syn', '_')):  # a trailing '/' is valid in URLs
        return True
    path = urlparse(identifier).path if identifier.startswith('http') else ''
    # e.g. 'sciencemag.org/Downloaded' = URL glued to the next printed word.
    return bool(re.fullmatch(r'/[A-Z][a-z]+', path))


def discover_resources(inventory: dict) -> list[dict]:
    found, seen = [], {}
    for source in inventory.get('sources', []):
        if source.get('kind') not in {'pdf', 'text'}:
            continue  # spreadsheet cells are data, not citations of resources
        text = source.get('text', '')
        candidates = []
        for kind, label, pattern, resolver in PATTERNS:
            for match in re.finditer(pattern, text):
                identifier = _clean(match.group(0))
                candidates.append((kind, label, identifier, resolver.format(identifier), match.start()))
        for match in URL_RE.finditer(text):
            url = _clean(match.group(0)); host = _host(url)
            if _matches(host, PROHIBITED_HOSTS):
                kind, label = 'prohibited', 'Evaluación de terceros (regla 5b)'
            elif _matches(host, PAPER_COPY_HOSTS):
                kind, label = 'paper_copy', host
            elif _matches(host, CODE_HOSTS):
                kind, label = 'code', host
            elif _matches(host, DATA_HOSTS):
                kind, label = 'dataset', host
            elif host == 'doi.org' or host == 'dx.doi.org':
                continue  # captured by the DOI pattern
            else:
                kind, label = 'url', host
            candidates.append((kind, label, url, url, match.start()))
        for kind, label, identifier, url, position in candidates:
            key = identifier.lower()
            context = text[max(0, position-120):position+len(identifier)+60].replace('\n', ' ').strip()
            if key in seen:
                seen[key]['occurrences'].append(source['id'])
                continue
            if kind != 'prohibited' and _truncated(identifier, text, position + len(identifier)):
                kind = 'incomplete'
            item = {'id': f'res-{len(found)+1}', 'type': kind, 'label': label, 'identifier': identifier, 'url': url,
                    'source_id': source['id'], 'file': source['file'], 'location': source['location'],
                    'context': context, 'availability_statement': bool(SUPPLEMENT_HINT.search(context)),
                    'occurrences': [source['id']], 'status': 'prohibited_not_fetched' if kind == 'prohibited' else 'discovered_not_fetched'}
            seen[key] = item; found.append(item)
    return found


def resource_check(resources: list[dict]) -> dict | None:
    """Summarise discovery as an 'info' check so every existing view shows citations."""
    if not resources:
        return {'id': 'check-resources', 'name': 'Recursos externos citados por el artículo', 'status': 'info',
                'details': 'No se detectaron números de acceso, DOI, repositorios ni URL en el texto extraído. Puede deberse a la extracción del PDF (URL partidas entre líneas) y no prueba que el artículo carezca de recursos.',
                'citations': [], 'scope': 'Detección textual; sin acceso a red.'}
    counts = {}
    for item in resources:
        counts[item['type']] = counts.get(item['type'], 0) + 1
    shown = [f"{r['label']}: {r['identifier']} ({r['file']}, {r['location']})" for r in resources if r['type'] in {'dataset', 'code', 'registry'}][:15]
    prohibited = [r['identifier'] for r in resources if r['type'] == 'prohibited']
    details = ('Detectados: ' + ', '.join(f'{k}={v}' for k, v in sorted(counts.items())) + '. ' +
               ('Datos/código/registros: ' + '; '.join(shown) + '. ' if shown else 'Ningún repositorio de datos o código identificado. ') +
               ('Enlaces de evaluación de terceros detectados y NO consultados (regla 5b): ' + ', '.join(prohibited) + '. ' if prohibited else '') +
               (f"{counts['incomplete']} identificadores parecen cortados por la extracción del PDF y requieren revisión manual. " if counts.get('incomplete') else '') +
               'Identificadores detectados en el texto: su existencia, acceso y contenido no se han comprobado.')
    citations = list(dict.fromkeys(r['source_id'] for r in resources))
    return {'id': 'check-resources', 'name': 'Recursos externos citados por el artículo', 'status': 'info',
            'details': details, 'citations': citations, 'scope': 'Detección textual; sin acceso a red.'}
