"""Business logic for categories."""

from categories.repositories import CategoryRepository


class CategoryService:
    repository = CategoryRepository

    @classmethod
    def list_for_user(cls, user):
        return cls.repository.for_user(user)

    @classmethod
    def create_for_user(cls, user, name, icon=''):
        return cls.repository.create(user=user, name=name, icon=icon)

    @classmethod
    def get_other_category(cls):
        return cls.repository.get_global_other()
