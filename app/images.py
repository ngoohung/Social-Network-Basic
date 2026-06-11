from dotenv import load_dotenv
from imagekitio import ImageKit
import os

load_dotenv() # Load environment variables from .env file

imagekit = ImageKit(
    private_key=os.getenv("IMAGE_PRIVATE_KEY"),
)
