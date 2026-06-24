from django.db.models import Count, Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.conf import settings
from openai import OpenAI
import json
import os

from .models import Book, ViewHistory
from .serializers import BookSerializer
from dotenv import load_dotenv
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GPT_API_KEY"),
    base_url=os.getenv("GMS_URL")
)

# 2. ⭐️ 비로그인 사용자 허용 데코레이터 추가
@api_view(['GET'])
@permission_classes([AllowAny]) 
def recommend_books(request):
    # 1. 로그인한 유저인 경우 (맞춤형 추천)
    if request.user.is_authenticated:
        user = request.user
        
        # 유저의 가장 많이 본 카테고리 추출
        favorite_category_data = ViewHistory.objects.filter(user=user) \
            .values('book__category_name') \
            .annotate(category_count=Count('book__category_name')) \
            .order_by('-category_count') \
            .first()

        # 조회 기록이 있는 경우
        if favorite_category_data:
            target_category = favorite_category_data['book__category_name']
            viewed_book_ids = ViewHistory.objects.filter(user=user).values_list('book_id', flat=True)

            # 해당 카테고리에서 안 본 책 최대 5권 랜덤 추천
            recommended_books = Book.objects.filter(category_name=target_category) \
                .exclude(id__in=viewed_book_ids) \
                .order_by('?')[:5]

            # 만약 추천할 책이 5권 미만이면 다른 책으로 채우기
            if recommended_books.count() < 5:
                shortage = 5 - recommended_books.count()
                extra_books = Book.objects.exclude(id__in=viewed_book_ids) \
                    .exclude(category_name=target_category) \
                    .order_by('?')[:shortage]
                
                recommended_books = list(recommended_books) + list(extra_books)

        # 로그인했지만 조회 기록이 아예 없는 경우
        else:
            recommended_books = Book.objects.order_by('?')[:5]

    # 2. 로그인하지 않은 게스트 유저인 경우 (기본 랜덤 추천)
    else:
        recommended_books = Book.objects.order_by('?')[:5]

    serializer = BookSerializer(recommended_books, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chatbot_response(request):
    user_message = request.data.get('message', '')
    mode = request.data.get('mode', 'idea')

    # 프롬프트 엔지니어링: GPT에게 전문 작가 멘토의 역할을 부여합니다.
    if mode == 'idea':
        system_role = "당신은 베스트셀러 소설가입니다. 사용자의 키워드를 바탕으로 기발하고 흥미로운 스토리 아이디어와 세계관을 3가지 제안해 주세요."
    elif mode == 'plot':
        system_role = "당신은 전문 스토리텔러입니다. 사용자의 아이디어를 바탕으로 [발단-전개-위기-절정-결말]의 플롯을 탄탄하게 짜주세요."
    elif mode == 'grammar':
        system_role = "당신은 꼼꼼한 교정교열 전문가입니다. 사용자의 문장에서 맞춤법, 띄어쓰기, 어색한 부분을 교정하고 왜 그렇게 고쳤는지 친절하게 설명해 주세요."
    elif mode == 'style':
        system_role = "당신은 문장 스타일리스트입니다. 사용자의 문장을 더 유려하고 감성적이거나, 긴장감 넘치는 스타일로 다듬어서 2가지 버전으로 제안해 주세요."
    else:
        system_role = "당신은 창작을 돕는 친절한 AI 조수입니다."

    try:
        # GPT 모델에게 채팅 요청 보내기
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_role},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=1000,
        )
        
        reply = response.choices[0].message.content
        return Response({'reply': reply})

    except Exception as e:
        print(f"OpenAI API Error: {e}")
        return Response(
            {'reply': "앗, AI 서버와 통신 중 문제가 발생했습니다. API 키가 정확한지 확인해 주세요."}, 
            status=500
        )

from django.db.models import Q  # Q 모듈 임포트 필수!

@api_view(['GET'])
@permission_classes([AllowAny])
def book_list(request):
    category_query = request.query_params.get('category', '')
    search_query = request.query_params.get('search', '') # 프론트에서 보낸 search값 받기
    
    books = Book.objects.all()

    # 카테고리 필터링 (기존 로직)
    if category_query:
        books = books.filter(category_name__contains=category_query)
    
    # 검색어 필터링 (제목 또는 저자 포함 시)
    if search_query:
        books = books.filter(
            Q(title__contains=search_query) | 
            Q(author__contains=search_query)
        )
        
    serializer = BookSerializer(books, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def category_list(request):
    json_path = os.path.join(settings.BASE_DIR, 'books', 'fixtures', 'books.json')
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            categories = set()
            for item in data:
                full_cat = item.get('fields', item).get('category_name', '')
                if full_cat:
                    parts = full_cat.split('>')
                    # '국내도서>대분류' 형태만 추출
                    simplified = f"{parts[0]}>{parts[1]}" if len(parts) >= 2 else parts[0]
                    categories.add(simplified)
            
            result = [{'id': cat, 'name': cat} for cat in sorted(list(categories))]
            return Response(result)
    except Exception as e:
        return Response({'error': str(e)}, status=500)
    
@api_view(['GET'])
def book_detail(request, pk):
    try:
        book = Book.objects.get(pk=pk)
        serializer = BookSerializer(book)
        return Response(serializer.data)
    except Book.DoesNotExist:
        return Response({'error': '책을 찾을 수 없습니다.'}, status=404)