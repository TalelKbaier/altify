from django.urls import path, include
from . import views

app_name = 'altify_core'

urlpatterns = [
    # Pages principales
    path('', views.HomeView.as_view(), name='home'),
    path('history/', views.HistoryView.as_view(), name='history'),
    path('settings/', views.SettingsView.as_view(), name='settings'),
    path('config/', views.ConfigView.as_view(), name='config'),
    
    # API endpoints
    path('api/upload-image/', views.UploadImageView.as_view(), name='api_upload_image'),
    path('api/generate-alt-text/', views.GenerateAltTextView.as_view(), name='api_generate_alt_text'),
    path('api/search-sage-code/', views.SearchSageCodeView.as_view(), name='api_search_sage_code'),
    path('api/update-theme/', views.UpdateThemeView.as_view(), name='api_update_theme'),
    path('api/save-settings/', views.SaveSettingsView.as_view(), name='api_save_settings'),
    path('api/save-api-config/', views.SaveApiConfigView.as_view(), name='api_save_api_config'),
    path('api/save-defaults/', views.SaveDefaultsView.as_view(), name='api_save_defaults'),
    
    # Authentification
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),
    
    # Utilitaires
    path('download-alt-text/<int:generation_id>/', views.DownloadAltTextView.as_view(), name='download_alt_text'),
]