#!/usr/bin/env python3
"""Build the CV PDF and static website in this repository from one BibTeX file.
Python 3.9+, Biber, upLaTeX, dvipdfmx (TeX Live / MacTeX); no pip dependencies.
"""
import argparse
import calendar
from datetime import date, datetime, timezone, timedelta
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unicodedata
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
CV = ROOT / 'cv'
PDF = ROOT / 'assets' / 'files' / 'cv.pdf'
NS = {'b': 'http://biblatex-biber.sourceforge.net/biblatexml'}
GROUPS = [
    ('journal', '公刊学術論文（査読あり）', 'Peer-reviewed journal articles'),
    ('preprint', '未公刊学術論文・プレプリント', 'Preprints'),
    ('international', '国際会議発表', 'International conferences'),
    ('domestic', '国内講演会発表', 'Domestic conferences'),
    ('software', '公開研究ソフトウェア', 'Research software'),
    ('award', '受賞歴', 'Awards'),
    ('service', 'その他の活動', 'Academic service'),
]


def run(args, cwd):
    try:
        p = subprocess.run(args, cwd=cwd, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"Failed: {' '.join(args)}\n{exc.stdout}") from exc
    return p.stdout


def read_bib():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        shutil.copy2(CV / 'publications.bib', tmp / 'publications.bib')
        log = run(['biber', '--tool', '--output-format=biblatexml', '--output-file=works.xml', 'publications.bib'], tmp)
        if re.search(r'\b(?:WARN|ERROR)\s+-', log):
            raise SystemExit(f'Check BibTeX before continuing:\n{log}')
        root = ET.parse(tmp / 'works.xml').getroot()
    entries = []
    for node in root.findall('b:entry', NS):
        e = {'id': node.get('id'), 'type': node.get('entrytype'), 'authors': []}
        for child in node:
            tag = child.tag.split('}')[-1]
            if tag == 'names' and child.get('type') == 'author':
                for name in child.findall('b:name', NS):
                    parts = {p.get('type'): p.text or '' for p in name.findall('b:namepart', NS)}
                    e['authors'].append(parts)
            elif tag == 'date':
                k = 'eventdate' if child.get('type') == 'event' else 'date'
                start = child.findtext('b:start', namespaces=NS)
                end = child.findtext('b:end', namespaces=NS)
                if start:
                    e[k] = start + ('/' + end if end else '')
                elif child.text:
                    e[k] = child.text.strip()
            elif child.find('b:list', NS) is not None:
                e[tag] = ', '.join(x.text or '' for x in child.findall('b:list/b:item', NS))
            elif len(child) == 0:
                e[tag] = unicodedata.normalize('NFC', child.text or '')
        if not e.get('title') or e.get('entrysubtype') not in {x[0] for x in GROUPS}:
            raise SystemExit(f"{e['id']}: title and valid entrysubtype are required")
        entries.append(e)
    if not entries or len({e['id'] for e in entries}) != len(entries):
        raise SystemExit('Empty database or duplicate keys')
    return entries


def group_entries(entries, group):
    return sorted((e for e in entries if e['entrysubtype'] == group),
                  key=lambda e: e.get('eventdate', e.get('date', '')), reverse=True)


def jp(s):
    return bool(re.search(r'[\u3040-\u30ff\u3400-\u9fff]', s))


def author_name(parts):
    family, given = parts.get('family', ''), parts.get('given', '')
    if jp(family + given):
        return family + given, (family + given == '佐々木翔矢')
    initial = ' '.join(w[0] + '.' for w in given.split() if w)
    surname = ' '.join(x for x in [parts.get('prefix', ''), family, parts.get('suffix', '')] if x)
    return ' '.join(x for x in [initial, surname] if x), (family.lower() == 'sasaki' and given.lower() in ('shoya', 's.', 's'))


def format_authors(e, fmt):
    return ', '.join(fmt(n, own) for n, own in map(author_name, e['authors']))


TEX_ESCAPES = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}', 'ö': r'\"{o}', 'Ö': r'\"{O}', '–': '--', '—': '---'}


def tex(s):
    return ''.join(TEX_ESCAPES.get(c, c) for c in s)


def tex_author(n, own):
    return r'\me{' + tex(n) + '}' if own else tex(n)


def html_author(n, own):
    return '<span class="me">' + escape(n) + '</span>' if own else escape(n)


def getdate(e):
    return e.get('eventdate', e.get('date', ''))


