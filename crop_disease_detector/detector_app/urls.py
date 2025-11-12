from django.urls import path
from . import views

urlpatterns = [
    # Main upload/prediction view
    path('', views.upload_and_predict_view, name='upload_page'), 
    
    # Authentication views
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    
    # Result view
    path('result/<int:history_id>/', views.detection_result_view, name='detection_result'),
    
    # History views
    path('history/', views.user_history_view, name='history_page'),
    
    # NEW: Delete history view
    path('history/delete/<int:history_id>/', views.delete_history_view, name='delete_history'),
]