from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.helpers import generate_users_list
from apps.users.models import User
from apps.users.serializers import UserSerializer


# Create your views here.
class GenerateUsersView(APIView):
    """Auto generate users list, bulk_create can result in the IntegrityError
    cause: "ORM validation and save method are not working."
    (service reload required)"""
    def post(self, request):
        count = int(request.data.get('count', 5))
        users_data = generate_users_list(count)
        instances = [User(**item) for item in users_data]
        created_users = User.objects.bulk_create(instances)
        return Response(
            UserSerializer(created_users, many=True).data,
            status=status.HTTP_201_CREATED
        )
