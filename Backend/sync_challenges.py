"""Add missing default challenges without replacing existing content."""
import json
from pathlib import Path
from services.admin_repository import database, rows, save

def sync_challenges():
    seed = json.loads(Path(__file__).with_name('content_seed.json').read_text(encoding='utf-8'))
    added = 0
    with database() as cursor:
        existing = {row['title'].strip().casefold() for row in rows(cursor, 'SELECT title FROM challenges')}
        for item in seed:
            if item['kind'] == 'challenges' and item['title'].strip().casefold() not in existing:
                save(cursor, item)
                existing.add(item['title'].strip().casefold())
                added += 1
    return added

if __name__ == '__main__':
    print(f'Added {sync_challenges()} missing challenges.')
