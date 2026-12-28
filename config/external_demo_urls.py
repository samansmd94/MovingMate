from config.public_urls import public_patterns
from config.urls import urlpatterns as foundation

urlpatterns = [
    *foundation,
    *public_patterns,
]
