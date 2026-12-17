"""Vérifie la collecte et Grafana après le trafic. À exécuter dans le conteneur API."""
import json
import time
from urllib.parse import urlencode
from common import get_json

PROM='http://prometheus:9090'
GRAF='http://grafana:3000'
QUERIES={
    'up':'up{job="api"}',
    'traffic_req_per_s':'sum(rate(http_requests_total{job="api"}[1m]))',
    'errors_req_per_s':'sum(rate(http_requests_total{job="api",status=~"[45].."}[1m]))',
    'latency_p95_s':'histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{job="api"}[1m])))',
}


def query(base, expr):
    result=get_json(base+'/api/v1/query?'+urlencode({'query':expr}))
    assert result['status']=='success', result
    values=result['data']['result']
    assert len(values)==1, result
    return float(values[0]['value'][1])


def main():
    for i in range(8):
        try:
            values={name:query(PROM,expr) for name,expr in QUERIES.items()}
            assert values['up']==1 and all(values[k]>0 for k in QUERIES if k!='up'), values
            targets=get_json(PROM+'/api/v1/targets')['data']['activeTargets']
            api_target=next(t for t in targets if t['labels'].get('job')=='api')
            assert api_target['health']=='up' and api_target['scrapeUrl']=='http://api:8000/metrics',api_target
            source=get_json(GRAF+'/api/datasources/uid/iris-prometheus')
            assert source['url']==PROM and source['type']=='prometheus',source
            dashboard=get_json(GRAF+'/api/dashboards/uid/iriscloud')['dashboard']
            assert len(dashboard['panels'])==3
            assert {p['targets'][0]['expr'] for p in dashboard['panels']}==set(QUERIES.values())-{QUERIES['up']}
            # Valide également le chemin réseau Grafana -> Prometheus (proxy).
            proxy=GRAF+'/api/datasources/proxy/uid/iris-prometheus'
            grafana_values={name:query(proxy,expr) for name,expr in QUERIES.items()}
            assert grafana_values['up']==1 and all(grafana_values[k]>0 for k in QUERIES if k!='up'), grafana_values
            print(json.dumps({'result':'PASS','prometheus_target':{'health':api_target['health'],'scrape_url':api_target['scrapeUrl']},'prometheus_values':values,'grafana_values':grafana_values,'dashboard':dashboard['title'],'panels':[p['title'] for p in dashboard['panels']]},indent=2,ensure_ascii=False))
            return
        except Exception as error:
            if i==7:
                raise
            time.sleep(2)


if __name__=='__main__':
    main()
