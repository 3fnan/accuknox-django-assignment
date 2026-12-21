from django.urls import path
from . import views

urlpatterns = [
    path('question-1/', views.question_one),
    path('question-2/', views.question_two),
    
]