from django.shortcuts import render
from .serializers import SignUpSerializer
from rest_framework.generics import CreateAPIView
from .models import CustomUser, CodeVerify, NEW, CODE_VERIFY, VIA_EMAIL, VIA_PHONE
from rest_framework.views import APIView
from rest_framework import permissions
from rest_framework.exceptions import ValidationError
from datetime import datetime
from rest_framework import status
from rest_framework.response import Response
# Create your views here.``


class SignUpView(CreateAPIView):
    serializer_class = SignUpSerializer
    queryset = CustomUser.objects.all()


class CodeVerifyView(APIView):
    permission_classes = (permissions.IsAuthenticated, )
    
    def post(self, request):
        code = self.request.data.get('code')
        user = request.user 
        self.check_code(user, code)
        
        data = {
            'status': status.HTTP_200_OK,
            'user_status': user.user_status,
            'refresh': user.token()['refresh'],
            'access': user.token()['access']
        }
        return Response(data)
        
        
    @staticmethod
    def check_code(user, code):   #13:40    13:43  active   13: 43
        code = user.codes.filter(code=code, is_active=False, expiration_time__gte=datetime.now())
        if not code.exists():
            data= {
                'success': False,
                'message': "Kodingiz xato yoki yaroqlilik muddati tugagan"
            }
            raise ValidationError(data)
        
        code.update(is_active=True)
        
        if user.user_status == NEW:
            user.user_status = CODE_VERIFY
            user.save()
    
        return True
    
        
        
class GetNewCode(APIView):
    permission_classes = (permissions.IsAuthenticated, )

    def get(self, request):
        user = request.user
        self.check_active_code(user)
        code = user.create_verify_code(user.user_auth_type)
        if user.user_auth_type == VIA_EMAIL:
            # send_mail(
            #     "Tasdiqlash kodi",
            #     f"Sizning kodingiz: {code}",
            #     settings.DEFAULT_FROM_EMAIL,
            #     [user.email],
            #     fail_silently=False,
            # )
            print(f"Email: {user.email} | KOD: {code}")
        elif user.user_auth_type == VIA_PHONE:
            print(f"TEL: {user.phone_number} | KOD: {code}")

        data= {
                'success': True,
                'message': "Kodingiz yuborildi"
            }
        return Response(data)
    
    
    @staticmethod
    def check_active_code(user):
        code = user.codes.filter(is_active=False, expiration_time__gte=datetime.now())
        if code.exists():
            data= {
                'success': False,
                'message': "Sizda hali active kod bor"
            }
            raise ValidationError(data)

        return True
            
        
        