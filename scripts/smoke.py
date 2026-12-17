"""Contrôles HTTP et métriques ; écrit les résultats réels en JSON sur stdout."""
import argparse
import json
import re
from common import get


def samples(text, name, **wanted):
    result = []
    for line in text.splitlines():
        match = re.match(r'^'+re.escape(name)+r'\{([^}]*)\}\s+(\S+)', line)
        if match:
            labels = dict(re.findall(r'(\w+)="([^"]*)"', match[1]))
            if all(labels.get(k) == v for k, v in wanted.items()):
                result.append(float(match[2]))
    assert result, (name, wanted)
    return sum(result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://127.0.0.1:8000')
    args = parser.parse_args()
    base = args.base.rstrip('/')
    evidence = {'base': base, 'http': []}

    def call(path, expected):
        status, body, ct = get(base+path)
        assert status == expected, (path, status, body)
        assert 'application/json' in ct, ct
        obj = json.loads(body)
        evidence['http'].append({'path':path,'status':status,'body':obj})
        return obj

    def metrics():
        status, body, ct = get(base+'/metrics')
        assert status == 200 and 'text/plain' in ct, (status, ct)
        return body

    assert call('/health', 200) == {'status':'ok','records':150}
    before = metrics()
    assert samples(metrics(),'http_requests_total') == samples(before,'http_requests_total')
    items = call('/flowers?species=setosa&limit=2', 200)
    assert (items['total'], items['returned']) == (50,2)
    assert items['items'][0] == {'species':'setosa','sepal_length_cm':5.1,'sepal_width_cm':3.5,'petal_length_cm':1.4,'petal_width_cm':0.2}
    summary = call('/stats?species=setosa',200)
    assert summary == {'species':'setosa','count':50,'averages_cm':{'sepal_length':5.006,'sepal_width':3.428,'petal_length':1.462,'petal_width':0.246}}
    assert call('/stats',200)['count'] == 150
    assert call('/flowers?species=inconnue',422)['detail']
    assert call('/flowers?limit=0',422)['detail']
    assert call('/flowers?species=virginica&offset=50',200)['items'] == []
    call('/health',200)
    after = metrics()
    checks = {
        'business_requests_delta': samples(after,'http_requests_total')-samples(before,'http_requests_total'),
        'business_errors_422_delta': samples(after,'http_requests_total',status='422')-samples(before,'http_requests_total',status='422'),
        'duration_observations_delta': samples(after,'http_request_duration_seconds_count')-samples(before,'http_request_duration_seconds_count'),
        'duration_sum_seconds_delta': samples(after,'http_request_duration_seconds_sum')-samples(before,'http_request_duration_seconds_sum'),
        'metrics_scrapes_excluded': samples(metrics(),'http_requests_total')==samples(after,'http_requests_total'),
    }
    assert checks['business_requests_delta']==6 and checks['business_errors_422_delta']==2, checks
    assert checks['duration_observations_delta']==6 and checks['duration_sum_seconds_delta']>0, checks
    assert checks['metrics_scrapes_excluded'], checks
    evidence['metrics_checks']=checks
    evidence['result']='PASS'
    print(json.dumps(evidence,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
