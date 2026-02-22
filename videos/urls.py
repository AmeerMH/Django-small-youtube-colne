from django.urls import path
from . import views

app_name = 'videos'
urlpatterns = [
    path('', views.video_list, name='video_list'),
    path('upload/', views.video_upload_page, name='video_upload_page'),
    path('upload/submit/', views.video_upload, name='video_upload'),
    path('<int:pk>/', views.video_detail, name='detail'),
    path('channel/<str:username>/', views.channel_page, name='channel'),
    path('<int:pk>/vote/', views.vote_video, name='vote_video'),
]