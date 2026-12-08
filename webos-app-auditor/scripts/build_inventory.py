#!/usr/bin/env python3
"""Consolida inventário de apps webOS exportado (somente leitura; NÃO conecta à TV).

Uso:
 python scripts/build_inventory.py --list-apps apps.txt --launch-points launchpoints.txt --out-dir auditoria

Aceita JSON puro ou texto da saída do luna-send contendo um objeto JSON.
Não classifica a segurança e não faz remoção.
"""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re


def read_json_objects(path):
    if not path:
        return []
    content = Path(path).read_text(encoding='utf-8-sig', errors='replace')
    decoder = json.JSONDecoder()
    candidates = []
    for match in re.finditer(r'[\{\[]', content):
        try:
            obj, size = decoder.raw_decode(content[match.start():])
            if isinstance(obj, (dict, list)):
                candidates.append(obj)
        except json.JSONDecodeError:
            continue
    if not candidates:
        raise ValueError(f'Nenhuma resposta JSON encontrada em {path}')
    # Favor resposta envelopada: o primeiro objeto da resposta, e não objetos internos.
    return candidates


def find_records(objs, keys):
    for obj in objs:
        if isinstance(obj, list):
            if all(isinstance(v, dict) for v in obj):
                return obj
        if not isinstance(obj, dict):
            continue
        if obj.get('returnValue') is False:
            continue
        for k in keys:
            value = obj.get(k)
            if isinstance(value, list):
                return [v for v in value if isinstance(v, dict)]
            if isinstance(value, dict):
                for x in ('apps', 'launchPoints', 'results'):
                    if isinstance(value.get(x), list):
                        return [v for v in value[x] if isinstance(v, dict)]
    return []


def clean(x):
    return str(x).strip() if x is not None else ''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--list-apps', help='Arquivo com saída do listApps')
    parser.add_argument('--launch-points', help='Arquivo com saída do listLaunchPoints')
    parser.add_argument('--out-dir', default='auditoria-webos')
    parser.add_argument('--model', default='não confirmado')
    parser.add_argument('--firmware', default='não confirmado')
    parser.add_argument('--tv-ip', default='', help='IP apenas como identificador do snapshot')
    args = parser.parse_args()
    if not (args.list_apps or args.launch_points):
        parser.error('Informe pelo menos --list-apps ou --launch-points')

    apps = find_records(read_json_objects(args.list_apps), ('apps', 'appList', 'applications')) if args.list_apps else []
    points = find_records(read_json_objects(args.launch_points), ('launchPoints', 'launchpoints', 'apps')) if args.launch_points else []
    if not apps and not points:
        raise SystemExit('ERRO: nenhum app encontrado. Verifique se a API respondeu corretamente; não criar inventário vazio.')

    store = {}
    for source, collection in (('listApps', apps), ('listLaunchPoints', points)):
        for a in collection:
            app_id = clean(a.get('appId') or a.get('id') or a.get('applicationId'))
            if not app_id:
                continue
            item = store.setdefault(app_id, {'id': app_id, 'name': '', 'version': '', 'app_type': '', 'path': '', 'sources': []})
            item['name'] = item['name'] or clean(a.get('title') or a.get('name') or a.get('appName'))
            item['version'] = item['version'] or clean(a.get('version'))
            item['app_type'] = item['app_type'] or clean(a.get('type'))
            item['path'] = item['path'] or clean(a.get('folderPath') or a.get('appDir') or a.get('path'))
            if source not in item['sources']:
                item['sources'].append(source)

    rows = sorted(store.values(), key=lambda x: (x['name'] or x['id']).casefold())
    for i, row in enumerate(rows, 1):
        row.update({'number': i, 'description': 'Função não investigada', 'category': '?', 'risk': 'A analisar', 'recommendation': 'Manter até investigar', 'dependencies': [], 'evidence': [], 'restore_method': 'A determinar'})

    output = Path(args.out_dir)
    output.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    snapshot = {
        'snapshot_id': stamp,
        'collected_at_utc': datetime.now(timezone.utc).isoformat(),
        'model': args.model,
        'firmware': args.firmware,
        'tv_ip': args.tv_ip,
        'sources': {'listApps': bool(apps), 'listLaunchPoints': bool(points)},
        'warning': 'Inventário inicial; classificação e pesquisa dos aplicativos pendentes.',
        'apps': rows,
    }
    (output / f'inventory-{stamp}.json').write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding='utf-8')
    (output / 'latest-inventory.json').write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding='utf-8')

    fields = ['number', 'name', 'id', 'version', 'app_type', 'category', 'description', 'risk', 'recommendation', 'path', 'sources']
    with (output / f'inventory-{stamp}.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        for row in rows:
            writer.writerow(['; '.join(row[k]) if isinstance(row[k], list) else row.get(k, '') for k in fields])
    markdown = [f'# Inventário webOS ({stamp})', '', f'Modelo: {args.model} | Firmware: {args.firmware} | Apps detectados: {len(rows)}', '',
                '> Classificação preliminar: todas as funções e riscos devem ser investigados antes da remoção.', '',
                '| Nº | App | ID | Origem | Função | Categoria |', '|---:|---|---|---|---|---|']
    for row in rows:
        markdown.append(f"| {row['number']} | {row['name'].replace('|', '/')} | `{row['id']}` | {', '.join(row['sources'])} | A investigar | ? |")
    (output / f'inventory-{stamp}.md').write_text('\n'.join(markdown)+'\n', encoding='utf-8')
    print(f'{len(rows)} apps inventariados em {output.resolve()}; nenhum comando enviado à TV.')


if __name__ == '__main__':
    main()
