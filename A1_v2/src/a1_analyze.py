"""Regenerate tables, charts and documents exclusively from saved measurements."""
import argparse
from pathlib import Path
from .evidence import analyze
from .report import render

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,required=True)
    folder = parser.parse_args().input
    meta,summary,rows = analyze(folder)
    render(folder,meta,summary,rows)
    print('Validated',len(rows),'records',len(summary),'configurations')
