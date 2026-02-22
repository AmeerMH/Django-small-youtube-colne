from django.shortcuts import render , get_object_or_404, redirect
from django.views import View
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from httpx import request
from .models import Video,VideoLike
from .forms import VideoUploadForm
from .imagekit_client import upload_thumbnail, upload_video
from django.views.decorators.http import require_POST


@login_required
@require_POST
def video_upload(request):
    form = VideoUploadForm(request.POST, request.FILES)
    if form.is_valid():
        video_file = form.cleaned_data['video_file']
        custom_thumbnail = request.POST.get("thumbnail_data", "")
        print("Custom thumbnail data:", custom_thumbnail[:30])  # Log the beginning of the thumbnail data for debugging
        try:
            result = upload_video(
                file_data=video_file.read(),
                file_name=video_file.name
            )

            thumbnail_url = ""
            if custom_thumbnail and custom_thumbnail.startswith("data:image"):
                try:
                    base_name = video_file.name.rsplit(".", 1)[0]
                    thumb_result = upload_thumbnail(
                        file_data=custom_thumbnail,
                        file_name=base_name + "_thumb.jpg"
                    )
                    thumbnail_url = thumb_result["url"]
                except Exception as e:
                    print(e)
                    pass

            video = Video.objects.create(
                user=request.user,
                title=form.cleaned_data['title'],
                description=form.cleaned_data['description'],
                file_id=result["file_id"],
                video_url=result["url"],
                thumbnail_url=thumbnail_url,
            )

            return JsonResponse({
                "success": True,
                "video_id": video.id,
                "message": "Video uploaded successfully"
            })
        except Exception as e:
            print(e)
            return JsonResponse({"success": False, "error": str(e)})

    errors = []
    for field, field_errors in form.errors.items():
        for error in field_errors:
            errors.append(f"{field}: {error}" if field != "__all__" else error)
            print(f"Validation error in field '{field}': {error}")  # Log each validation error for debugging
    return JsonResponse({"success": False, "errors": ";".join(errors)})

    
@login_required
def video_upload_page(request):
    return render(request, 'videos/upload.html', {'form': VideoUploadForm()})    

def video_list(request):
    videos = Video.objects.all()
    return render(request, 'videos/list.html', {'videos': videos})

def video_detail(request, pk):
    video = get_object_or_404(Video, id=pk)
    video.views += 1
    video.save()
    
    user_vote = 0
    if request.user.is_authenticated:
        try:
            video_like = VideoLike.objects.get(user=request.user, video=video)
            user_vote = video_like.value
        except VideoLike.DoesNotExist:
            user_vote = 0
    
    return render(request, 'videos/detail.html', {
        'video': video,
        'user_vote': user_vote
    })

def channel_page(request, username):
    videos = Video.objects.filter(user__username=username)
    return render(request, 'videos/channel.html', {'videos': videos, 'channel_name': username})

@login_required
@require_POST
def vote_video(request, pk):
    video = get_object_or_404(Video, id=pk)
    vote_type = request.POST.get('vote')
    
    if vote_type not in ['like', 'dislike']:
        return JsonResponse({"success": False, "error": "Invalid vote type"})
    
    vote_value = VideoLike.LIKE if vote_type == 'like' else VideoLike.DISLIKE
    
    try:
        video_like, created = VideoLike.objects.get_or_create(
            user=request.user,
            video=video,
            defaults={'value': vote_value}
        )
        
        # If the like already exists
        if not created:
            old_value = video_like.value
            
            # If clicking the same vote, remove it
            if old_value == vote_value:
                if vote_value == VideoLike.LIKE:
                    video.likes -= 1
                else:
                    video.dislikes -= 1
                video_like.delete()
                video.save()
                
                return JsonResponse({
                    "success": True,
                    "message": f"Vote removed",
                    "likes": video.likes,
                    "dislikes": video.dislikes,
                    "user_vote": 0
                })
            
            # If switching vote
            else:
                if old_value == VideoLike.LIKE:
                    video.likes -= 1
                    video.dislikes += 1
                else:
                    video.dislikes -= 1
                    video.likes += 1
                
                video_like.value = vote_value
                video_like.save()
                video.save()
                
                return JsonResponse({
                    "success": True,
                    "message": f"Vote changed",
                    "likes": video.likes,
                    "dislikes": video.dislikes,
                    "user_vote": vote_value
                })
        
        # New vote created
        else:
            if vote_value == VideoLike.LIKE:
                video.likes += 1
            else:
                video.dislikes += 1
            video.save()
            
            return JsonResponse({
                "success": True,
                "message": f"Video {vote_type}d",
                "likes": video.likes,
                "dislikes": video.dislikes,
                "user_vote": vote_value
            })
    
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})    