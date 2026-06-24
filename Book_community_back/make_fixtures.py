import requests
import json
import os
import time  # API 호출 시 딜레이를 주기 위해 추가
from dotenv import load_dotenv

# .env 파일에서 환경변수 불러오기
load_dotenv()

# 알라딘 API 설정
TTB_KEY = os.environ.get('ALADIN_TTB_KEY')
URL = 'http://www.aladin.co.kr/ttb/api/ItemList.aspx'

fixtures = []
pk_counter = 1  # 1부터 500까지 고유한 PK를 부여하기 위한 변수

print("데이터 수집을 시작합니다...")

# start(페이지)를 1부터 10까지 반복 (50개 * 10페이지 = 총 500개)
for page in range(1, 11):
    params = {
        'ttbkey': TTB_KEY,
        'QueryType': 'Bestseller',  # 베스트셀러
        'MaxResults': 50,           # 1회 최대 50개 고정
        'start': page,              # 페이지 번호 (1~10)
        'SearchTarget': 'Book',
        'output': 'js',             
        'Version': '20131101'
    }

    response = requests.get(URL, params=params)

    if response.status_code == 200:
        data = response.json()
        items = data.get('item', [])
        
        for item in items:
            fixture = {
                "model": "books.book",
                "pk": pk_counter,
                "fields": {
                    "title": item.get('title', ''),
                    "author": item.get('author', ''),
                    "publisher": item.get('publisher', ''),
                    "pub_date": item.get('pubDate', ''),
                    "isbn": item.get('isbn13', ''),
                    "description": item.get('description', ''),
                    "cover_image": item.get('cover', ''),
                    "category_name": item.get('categoryName', ''),
                }
            }
            fixtures.append(fixture)
            pk_counter += 1
            
        print(f"{page}페이지 수집 완료... (현재 누적: {len(fixtures)}개)")
    else:
        print(f"API 호출 실패: {page}페이지, 상태 코드 {response.status_code}")
        break  # 에러 발생 시 반복문 중단
        
    # 짧은 시간에 너무 많은 요청을 보내면 API 서버에서 차단당할 수 있으므로 0.5초씩 대기
    time.sleep(0.5)

# fixtures 폴더가 없다면 생성
os.makedirs('books/fixtures', exist_ok=True)

# 변환된 데이터를 books/fixtures/books.json 파일로 저장
with open('books/fixtures/books.json', 'w', encoding='utf-8') as f:
    json.dump(fixtures, f, ensure_ascii=False, indent=4)
    
print(f"🎉 성공적으로 총 {len(fixtures)}개의 데이터가 books.json Fixture 파일에 저장되었습니다!")