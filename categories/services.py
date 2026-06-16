"""Business logic for categories."""

from categories.repositories import CategoryRepository


class CategoryService:
    repository = CategoryRepository

    @classmethod
    def list_for_user(cls, user):
        return cls.repository.for_user(user)

    @classmethod
    def create_for_user(cls, user, name, icon='', color_hex=''):
        return cls.repository.create(user=user, name=name, icon=icon, color_hex=color_hex)

    @classmethod
    def delete_for_user(cls, user, category_id):
        return cls.repository.soft_delete(user=user, category_id=category_id)

    @classmethod
    def get_other_category(cls):
        return cls.repository.get_global_other()
