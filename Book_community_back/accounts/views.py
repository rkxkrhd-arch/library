# accounts/views.py
import datetime
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Attendance, Purchase
from .serializers import UserSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    # 1. 유저 확인
    user = authenticate(username=username, password=password)
    
    if user is not None:
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id': user.id,
                'username': user.username,
                'nickname': getattr(user, 'nickname', user.username) 
            }
        })
        
    return Response({'error': '로그인 실패'}, status=status.HTTP_400_BAD_REQUEST)

# 2. 유저 정보를 조회하기 위한 함수
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_info(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


# 3. 출석 현황 조회 (매주 월요일 리셋 로직 포함)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def attendance_status(request):
    """현재 포인트와 '이번 주(월~일)' 출석 현황을 반환"""
    user = request.user
    today = timezone.now().date()
    
    # 이번 주 월요일 날짜 계산
    start_of_week = today - datetime.timedelta(days=today.weekday())
    
    # 이번 주 월요일부터 오늘까지의 출석 기록 조회
    current_week_attendances = Attendance.objects.filter(
        user=user, 
        date__gte=start_of_week, 
        date__lte=today
    )
    
    # 월~일(7일)짜리 체크 리스트 생성
    attendance_days = [False] * 7
    for attendance in current_week_attendances:
        weekday_index = attendance.date.weekday()
        attendance_days[weekday_index] = True

    # 오늘 이미 출석했는지 여부
    today_attended = Attendance.objects.filter(user=user, date=today).exists()

    return Response({
        'points': user.points,
        'attendance_days': attendance_days,
        'today_attended': today_attended
    })


# 4. 출석 체크 수행
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def attendance_check(request):
    """출석 체크 수행 및 100포인트 지급 (하루 1번 제한)"""
    user = request.user
    today = timezone.now().date()

    # 중복 출석 방지
    if Attendance.objects.filter(user=user, date=today).exists():
        return Response({'message': '이미 오늘 출석하셨습니다.'}, status=400)

    # 출석 기록 생성 및 포인트 지급
    Attendance.objects.create(user=user, date=today)
    user.points += 100000
    user.save()

    # 최신 출석 상태 계산
    start_of_week = today - datetime.timedelta(days=today.weekday())
    current_week_attendances = Attendance.objects.filter(user=user, date__gte=start_of_week)
    
    attendance_days = [False] * 7
    for attendance in current_week_attendances:
        attendance_days[attendance.date.weekday()] = True

    return Response({
        'message': '출석 완료! 100000포인트가 지급되었습니다.',
        'points': user.points,
        'attendance_days': attendance_days,
        'today_attended': True
    })


# 5. 구매 목록 반환
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def purchase_list(request):
    """구매 목록 반환"""
    purchases = Purchase.objects.filter(user=request.user)
    data = [{'item_name': p.item_name} for p in purchases]
    return Response(data)


# 6. 아이템 구매 처리
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def purchase_item(request):
    """아이템 구매 처리"""
    user = request.user
    name = request.data.get('name')
    price = request.data.get('price')

    if user.points < price:
        return Response({'message': '포인트 부족'}, status=400)

    user.points -= price
    user.save()

    Purchase.objects.create(user=user, item_name=name)

    return Response({'points': user.points})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def apply_item(request):
    user = request.user
    item_name = request.data.get('item_name')
    
    print(f"DEBUG: 서버가 받은 item_name -> {item_name}")
    
    if not item_name:
        return Response({'error': 'item_name이 제공되지 않았습니다.'}, status=400)
        
    try:
        # 1. 현재 로그인한 유저가 이 아이템 이름을 진짜 구매했는지 검증
        if not Purchase.objects.filter(user=user, item_name=item_name).exists():
            return Response({'error': '구매 내역에 없는 아이템입니다.'}, status=400)
            
        # 2. 아이템 이름에 따라 뱃지인지 색상인지 판별하여 유저 모델에 바로 착용
        if "색상" in item_name or "레드" in item_name:
            user.equipped_color = item_name
            message = f"닉네임 색상이 [{item_name}]으로 변경되었습니다."
        else:
            user.equipped_badge = item_name
            message = f"뱃지가 [{item_name}]으로 장착되었습니다."
            
        user.save() # DB 유저 테이블에 최종 저장
        return Response({'message': message}, status=200)
        
    except Exception as e:
        return Response({'error': str(e)}, status=400)