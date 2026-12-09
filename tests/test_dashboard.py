"""Security and contract tests for the standalone dashboard (stdlib only)."""

from __future__ import annotations

import copy
from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import unittest
import shutil
import subprocess

from evidencelab.dashboard import LANGUAGES, TRANSLATIONS, render_dashboard


class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.elements = []
        self.scripts = []
        self.active_script = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if tag == 'script':
            self.active_script = {'attrs': attrs, 'text': ''}
            self.scripts.append(self.active_script)

    def handle_data(self, data):
        if self.active_script is not None:
            self.active_script['text'] += data

    def handle_endtag(self, tag):
        if tag == 'script':
            self.active_script = None


def sample_collection(mode='ai'):
    return {
        'name': 'Revisión de evidencia · café',
        'generated_at': '2026-12-07T20:00:00Z',
        'mode': mode,
        'papers': [{
            'paper_id': 'paper-1', 'title': 'Una pregunta científica',
            'summary': 'Resumen con límites explícitos.',
            'claims': [{'id': 'claim-1', 'text': 'La muestra fue de 12.',
                        'verdict': 'Verified', 'rationale': 'La tabla indica n=12.',
                        'citations': ['src-1']}],
            'sources': [{'id': 'src-1', 'paper_id': 'paper-1',
                         'file': 'article.pdf', 'location': 'página 2',
                         'text': 'Tabla 1\nMuestra: n=12', 'kind': 'pdf'}],
            'checks': [{'name': 'Integridad del archivo', 'status': 'passed',
                        'details': 'Hash calculado.', 'citations': ['src-1']}],
            'reporting_gaps': {'documented': [{'text': 'Tamaño de muestra',
                                             'citations': ['src-1']}],
                               'missing': ['No consta prerregistro.']},
            'questions': ['¿Cómo se seleccionó la muestra?'],
            'recommendation': {'decision': 'Revisión adicional', 'confidence': 'media',
                               'rationale': 'El tamaño no acredita generalización.'},
            'limitations': ['La extracción no incluye imágenes.'],
            'assets': [{'file': 'article.pdf', 'sha256': 'a'*64, 'bytes': 120,
                        'status': 'extracted', 'details': 'Dos páginas.'}],
            'run': {'provider': 'test', 'status': 'completed'},
        }],
        'summary': {'text': 'Colección de prueba.', 'shared_assets': ['datos.csv'],
                    'limitations': ['No es una reproducción independiente.']},
        'run': {'mode': mode},
    }


