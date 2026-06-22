#!/usr/bin/env python3
"""Validate Markdown files for CommonMark and GFM compliance.

Usage:
    python3 tools/validate_md.py [--ci] [files...]
    python3 tools/validate_md.py [--ci]  # auto-discovers *.md in repo root

Exit codes:
    0   all files PASS
    1   any file WARN (indented code blocks, empty front matter)
    2   any file FAIL (parse errors, unbalanced tables, invalid YAML)
"""

import os
import sys
import glob
from pathlib import Path

try:
    import commonmark
except ImportError:
    print("ERROR: commonmark not installed. Run: pip3 install commonmark")
    sys.exit(2)

try:
    from markdown_it import MarkdownIt
    from mdit_py_plugins.front_matter import front_matter_plugin
except ImportError:
    print("ERROR: markdown-it-py not installed. Run: pip3 install markdown-it-py mdit-py-plugins")
    sys.exit(2)

try:
    import yaml as pyyaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

HAS_COLOR = os.name != 'nt'
GREEN = '\033[32m' if HAS_COLOR else ''
YELLOW = '\033[33m' if HAS_COLOR else ''
RED = '\033[31m' if HAS_COLOR else ''
BOLD = '\033[1m' if HAS_COLOR else ''
RESET = '\033[0m' if HAS_COLOR else ''

IGNORED = {'node_modules', '.git', '__pycache__', 'venv', '.venv'}

PASS_SYMBOL = f'{GREEN}\u2713{RESET}'
WARN_SYMBOL = f'{YELLOW}\u26a0{RESET}'
FAIL_SYMBOL = f'{RED}\u2717{RESET}'


def discover_files():
    root = Path.cwd()
    files = []
    for p in root.iterdir():
        if p.suffix == '.md' and p.name not in IGNORED and not p.name.startswith('.'):
            files.append(str(p))
    return sorted(files)


def check_tables(tokens):
    """Return list of table balance issue strings, empty if balanced."""
    tr_open = sum(1 for t in tokens if t.type == 'tr_open')
    tr_close = sum(1 for t in tokens if t.type == 'tr_close')
    th_open = sum(1 for t in tokens if t.type == 'th_open')
    th_close = sum(1 for t in tokens if t.type == 'th_close')
    td_open = sum(1 for t in tokens if t.type == 'td_open')
    td_close = sum(1 for t in tokens if t.type == 'td_close')

    issues = []
    if tr_open != tr_close:
        issues.append(f'tr ({tr_open} open, {tr_close} close)')
    if th_open != th_close:
        issues.append(f'th ({th_open} open, {th_close} close)')
    if td_open != td_close:
        issues.append(f'td ({td_open} open, {td_close} close)')
    return issues


def validate_file(filepath, ci_mode=False):
    with open(filepath, encoding='utf-8') as f:
        text = f.read()

    passes = []
    warnings = []
    failures = []

    # -- 1. CommonMark parse -------------------------------------------------
    try:
        parser = commonmark.Parser()
        ast = parser.parse(text)
        walker = ast.walker()
        nodes = sum(1 for node, entering in walker if entering)
        if nodes == 0:
            failures.append('CommonMark parser produced empty AST')
        else:
            passes.append(f'CommonMark parse OK ({nodes} AST nodes)')
    except Exception as exc:
        failures.append(f'CommonMark parser crashed: {exc}')

    # -- 2. GFM + front matter parse -----------------------------------------
    try:
        md = MarkdownIt('gfm-like').use(front_matter_plugin)
        tokens = md.parse(text)
        parse_errors = [t for t in tokens if t.type == 'parse_error']
        if parse_errors:
            for err in parse_errors:
                failures.append(f'GFM parse error: {err.content}')
        else:
            passes.append(f'GFM parse OK ({len(tokens)} tokens)')
    except Exception as exc:
        failures.append(f'GFM parser crashed: {exc}')
        # Cannot proceed with token-dependent checks
        tokens = []

    # -- 3. Indented code blocks ---------------------------------------------
    if tokens:
        code_blocks = [t for t in tokens if t.type == 'code_block']
        fences = [t for t in tokens if t.type == 'fence']
        if code_blocks:
            warnings.append(
                f'{len(code_blocks)} indented code block(s) found '
                f'({len(fences)} fenced) — convert to fenced code blocks'
            )
        else:
            passes.append(f'No indented code blocks ({len(fences)} fenced)')

    # -- 4. Table balance ----------------------------------------------------
    if tokens:
        table_issues = check_tables(tokens)
        if table_issues:
            for ti in table_issues:
                failures.append(f'Unbalanced table: {ti}')
        else:
            tbl_count = sum(1 for t in tokens if t.type == 'table_open')
            if tbl_count:
                passes.append(f'Tables balanced ({tbl_count} tables)')

    # -- 5. YAML front matter validation -------------------------------------
    if tokens:
        fm_tokens = [t for t in tokens if t.type == 'front_matter']
        for fm in fm_tokens:
            content = fm.content.strip()
            if not content:
                warnings.append('Empty YAML front matter block')
            elif HAS_YAML:
                try:
                    pyyaml.safe_load(content)
                    passes.append('YAML front matter valid')
                except pyyaml.YAMLError as exc:
                    failures.append(f'YAML front matter error: {exc}')
            else:
                passes.append('YAML front matter present (skipped validation)')

    # -- Determine status ----------------------------------------------------
    if failures:
        status = 'FAIL'
        color = RED
        symbol = FAIL_SYMBOL
    elif warnings:
        status = 'WARN'
        color = YELLOW
        symbol = WARN_SYMBOL
    else:
        status = 'PASS'
        color = GREEN
        symbol = PASS_SYMBOL

    # -- Output --------------------------------------------------------------
    sep = '; '
    if ci_mode:
        if failures:
            print(f'FAIL:{filepath}: {sep.join(failures)}')
        elif warnings:
            print(f'WARN:{filepath}: {sep.join(warnings)}')
        else:
            print(f'PASS:{filepath}')
    else:
        label = f'{color}{BOLD}[{status}]{RESET}'
        print(f'\n{label} {BOLD}{filepath}{RESET}')
        for p in passes:
            print(f'  {PASS_SYMBOL} {p}')
        for w in warnings:
            print(f'  {WARN_SYMBOL} {w}')
        for f in failures:
            print(f'  {FAIL_SYMBOL} {f}')

    return status


def main():
    args = [a for a in sys.argv[1:]]
    ci_mode = '--ci' in args
    files = [a for a in args if not a.startswith('--')]

    if not files:
        files = discover_files()

    if not files:
        print('No markdown files specified and none discovered.')
        sys.exit(2)

    results = []
    for f in files:
        if not os.path.exists(f):
            if HAS_COLOR:
                print(f'{RED}ERROR: file not found: {f}{RESET}')
            else:
                print(f'ERROR: file not found: {f}')
            results.append('FAIL')
        else:
            results.append(validate_file(f, ci_mode))

    # -- Summary -------------------------------------------------------------
    if not ci_mode:
        passed = results.count('PASS')
        warned = results.count('WARN')
        failed = results.count('FAIL')
        total = len(results)
        summary = f'{BOLD}Summary: {passed}/{total} passed'
        if warned:
            summary += f', {warned} warned'
        if failed:
            summary += f', {failed} failed'
        print(f'\n{summary}{RESET}')

    sys.exit(2 if 'FAIL' in results else 1 if 'WARN' in results else 0)


if __name__ == '__main__':
    main()
