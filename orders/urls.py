
from django.urls import path
from . import views

urlpatterns = [
    path(
        'create/',
        views.order_create,
        name='order_create'
    ),
    path(
        'created/',
        views.order_created,
        name='order_created'
    ),
    path(
        'history/',
        views.order_list,
        name='order_list'
    ),
]
