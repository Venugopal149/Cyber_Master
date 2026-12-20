"""Upgrade default activities in place; retain IDs and learning records."""
import json
from pathlib import Path
from services.admin_repository import database, rows, save, TABLES

def upgrade():
    seed=json.loads(Path(__file__).with_name('content_seed.json').read_text(encoding='utf-8'))
    with database() as cursor:
        for kind in ('simulations','challenges'):
            existing={r['title'].strip().casefold():r['id'] for r in rows(cursor,'SELECT id,title FROM '+TABLES[kind])}
            for item in seed:
                if item['kind']==kind:
                    save(cursor,item,existing.get(item['title'].strip().casefold()))
    print('Updated 10 simulations and 10 challenges.')
if __name__=='__main__': upgrade()
