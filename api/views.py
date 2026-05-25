from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from api import models
import uuid
import jwt,datetime
# Create your views here.
class LoginView(APIView):
    '''用户登录'''
    def post(self, request, *args, **kwargs):
        user = request.data['username']
        password = request.data['password']
        user_obj = models.UserInfo.objects.filter(username=user, password=password).first()
        if user_obj is None:
            return Response({'code': 1000, 'error': '用户名或密码错误'})
        randon_str = str(uuid.uuid4())
        user_obj.token = randon_str
        user_obj.save()
        return Response({'code': 1001, 'data': randon_str})
class OrderView(APIView):
    def get(self, request, *args, **kwargs):
        token = request.query_params.get("token")
        if not token:
            return Response({'code': 2000, 'error': '请先登录'})
        obj = models.UserInfo.objects.filter(token=token).first()
        if obj is None:
            return Response({'code': 2000, 'error': 'token无效'})
        return Response("hello world")

class JwtLoginView(APIView):
    '''JWT用户登录'''
    def post(self, request, *args, **kwargs):
        user = request.data['username']
        password = request.data['password']
        user_obj = models.UserInfo.objects.filter(username=user, password=password).first()
        if user_obj is None:
            return Response({'code': 1000, 'error': '用户名或密码错误'})
        salt = 'dsadsahd33jrrfhewifh'
        header = {
            'typ': 'jwt',
            'alg': 'HS256'
        }
        payload = {
            'user_id': user_obj.id,
            'username': user_obj.username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=1)  # 过期时间
        }
        token = jwt.encode(payload, salt, headers=header, algorithm='HS256')
        return Response({'code': 1001, 'data': token})

class JwtOrderView(APIView):
    '''JWT'''
    def get(self, request, *args, **kwargs):
        token = request.query_params.get("token")
        salt = 'dsadsahd33jrrfhewifh'
        # 分割及时间有效性判断

        try:
            verified_payload = jwt.decode(token, salt, algorithms=['HS256'])
            print(verified_payload.get('user_id'))
            print(verified_payload.get('username'))
            return Response(verified_payload)
        except jwt.ExpiredSignatureError:
            return Response("Signature expired.")
        except jwt.InvalidTokenError:
            return Response("Invalid token.")
        except jwt.DecodeError:
            return Response("DecodeError token.")
