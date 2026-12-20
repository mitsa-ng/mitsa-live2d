import json,sys
r=json.load(open(sys.argv[1]+'/export_report.json'))
print('moc3', r['moc3_validation'].get('ok'), 'vts', r['vts_validation'].get('ok'), 'dropped', r['export_losses'].get('total_dropped'))
def find(o,k):
    if isinstance(o,dict):
        for a,b in o.items():
            if a==k: yield b
            yield from find(b,k)
    elif isinstance(o,list):
        for x in o: yield from find(x,k)
print('physics_unmatched_outputs', list(find(r,'physics_unmatched_outputs')))