class DashboardTests(unittest.TestCase):
    def render(self, collection):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'nested' / 'dashboard.html'
            result = render_dashboard(collection, target)
            self.assertIsNone(result)
            document = target.read_text(encoding='utf-8')
            self.assertEqual([p.name for p in target.parent.iterdir()], ['dashboard.html'])
        parser = DocumentParser()
        parser.feed(document)
        return document, parser

    def payload(self, parser):
        scripts = [s for s in parser.scripts if s['attrs'].get('id') == 'collection-data']
        self.assertEqual(len(scripts), 1)
        self.assertEqual(scripts[0]['attrs'].get('type'), 'application/json')
        return json.loads(scripts[0]['text'])

    def test_exact_schema_round_trip_and_no_mutation(self):
        collection = sample_collection()
        original = copy.deepcopy(collection)
        _, parser = self.render(collection)
        self.assertEqual(self.payload(parser), original)
        self.assertEqual(collection, original)

    def test_script_breakout_is_inert_and_round_trips(self):
        attack = '</ScRiPt><script>alert("pwn")</script><!-- & <img src=x onerror=alert(1)>\u2028\u2029'
        collection = sample_collection()
        collection['name'] = attack
        collection['papers'][0]['sources'][0]['text'] = attack
        document, parser = self.render(collection)
        self.assertEqual(len(parser.scripts), 2)
        self.assertNotIn(attack, document)
        self.assertNotIn('<img', document)
        self.assertEqual(self.payload(parser), collection)
        inert = parser.scripts[0]['text']
        for character in '<>&\u2028\u2029':
            self.assertNotIn(character, inert)
        self.assertIn('\\u003c/ScRiPt\\u003e', inert)

    def test_injection_across_all_text_fields(self):
        attack = '\"><svg onload=alert(7)></svg></script><script src="https://evil.invalid/x"></script>'
        def poison(value):
            if isinstance(value, dict):
                return {key: poison(item) for key, item in value.items()}
            if isinstance(value, list):
                return [poison(item) for item in value]
            return attack if isinstance(value, str) else value
        collection = poison(sample_collection())
        document, parser = self.render(collection)
        self.assertEqual(len(parser.scripts), 2)
        self.assertEqual(self.payload(parser), collection)
        self.assertNotIn('<svg', document)
        self.assertFalse(any('onload' in attrs for _, attrs in parser.elements))
        self.assertFalse(any('src' in script['attrs'] for script in parser.scripts))

    def test_dom_uses_text_only_sinks(self):
        _, parser = self.render(sample_collection())
        code = parser.scripts[1]['text']
        for unsafe in ('innerHTML', 'outerHTML', 'insertAdjacentHTML', 'document.write',
                       'eval(', 'new Function', '.href =', '.src ='):
            self.assertNotIn(unsafe, code)
        self.assertIn('element.textContent = txt(text)', code)
        self.assertIn('document.createElement(tag)', code)
        self.assertIn('element.replaceChildren()', code)

    def test_no_remote_resources_or_network_apis(self):
        _, parser = self.render(sample_collection())
        for tag, attrs in parser.elements:
            self.assertNotIn('src', attrs)
            self.assertNotIn('srcset', attrs)
            if 'href' in attrs:
                self.assertTrue(attrs['href'].startswith('#'), (tag, attrs))
            self.assertFalse(any(key.startswith('on') for key in attrs))
        code = parser.scripts[1]['text']
        for network in ('fetch(', 'XMLHttpRequest', 'WebSocket', 'sendBeacon',
                        'window.open', 'location.href', 'import('):
            self.assertNotIn(network, code)
        csp = next(attrs['content'] for tag, attrs in parser.elements
                   if tag == 'meta' and attrs.get('http-equiv') == 'Content-Security-Policy')
        self.assertIn("connect-src 'none'", csp)
        self.assertIn("default-src 'none'", csp)
        self.assertIn("object-src 'none'", csp)

    def test_unsafe_source_paths_are_data_not_links(self):
        collection = sample_collection()
        collection['papers'][0]['sources'][0]['file'] = 'javascript:alert(1)'
        collection['papers'][0]['assets'][0]['file'] = '../../private.pdf'
        document, parser = self.render(collection)
        self.assertEqual(self.payload(parser), collection)
        links = [attrs.get('href') for _, attrs in parser.elements if 'href' in attrs]
        self.assertEqual(links, ['#workspace'])
        self.assertIn("button.addEventListener('click', () => inspectSource(source))", document)

    def test_complete_locales_and_language_disclosure(self):
        self.assertEqual(set(LANGUAGES), set('es en fr pt de it ar zh ja ko ru hi'.split()))
        for language, labels in TRANSLATIONS.items():
            self.assertEqual(set(labels), set(TRANSLATIONS['es']))
            self.assertTrue(all(isinstance(v, str) and v.strip() for v in labels.values()))
        document, parser = self.render(sample_collection())
        self.assertIn("language==='ar'?'rtl':'ltr'", document)
        self.assertIn("element.setAttribute('dir','auto')", document)
        self.assertIn('unicode-bidi:isolate', document)
        self.assertIn('No se realiza traducción', document)
        self.assertIn('current.output_language', document)
        self.assertIn('ui-language', document)

    def test_inventory_and_mixed_modes_suppress_assessments(self):
        collection = sample_collection()
        collection['papers'][0]['mode'] = 'inventory'
        collection['papers'][0]['limitations'] = ['Límite ' + str(i) for i in range(30)]
        document, parser = self.render(collection)
        self.assertEqual(self.payload(parser), collection)
        self.assertIn("txt(obj(paper).mode) || txt(collection.mode)", document)
        self.assertIn("const assessed=paperAssessed(current)", document)
        self.assertIn("assessed?txt(rec.decision)||t('unavailable'):t('unavailable')", document)
        self.assertIn("byId('verdict-filter').disabled=!assessed", document)
        self.assertIn("for(const item of items.slice(1))", document)
        self.assertIn('Solo inventario · sin verificar', document)
        # No misleading counter equating AI-labelled claims with scientific truth.
        self.assertNotIn('verifiedCount', document)
        self.assertIn('no verifica una conclusión científica', document)

    def test_optional_rhetoric_plan_and_legacy_payload(self):
        collection = sample_collection()
        paper = collection['papers'][0]
        paper['output_language'] = 'ar'
        paper['citation_contexts'] = [{'source_id': 'src-1', 'quote': 'Tabla 1',
                                      'role': 'background', 'stance': 'neutral',
                                      'certainty': 'hedged', 'explanation': 'Contexto.',
                                      'cited_work_status': 'unresolved'}]
        paper['claims'][0]['evidence_scope'] = 'reported_only'
        paper['claims'][0]['verification_plan'] = {'analysis': 'Recalcular',
                    'data_needed': ['CSV'], 'can_reproduce': False, 'limitations': []}
        document, parser = self.render(collection)
        self.assertEqual(self.payload(parser), collection)
        self.assertIn('claim.verification_plan', document)
        self.assertIn('claim.evidence_scope', document)
        self.assertIn('current.citation_contexts', document)
        self.assertIn('no determinan verdad ni intenciones privadas', document)
        _, legacy = self.render(sample_collection())
        self.assertNotIn('exports', self.payload(legacy)['papers'][0])

    def test_missing_and_empty_collections_render(self):
        for collection in ({}, {'papers': []}, {'mode': 'inventory', 'papers': [], 'summary': None}):
            with self.subTest(collection=collection):
                document, parser = self.render(collection)
                self.assertEqual(self.payload(parser), collection)
                self.assertIn("byId('no-papers').hidden=false", document)
                self.assertIn('Sin evaluación disponible', document)

    def test_javascript_export_allowlist_and_live_language_switch(self):
        node = shutil.which('node') or str(Path.home() / '.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/node/bin/node.exe')
        if not Path(node).is_file():
            self.skipTest('Node is unavailable')
        _, parser = self.render(sample_collection())
        code = parser.scripts[1]['text']
        # A tiny DOM exercises the actual emitted script without third-party dependencies.
        harness = r"""
const assert = require('node:assert/strict');
class Element {
 constructor(){this.children=[];this.attrs={};this.value='';this.dataset={};this.listeners={};}
 set textContent(v){this.text=String(v);this.children=[];} get textContent(){return this.text||'';}
 append(...v){this.children.push(...v);} replaceChildren(...v){this.children=[...v];}
 setAttribute(k,v){this.attrs[k]=v;} removeAttribute(k){delete this.attrs[k];}
 addEventListener(k,v){this.listeners[k]=v;} focus(){}
}
const elements=new Map();const get=id=>{if(!elements.has(id))elements.set(id,new Element());return elements.get(id);};
get('collection-data').textContent=PAYLOAD;
get('verdict-filter').value='all';
const document={getElementById:get,createElement:()=>new Element(),querySelectorAll:()=>[],documentElement:{}};
""".replace('PAYLOAD', json.dumps(json.dumps(sample_collection())))
        assertions = r"""
for(const code of Object.keys(LANGUAGES)){get('ui-language').value=code;get('ui-language').listeners.change();assert.equal(document.documentElement.lang,code);assert.equal(document.documentElement.dir,code==='ar'?'rtl':'ltr');}
for(const path of ['../dossier.docx','x/../dossier.docx','https://evil/dossier.docx','/x/dossier.docx','x\\dossier.docx','x/dossier.docx?x','x/dossier.docx#x','x/dossier.docx\n','x%2f/dossier.docx','.hidden/dossier.docx'])assert.equal(safeExportPath(path,'docx'),null,path);
assert.equal(safeExportPath('safeFolder/dossier.docx','docx'),'safeFolder/dossier.docx');
assert.equal(safeExportPath('safeFolder/dossier-academic.html','academic_html'),'safeFolder/dossier-academic.html');
assert.equal(safeExportPath('safeFolder/dossier.docx','academic_html'),null);
renderExports({});assert.equal(get('exports').children.length,0);
renderExports({exports:{academic_html:'safeFolder/dossier-academic.html',docx:'../dossier.docx'}});assert.equal(get('exports').children.length,1);
assert.equal(get('exports').children[0].attrs.href,'safeFolder/dossier-academic.html');
papers[0].mode='inventory';selectPaper(0);assert.equal(get('verdict-filter').disabled,true);assert.equal(get('recommendation').children[0].textContent,t('unavailable'));
papers[0].mode='ai';selectPaper(0);assert.equal(get('verdict-filter').disabled,false);
assert.equal(get('claims').children.length,1);inspectSource(papers[0].sources[0]);assert.equal(get('source-content').children[4].attrs.dir,'auto');
"""
        result = subprocess.run([node, '-'], input=harness + code + assertions, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unicode_placeholders_and_quotes_preserved(self):
        collection = sample_collection()
        collection['name'] = 'Español: ñ á € 🧪 " __COLLECTION_JSON__'
        _, parser = self.render(collection)
        self.assertEqual(self.payload(parser), collection)

    def test_responsive_accessible_controls_and_source_inspector(self):
        document, parser = self.render(sample_collection())
        self.assertIn('<html lang="es">', document)
        self.assertIn('@media(max-width:800px)', document)
        self.assertIn(':focus-visible', document)
        self.assertIn('prefers-reduced-motion', document)
        ids = [attrs['id'] for _, attrs in parser.elements if 'id' in attrs]
        self.assertEqual(len(ids), len(set(ids)))
        for expected in ('search', 'verdict-filter', 'source-panel', 'paper-tabs',
                         'paper-limits', 'collection-limits'):
            self.assertIn(expected, ids)
        self.assertIn("byId('source-panel').focus()", document)
        self.assertIn("source.text", document)
        self.assertIn("source.location", document)

    def test_nonfinite_json_rejected_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'dashboard.html'
            with self.assertRaises(ValueError):
                render_dashboard({'value': float('nan')}, output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
