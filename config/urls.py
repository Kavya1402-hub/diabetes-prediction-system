from django.contrib.auth import views as auth
from django.urls import path
from predictions import views as v

urlpatterns = [
    path("", v.home, name="home"),
    path("signup/", v.signup, name="signup"),
    path("login/", v.Login.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("dashboard/", v.dashboard, name="dashboard"),
    path("predict/", v.predict, name="predict"),
    path("history/", v.history, name="history"),
    path("reports/", v.history, name="reports"),
    path("result/<uuid:pk>/", v.result, name="result"),
    path("report/<uuid:pk>/", v.download, name="download"),
    path("delete/<uuid:pk>/", v.delete, name="delete"),
]
