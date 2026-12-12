from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema

from rest_framework import filters, generics, serializers, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle
from rest_framework.views import APIView

from watchlist_app.api.pagination import WatchListCPagination

from watchlist_app.api.permissions import (IsAdminOrReadOnly,
                                           IsReviewUserOrReadOnly)

from watchlist_app.api.serializers import (ReviewSerializer,
                                           StreamPlatformSerializer,
                                           WatchListSerializer)

from watchlist_app.api.throttling import (ReviewCreateThrottle,
                                          ReviewListThrottle)
from watchlist_app.models import Review, StreamPlatform, WatchList

class UserReview(generics.ListAPIView):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        username = self.request.query_params.get('username', None)
        return Review.objects.filter(user_review__username=username).select_related(
            "user_review"
        )

class WatchListGV(generics.ListCreateAPIView):
    queryset = WatchList.objects.select_related("Platform")
    serializer_class = WatchListSerializer
    pagination_class = WatchListCPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["Platform__name", "active"]
    search_fields = ["title", "storyline", "Platform__name"]
    ordering_fields = ["avg_rating", "created", "title"]

class WatchListAV(APIView):
    permission_classes = [IsAdminOrReadOnly]
    serializer_class = WatchListSerializer

    @extend_schema(operation_id="watchlist_list")
    def get(self, request):
        movies = WatchList.objects.select_related("Platform")
        serializer = WatchListSerializer(movies, many=True)
        return Response(serializer.data)
    
    def post(self,request):
        serializer=WatchListSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        else:
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)



class WatchListDetailAV(APIView):
    permission_classes = [IsAdminOrReadOnly]
    serializer_class = WatchListSerializer
    
    @extend_schema(operation_id="watchlist_retrieve")
    def get(self, request, pk):
        try:
            movie = WatchList.objects.select_related("Platform").get(pk=pk)
        except WatchList.DoesNotExist:
            return Response({'error': 'not found'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = WatchListSerializer(movie)
        return Response(serializer.data)
    def put(self, request, pk):
        movie = WatchList.objects.select_related("Platform").get(pk=pk)
        serializer=WatchListSerializer(movie, data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            
            return Response(serializer.data)
        else:
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    def delete(self, request, pk):
        movie = WatchList.objects.select_related("Platform").get(pk=pk)
        movie.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class StreamPlatformVS(viewsets.ViewSet):
    permission_classes = [IsAdminOrReadOnly]
    queryset = StreamPlatform.objects.all()
    serializer_class = StreamPlatformSerializer

    def get_queryset(self):
        return StreamPlatform.objects.prefetch_related("watchlist__Platform")
    
    def list(self,request):
        queryset = self.get_queryset()
        serializer=StreamPlatformSerializer(queryset, many=True,context={'request':self.request})
        return Response(serializer.data)
    
    def retrieve(self, request, pk=None):
        queryset = self.get_queryset()
        platform=get_object_or_404(queryset, pk=pk)
        serializer=StreamPlatformSerializer(platform, context={'request':request})
        return Response(serializer.data)
    
    
    def create(self, request):
        serializer=StreamPlatformSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    
    def update(self, request, pk=None):
        platform = get_object_or_404(StreamPlatform, pk=pk)
        serializer = StreamPlatformSerializer(platform, data=request.data,partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    
    
    def destroy(self, request, pk=None):
        platform=StreamPlatform.objects.get(pk=pk)
        platform.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



class ReviewCreate(generics.CreateAPIView):
    serializer_class = ReviewSerializer
    throttle_classes = [ReviewCreateThrottle]
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Review.objects.select_related("user_review")
    
    def perform_create(self, serializer):
        pk = self.kwargs.get("pk")
        watchlist = WatchList.objects.get(pk=pk)
        
        user_review = self.request.user
        review_queryset = Review.objects.filter(watchlist=watchlist, user_review=user_review)
        
        
        if review_queryset.exists():
            raise serializers.ValidationError("You have already reviewed this watchlist item!")
        
        
        if watchlist.number_of_ratings==0:
            watchlist.avg_rating = serializer.validated_data["rating"]
        else:
            watchlist.avg_rating = (
                watchlist.avg_rating + serializer.validated_data["rating"]
            ) / 2
        
        
        watchlist.number_of_ratings = watchlist.number_of_ratings + 1
        watchlist.save()
        
        serializer.save(watchlist=watchlist, user_review=user_review)

class ReviewList(generics.ListAPIView):
    queryset = Review.objects.none()
    serializer_class = ReviewSerializer
    throttle_classes = [ReviewListThrottle, AnonRateThrottle]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["user_review__username", "active"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Review.objects.none()
        pk = self.kwargs["pk"]
        return Review.objects.filter(watchlist=pk).select_related("user_review")

    
class ReviewDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsReviewUserOrReadOnly]
    queryset = Review.objects.select_related("user_review")
    serializer_class = ReviewSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "review-detail"
