import requests

try:
    r = requests.get('http://localhost:5000/')
    print(r.status_code)
    if r.status_code != 200:
        exit(1)
    print(r.text)
    r = requests.get('http://localhost:5000/shift')
    print(r.status_code)
    if r.status_code != 200:
        exit(1)
    print(r.text)
    # проверяем страницу верификации и заголовок с хэшем
    r = requests.get('http://localhost:5000/verify')
    print(r.status_code)
    print(r.headers.get('X-Verify-Hash'))
    print(r.text)
    if r.status_code != 200 or len(r.headers.get('X-Verify-Hash', '')) != 64:
        exit(1)
except:
    exit(1)
