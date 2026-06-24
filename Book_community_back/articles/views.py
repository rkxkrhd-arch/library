from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

# 새로 추가된 Comment 모델과 Serializer를 임포트해야 합니다.
from .models import Article, Comment
from .serializers import ArticleListSerializer, ArticleSerializer, CommentSerializer

# ==========================================
# 게시글 (Article) 관련 API
# ==========================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def article_list(request):
    """게시글 목록 조회 및 작성 API (이미지 첨부 가능)"""
    if request.method == 'GET':
        articles = Article.objects.order_by('-id')
        serializer = ArticleListSerializer(articles, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # 이미지 파일이 포함된 경우 request.data에 자동으로 담깁니다.
        # 단, 클라이언트에서 요청을 보낼 때 'multipart/form-data' 형식으로 보내야 합니다.
        serializer = ArticleSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticatedOrReadOnly])
def article_detail(request, article_pk):
    """게시글 상세 조회, 수정, 삭제 API"""
    article = get_object_or_404(Article, pk=article_pk)
    
    if request.method == 'GET':
        # 이전 모델에서 조회수(views) 필드를 제거했으므로 해당 로직을 삭제했습니다.
        serializer = ArticleSerializer(article)
        return Response(serializer.data)
        
    elif request.method == 'PUT': # 게시글 수정 (이미지 수정 포함)
        if request.user == article.author:
            serializer = ArticleSerializer(article, data=request.data, partial=True)
            if serializer.is_valid(raise_exception=True):
                serializer.save()
                return Response(serializer.data)
        return Response({'detail': '수정 권한이 없습니다.'}, status=status.HTTP_403_FORBIDDEN)
        
    elif request.method == 'DELETE':
        if request.user == article.author:
            article.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response({'detail': '삭제 권한이 없습니다.'}, status=status.HTTP_403_FORBIDDEN)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def like_article(request, article_pk):
    """게시글 추천(좋아요) 토글 API"""
    article = get_object_or_404(Article, pk=article_pk)
    if request.user in article.like_users.all():
        article.like_users.remove(request.user)
        liked = False
    else:
        article.like_users.add(request.user)
        liked = True
    
    return Response({'liked': liked, 'likes_count': article.like_users.count()})


# ==========================================
# 댓글 (Comment) 관련 API
# ==========================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def comment_create(request, article_pk):
    """댓글 작성 API (이미지 첨부 가능)"""
    article = get_object_or_404(Article, pk=article_pk)
    serializer = CommentSerializer(data=request.data)
    
    if serializer.is_valid(raise_exception=True):
        comment = serializer.save(author=request.user, article=article)
        
        full_serializer = CommentSerializer(comment)
        return Response(full_serializer.data, status=status.HTTP_201_CREATED)

@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def comment_detail(request, article_pk, comment_pk):
    """댓글 수정 및 삭제 API"""
    # 보안과 정확성을 위해 해당 게시글(article_pk)에 속한 댓글(comment_pk)인지 확인합니다.
    comment = get_object_or_404(Comment, pk=comment_pk, article_id=article_pk)
    
    if request.method == 'PUT': # 댓글 수정
        if request.user == comment.author:
            serializer = CommentSerializer(comment, data=request.data, partial=True)
            if serializer.is_valid(raise_exception=True):
                serializer.save()
                return Response(serializer.data)
        return Response({'detail': '수정 권한이 없습니다.'}, status=status.HTTP_403_FORBIDDEN)
        
    elif request.method == 'DELETE':
        if request.user == comment.author:
            comment.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response({'detail': '삭제 권한이 없습니다.'}, status=status.HTTP_403_FORBIDDEN)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def like_comment(request, article_pk, comment_pk):
    """댓글 추천(좋아요) 토글 API"""
    comment = get_object_or_404(Comment, pk=comment_pk, article_id=article_pk)
    
    if request.user in comment.like_users.all():
        comment.like_users.remove(request.user)
        liked = False
    else:
        comment.like_users.add(request.user)
        liked = True
        
    return Response({'liked': liked, 'likes_count': comment.like_users.count()})


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticatedOrReadOnly])
def article_detail(request, article_pk):
    """게시글 상세 조회 (조회수 증가), 수정, 삭제 API"""
    article = get_object_or_404(Article, pk=article_pk)
    
    if request.method == 'GET':
        # 조회수 증가 로직 복구
        article.views += 1
        article.save()
        
        serializer = ArticleSerializer(article)
        return Response(serializer.data)
        
    elif request.method == 'PUT': # 게시글 수정 (이미지 수정 포함)
        if request.user == article.author:
            serializer = ArticleSerializer(article, data=request.data, partial=True)
            if serializer.is_valid(raise_exception=True):
                serializer.save()
                return Response(serializer.data)
        return Response({'detail': '수정 권한이 없습니다.'}, status=status.HTTP_403_FORBIDDEN)
        
    elif request.method == 'DELETE':
        if request.user == article.author:
            article.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response({'detail': '삭제 권한이 없습니다.'}, status=status.HTTP_403_FORBIDDEN)
