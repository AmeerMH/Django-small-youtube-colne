from django import forms
from .models import Video


class VideoUploadForm(forms.Form):
   title= forms.CharField(max_length=255, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter title here'}))
   description = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Enter description here', 'rows': 5}) , required=False)
   video_file = forms.FileField(widget=forms.ClearableFileInput(attrs={'class': 'form-input', "accept": "video/*"}))
   
   def clean_video_file(self):
       file = self.cleaned_data.get('video_file')
       if file:
           if file.size > 100 * 1024 * 1024:  # 100MB limit
               raise forms.ValidationError("File size must be under 100MB.")
           if not file.content_type.startswith('video/'):
               raise forms.ValidationError("Only video files are allowed.")
       return file
   