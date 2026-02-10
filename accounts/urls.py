from django.urls import path
from .views import SignUpView, CodeVerifyView

urlpatterns = [
    path('signup/', SignUpView.as_view()),
    path('code-verify/', CodeVerifyView.as_view())

]