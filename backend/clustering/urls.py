from django.urls import path
from clustering.views import ClusterListView

urlpatterns = [
    path('', ClusterListView.as_view(), name='cluster-list'),
]
