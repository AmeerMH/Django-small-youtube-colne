import os
from imagekitio import ImageKit

# Initialize ImageKit clie

def _get_watermark_transformation(username: str):
    return (
        "l-text,",
        f"i-{username},",
        "lfo-bottom_left,",
        "lx-10,ly-10,",
        "fs-32,",
        "co-FFFFFF,",
        "bg-00000060,",
        "pa-4_8,",
        "l-end"
    )

def get_imagekit_client():
    return ImageKit()


def upload_video(file_data: bytes, file_name: str, folder: str = "videos") -> dict:
    public_key = os.environ.get("IMAGEKIT_PUBLIC_KEY")
    
    client = get_imagekit_client()
    
    respone = client.files.upload(
        file=file_data,
        file_name=file_name,
        folder=folder,
        public_key=public_key
    )
    return {
        "file_id": respone.file_id,
        "url": respone.url,
    }
    
def upload_thumbnail(file_data: bytes, file_name: str, folder: str = "thumbnails") -> dict:
    import base64
    public_key = os.environ.get("IMAGEKIT_PUBLIC_KEY")
    
    if file_data.startswith("data:"):
        base64_data = file_data.split(",")[1]
        file_data = base64.b64decode(base64_data)
    else:
        file_data = file_data.encode()  # Ensure it's bytes if it's a string    
    
    client = get_imagekit_client()
    
    response = client.files.upload(
        file_data=file_data,
        file_name=file_name,
        folder=folder,
        public_key=public_key
    )
    return {
        "file_id": response.file_id,
        "url": response.url,
    }
    
def get_optimized_video_url(base_url) -> str:
    if "?" in base_url:
        return base_url + "&tr=q-50,f-auto"
    else:
        return base_url + "?tr=q-50,f-auto"


def get_streaming_url(base_url: str) -> str:
    return f"{base_url}/ik-master.m3u8?tr=sr-240_360_480_720_1080"



def get_thumbnail_url(
        base_url: str, username: str = None
) -> str:
    transformations = "".join(_get_watermark_transformation(username))

    return f"{base_url}/ik-thumbnail.jpg?tr={transformations}"


def add_image_watermark(
        base_url: str, username: str = None
) -> str:
    transformations = "".join(_get_watermark_transformation(username))

    return f"{base_url}?tr={transformations}"
