from django.urls import path

from . import views

urlpatterns = [
    path("staff/ai/", views.jobs, name="editorial_jobs"),
    path("staff/ai/<int:pk>/retry/", views.retry, name="editorial_retry"),
    path(
        "staff/revisions/<int:pk>/translate/",
        views.translate,
        name="editorial_translate",
    ),
    path("staff/content/", views.library, name="content_library"),
    path("staff/content/<int:pk>/<slug:language>/", views.editor, name="editor"),
    path("staff/revisions/<int:pk>/", views.preview, name="revision_preview"),
    path("staff/revisions/<int:pk>/change/", views.change, name="revision_change"),
    path("staff/media/", views.media, name="editorial_media"),
    path("staff/media/<int:pk>/approve/", views.approve_media, name="media_approve"),
    path("editorial/image/<uuid:key>/", views.image, name="editorial_image"),
]
