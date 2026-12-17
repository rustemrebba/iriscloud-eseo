"""Scénario : ~2 req/s pendant 65 s, avec erreurs volontaires (1 requête sur 5)."""
import argparse
from collections import Counter
import json
import time
from common import get


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',default='http://127.0.0.1:8000')
    parser.add_argument('--seconds',type=int,default=65)
    parser.add_argument('--rps',type=float,default=2)
    args=parser.parse_args()
    if args.seconds <= 0 or not 0 < args.rps <= 10:
        parser.error('seconds > 0 et 0 < rps <= 10')
    cases=[('/flowers?species=setosa&limit=5',200),('/stats?species=versicolor',200),
           ('/flowers?species=virginica&limit=3',200),('/stats',200),('/flowers?species=inconnue',422)]
    counts=Counter()
    start=time.monotonic()
    for i in range(int(args.seconds*args.rps)):
        path,expected=cases[i%len(cases)]
        status,_,_=get(args.base.rstrip('/')+path)
        if status != expected:
            raise RuntimeError(f'{path}: HTTP {status}, attendu {expected}')
        counts[str(status)]+=1
        time.sleep(max(0,start+(i+1)/args.rps-time.monotonic()))
    print(json.dumps({'duration_seconds':round(time.monotonic()-start,2),'requests':sum(counts.values()),'statuses':dict(counts)},indent=2))


if __name__=='__main__':
    main()
