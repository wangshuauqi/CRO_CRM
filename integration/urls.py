from django.urls import path

from . import views

urlpatterns = [
    path('dingtalk/callback/', views.DingTalkCallbackView.as_view(),
         name='dingtalk-callback'),
]
