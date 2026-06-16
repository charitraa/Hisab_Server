"""Category views."""

from rest_framework import status
from rest_framework.views import APIView

from categories.serializers import CategorySerializer
from categories.services import CategoryService
from core.responses import error_response, success_response


class CategoryListCreateView(APIView):

    def get(self, request):
        categories = CategoryService.list_for_user(request.user)
        return success_response(data=CategorySerializer(categories, many=True).data)

    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vd = serializer.validated_data
        category = CategoryService.create_for_user(
            user=request.user,
            name=vd['name'],
            icon=vd.get('icon', ''),
            color_hex=vd.get('color_hex', ''),
        )
        return success_response(
            data=CategorySerializer(category).data,
            message='Category created.',
            status=status.HTTP_201_CREATED,
        )


class CategoryDetailView(APIView):

    def delete(self, request, category_id):
        deleted = CategoryService.delete_for_user(request.user, category_id)
        if not deleted:
            return error_response(
                message='Category not found or cannot be deleted.',
                status=status.HTTP_404_NOT_FOUND,
            )
        return success_response(message='Category deleted.', status=status.HTTP_204_NO_CONTENT)