def nice_date(d, japanese=False):
    if not d:
        return ''
    a, _, b = d.partition('/')
    def parts(x):
        return x.split('-')
    x, y = parts(a), parts(b) if b else []
    def single(t):
        yr = t[0]
        if len(t) == 1: return yr + ('年' if japanese else '')
        m = int(t[1]); day = int(t[2]) if len(t) > 2 else None
        if japanese: return f'{yr}年{m}月' + (f'{day}日' if day else '')
        return calendar.month_abbr[m] + (f' {day},' if day else '') + f' {yr}'
    if len(x) == len(y) == 3 and x[:2] == y[:2]:
        return (f'{x[0]}年{int(x[1])}月{int(x[2])}日–{int(y[2])}日' if japanese else
                f'{calendar.month_abbr[int(x[1])]} {int(x[2])}–{int(y[2])}, {x[0]}')
    return single(x) + (' – ' + single(y) if y else '')


def links(e):
    result = []
    if e.get('doi'): result.append(('DOI', 'https://doi.org/' + e['doi']))
    if e.get('url'): result.append(('GitHub' if 'github.com' in e['url'] else 'Paper' if e['entrysubtype'] == 'journal' else 'Link', e['url']))
    if e.get('eprint') and e.get('eprinttype') == 'arxiv': result.append(('arXiv', 'https://arxiv.org/abs/' + e['eprint']))
    if e.get('usera'): result.append(('Code', e['usera']))
    if e.get('userb'): result.append(('Related paper', 'https://doi.org/' + e['userb']))
    return [(label, url) for label, url in result if url.startswith(('https://', 'http://'))]


def tex_links(e):
    return ' '.join(r'\href{\detokenize{' + u + '}}{[' + tex(label) + ']}' for label, u in links(e))


def venue_text(e):
    venue = e.get('journaltitle', e.get('booktitle', e.get('organization', '')))
    extras = [e.get('volume', ''), e.get('eid', e.get('pages', ''))] if e.get('journaltitle') else [e.get('number', ''), e.get('venue', ''), ('Version ' + e['version']) if e.get('version') else '']
    return ', '.join(x for x in [venue, *extras] if x)


def tex_entry(e):
    group = e['entrysubtype']; name = format_authors(e, tex_author)
    title = tex(e['title']); japanese = jp(e['title'])
    if group in ('journal', 'preprint', 'international', 'domestic'):
        title = ('「' + title + '」') if japanese else ('``' + title + ",''")
    else:
        title = r'\textbf{' + title + '}' if group in ('software', 'award') else title
    if e.get('subtitle'): title += '：' + tex(e['subtitle'])
    main = ', '.join(x for x in [name, title] if x)
    if group in ('journal', 'preprint'):
        venue = e.get('journaltitle', e.get('booktitle', ''))
        where = r'\textit{' + tex(venue) + '}' if venue else ''
        where = ', '.join(x for x in [where, tex(e.get('volume', '')), tex(e.get('eid', e.get('pages', ''))), getdate(e)[:4]] if x)
    else:
        where = ', '.join(x for x in [tex(venue_text(e)), tex(nice_date(getdate(e), japanese))] if x)
    # The English quoted title already contains a comma.
    text = main + ((' ' if main.endswith(",''") else ', ') + where if where else '')
    if e.get('howpublished'): text += ' (' + tex(e['howpublished']) + ')'
    if e.get('note'): text += '. ' + tex(e['note'])
    return text.rstrip('.') + '.' + (' ' + tex_links(e) if links(e) else '')


def gen_tex(entries, updated, output):
    lines = ['% AUTO-GENERATED by update.py. Edit publications.bib instead.']
    for g, ja, en in GROUPS:
        items = group_entries(entries, g)
        if not items and g != 'preprint': continue
        lines.append(r'\section{' + ja + '}')
        if not items:
            lines.append('（なし。出版済み論文のプレプリント版は公刊学術論文から参照。）')
            continue
        lines.append(r'\begin{enumerate}')
        lines += ['  ' + r'\item ' + tex_entry(e) for e in items]
        lines.append(r'\end{enumerate}')
    (output / 'publications.tex').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    (output / 'updated.tex').write_text(f'% AUTO-GENERATED\n\\newcommand{{\\updatedate}}{{{updated.year}年{updated.month}月{updated.day}日}}\n', encoding='utf-8')


def bi(ja, en):
    return f'<span data-ja>{escape(ja)}</span><span data-en>{escape(en)}</span>'


