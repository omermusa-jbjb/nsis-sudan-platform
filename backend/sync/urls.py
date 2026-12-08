from django.urls import path
from sync.views import SyncBootstrapView, SyncPushBatchView

urlpatterns = [
    path("sync/bootstrap", SyncBootstrapView.as_view(), name="sync-bootstrap"),
    path("sync/push", SyncPushBatchView.as_view(), name="sync-push"),
]
