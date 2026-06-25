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


@api_view(['GET'])
@permission_classes([AllowAny]) 
def recommend_books(request):
    # 1. 로그인한 유저인 경우 (맞춤형 추천)
    if request.user.is_authenticated:
        user = request.user
        
        viewed_book_ids = ViewHistory.objects.filter(user=user).values_list('book_id', flat=True)
        
        favorite_category_data = ViewHistory.objects.filter(user=user) \
            .values('book__category_name') \
            .annotate(category_count=Count('book__category_name')) \
            .order_by('-category_count') \
            .first()

        # 3번 이상 본 카테고리가 있을 때
        if favorite_category_data and favorite_category_data['category_count'] >= 1:
            raw_category = favorite_category_data['book__category_name']
            main_category = raw_category.split('>')[1] if '>' in raw_category else raw_category
            
            # 대분류 단어가 포함된(__contains) 모든 안 본 책 검색
            base_query = Book.objects.filter(category_name__contains=main_category).exclude(id__in=viewed_book_ids)

            available_count = base_query.count()
            
            if available_count >= 6:
                recommended_books = base_query.order_by('?')[:6]
            else:
                # 부족하면 다른 카테고리의 안 본 책으로 채우기
                shortage = 6 - available_count
                recommended_books = list(base_query.order_by('?'))
                
                extra_books = Book.objects.exclude(id__in=viewed_book_ids) \
                    .exclude(category_name__contains=main_category) \
                    .order_by('?')[:shortage]
                
                recommended_books.extend(list(extra_books))
        else:
            # 조회한 책은 안 나오도록
            recommended_books = Book.objects.exclude(id__in=viewed_book_ids).order_by('?')[:6]

    # 로그인하지 않은 게스트 유저인 경우 (기본 랜덤 6권)
    else:
        recommended_books = Book.objects.order_by('?')[:6]

    serializer = BookSerializer(recommended_books, many=True)
    return Response(serializer.data)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chatbot_response(request):
    user_message = request.data.get('message', '')
    mode = request.data.get('mode', 'idea')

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
        return Response({'reply': "앗, AI 서버와 통신 중 문제가 발생했습니다."}, status=500)



@api_view(['GET'])
@permission_classes([AllowAny])
def book_list(request):
    category_query = request.query_params.get('category', '')
    search_query = request.query_params.get('search', '')
    
    books = Book.objects.all()

    if category_query:
        books = books.filter(category_name__contains=category_query)
    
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
                    simplified = f"{parts[0]}>{parts[1]}" if len(parts) >= 2 else parts[0]
                    categories.add(simplified)
            result = [{'id': cat, 'name': cat} for cat in sorted(list(categories))]
            return Response(result)
    except Exception as e:
        return Response({'error': str(e)}, status=500)
    

@api_view(['GET'])
@permission_classes([AllowAny])
def book_detail(request, pk):
    print(f"DEBUG: book_detail 뷰에 들어왔습니다! 요청한 책 PK: {pk}")
    
    try:
        book = Book.objects.get(pk=pk)
        
        if request.user.is_authenticated:
            history = ViewHistory.objects.create(user=request.user, book=book)
            print(f"DEBUG: 기록 저장 성공! 생성된 DB ID: {history.id}")
        else:
            print("DEBUG: 로그인하지 않은 게스트라 기록을 저장하지 않습니다.")
            
        serializer = BookSerializer(book)
        return Response(serializer.data)
        
    except Book.DoesNotExist:
        return Response({'error': '책을 찾을 수 없습니다.'}, status=404)