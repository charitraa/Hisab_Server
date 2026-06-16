"""Category views."""

from rest_framework import status
from rest_framework.views import APIView

from categories.serializers import CategorySerializer
from categories.services import CategoryService
from core.responses import success_response


class CategoryListCreateView(APIView):

    def get(self, request):
        categories = CategoryService.list_for_user(request.user)
        return success_response(data=CategorySerializer(categories, many=True).data)

    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = CategoryService.create_for_user(
            user=request.user,
            **serializer.validated_data,
        )
        return success_response(
            data=CategorySerializer(category).data,
            message='Category created.',
            status=status.HTTP_201_CREATED,
        )