def html_entry(e):
    g = e['entrysubtype']; year = getdate(e)[:4] or ('Code' if g == 'software' else '—')
    title = bi(e['title'], e['userc']) if g == 'award' and e.get('userc') else escape(e['title'])
    auth = format_authors(e, html_author)
    details = [venue_text(e)]
    if g not in ('journal', 'preprint'):
        details += [nice_date(getdate(e), jp(e['title'])), e.get('howpublished', '')]
    venue = ' · '.join(x for x in details if x)
    subtitle = '<div class="pub-authors">' + escape(e['subtitle']) + '</div>' if e.get('subtitle') else ''
    note = bi(e['note'], e['userc']) if g == 'service' and e.get('userc') else escape(e.get('note', ''))
    tags = ''.join(f'<a class="tag" href="{escape(url, quote=True)}">{escape(label)}</a>' for label, url in links(e))
    return (f'      <div class="pub" id="work-{escape(e["id"], quote=True)}">\n'
            f'        <div class="pub-year">{escape(year)}</div>\n        <div>\n'
            f'          <div class="pub-title">{title}</div>\n'
            + (f'          {subtitle}\n' if subtitle else '')
            + (f'          <div class="pub-authors">{auth}</div>\n' if auth else '')
            + f'          <div class="pub-venue">{escape(venue)}</div>\n'
            + (f'          <div class="pub-authors">{note}</div>\n' if note else '')
            + (f'          <div class="pub-tags">{tags}</div>\n' if tags else '') + '        </div>\n      </div>')


def replace_block(text, name, content):
    start = '<!-- BEGIN ' + name + ' -->'; end = '<!-- END ' + name + ' -->'
    if text.count(start) != 1 or text.count(end) != 1:
        raise SystemExit(f'Missing or duplicate marker: {name}')
    a, tail = text.split(start, 1)
    _, b = tail.split(end, 1)
    return a + start + '\n' + content + '\n    ' + end + b


def render_site(entries, updated):
    profile = json.loads((CV / 'profile.json').read_text(encoding='utf-8'))
    index = ROOT / 'index.html'
    page = index.read_text(encoding='utf-8')
    blocks = []
    # Journal, software and awards are visible; long presentation lists are expandable.
    by_group = {g: (ja, en) for g, ja, en in GROUPS}
    for g in ('journal', 'preprint', 'software', 'award', 'international', 'domestic', 'service'):
        items = group_entries(entries, g)
        if not items: continue
        ja, en = by_group[g]
        content = '\n'.join(html_entry(e) for e in items)
        if g in ('international', 'domestic', 'service'):
            blocks.append(f'    <details class="pub-group"><summary>{bi(ja, en)} <span class="pub-count">{len(items)}</span></summary>\n{content}\n    </details>')
        else:
            blocks.append(f'    <div class="pub-group"><h3 class="pub-group-title">{bi(ja, en)}</h3>\n{content}\n    </div>')
    page = replace_block(page, 'GENERATED WORKS', '\n'.join(blocks))
    pills = []
    orcid = profile.get('orcid', '').strip()
    if orcid:
        if not re.fullmatch(r'\d{4}-\d{4}-\d{4}-\d{3}[\dX]', orcid): raise SystemExit('profile.json: invalid ORCID format')
        pills.append(f'      <a class="pill" href="https://orcid.org/{orcid}">ORCID</a>')
    zenodo = profile.get('zenodo_url', '').strip()
    if zenodo:
        if not zenodo.startswith('https://zenodo.org/'): raise SystemExit('profile.json: expected a Zenodo HTTPS URL')
        pills.append(f'      <a class="pill" href="{escape(zenodo, quote=True)}">Zenodo</a>')
    page = replace_block(page, 'GENERATED PROFILES', '\n'.join(pills))
    page = replace_block(page, 'GENERATED DATE', f'    <span class="mono">Last updated: {updated:%Y.%m.%d}</span>')
    return page


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cv-only', action='store_true', help='rebuild the PDF without changing index.html')
    p.add_argument('--date', type=date.fromisoformat, default=datetime.now(timezone(timedelta(hours=9))).date(), help='last updated date (YYYY-MM-DD)')
    args = p.parse_args()
    for exe in ('biber', 'uplatex', 'dvipdfmx'):
        if not shutil.which(exe): raise SystemExit(f'Missing {exe}; install full MacTeX / TeX Live.')
    entries = read_bib()
    # Validate and prepare the HTML before changing tracked files.
    page = None if args.cv_only else render_site(entries, args.date)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        shutil.copy2(CV / 'cv.tex', tmp / 'cv.tex')
        gen_tex(entries, args.date, tmp)
        for _ in range(2):
            run(['uplatex', '-interaction=nonstopmode', '-halt-on-error', 'cv.tex'], tmp)
        run(['dvipdfmx', '-o', 'cv.pdf', 'cv.dvi'], tmp)
        # Publish only after the bibliography and PDF build both succeed.
        PDF.parent.mkdir(parents=True, exist_ok=True)
        for name in ('publications.tex', 'updated.tex'):
            shutil.copy2(tmp / name, CV / name)
        shutil.copy2(tmp / 'cv.pdf', PDF)
        if page is not None:
            (ROOT / 'index.html').write_text(page, encoding='utf-8')
    print(f'Built {PDF.relative_to(ROOT)} ({len(entries)} entries)')
    if page is not None:
        print('Updated index.html from cv/publications.bib')
    else:
        print('CV only: index.html unchanged. Run the full update before publishing.')


if __name__ == '__main__':
    main()
