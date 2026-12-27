"""Recria os trechos a partir dos três originais com FFmpeg."""
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent


def main():
    records = json.loads((ROOT / 'capitulos.json').read_text('utf-8-sig'))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('originais', type=Path, nargs=len(records))
    parser.add_argument('--ffmpeg', default='ffmpeg')
    args = parser.parse_args()
    folder = ROOT / 'docs' / 'videos'
    folder.mkdir(exist_ok=True)
    for source in args.originais:
        if not source.is_file() or source.resolve().parent == folder.resolve():
            parser.error(f'Confira o caminho do original: {source}')

    number = 0
    for record, source in zip(records, args.originais):
        chapters = record['stories']
        for i, (start, title) in enumerate(chapters):
            number += 1
            dest = folder / f'{number:02}.mp4'
            temp = dest.with_suffix('.tmp.mp4')
            duration = ['-t', str(chapters[i+1][0] - start)] if i+1 < len(chapters) else []
            print(number, title, flush=True)
            subprocess.run([
                args.ffmpeg, '-loglevel', 'error', '-y', '-ss', str(start), '-i', source,
                *duration, '-vf', r'scale=-2:min(480\,ih),fps=24', '-c:v', 'libx264',
                '-preset', 'veryfast', '-crf', '26', '-maxrate', '650k', '-bufsize', '1300k',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-ac', '1',
                '-b:a', '80k', temp
            ], check=True)
            temp.replace(dest)


if __name__ == '__main__':
    main()
