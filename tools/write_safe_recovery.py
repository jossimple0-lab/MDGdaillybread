"""
Compatibility wrapper: write a safe emergency_reset_router.html file into the repo (atomic write).
This script exists so maintainers can regenerate the recovery HTML reliably from the repo.
"""

import tempfile
import os

SAFE_HTML = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MDG Daily Bread — Safe Recovery</title></head><body><p>Replace with emergency_reset_router.html</p></body></html>'''


def write_safe_recovery(path='emergency_reset_router.html'):
    fd, tmp = tempfile.mkstemp(prefix='emergency_', suffix='.html')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(SAFE_HTML)
        os.replace(tmp, path)
        os.chmod(path, 0o644)
        return path
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass


if __name__ == '__main__':
    print('Writing safe emergency recovery HTML to emergency_reset_router.html')
    write_safe_recovery()
