from django.contrib import admin
from django.utils.html import format_html
from .models import UserSettings, ImageUpload, AltTextGeneration, SageCodeCache, ActivityType


@admin.register(UserSettings)
class UserSettingsAdmin(admin.ModelAdmin):
    list_display = ['user', 'default_ai_model', 'dark_mode', 'created_at']
    list_filter = ['default_ai_model', 'dark_mode', 'include_address_by_default']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(ImageUpload)
class ImageUploadAdmin(admin.ModelAdmin):
    list_display = ['original_filename', 'user', 'file_size_display', 'processed', 'uploaded_at']
    list_filter = ['processed', 'uploaded_at']
    search_fields = ['original_filename', 'user__username']
    readonly_fields = ['uploaded_at', 'file_size', 'image_base64']
    
    def file_size_display(self, obj):
        return f"{obj.file_size_kb:.1f} KB"
    file_size_display.short_description = 'Taille'


@admin.register(AltTextGeneration)
class AltTextGenerationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'image_filename', 'ai_model', 'status', 'created_at']
    list_filter = ['status', 'ai_model', 'created_at']
    search_fields = ['user__username', 'image__original_filename', 'activity']
    readonly_fields = ['created_at', 'completed_at', 'generated_texts', 'prompt_used']
    
    def image_filename(self, obj):
        return obj.image.original_filename
    image_filename.short_description = 'Image'
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('user', 'image', 'status', 'ai_model')
        }),
        ('Paramètres de génération', {
            'fields': ('activity', 'address', 'keywords', 'sage_code', 'max_length', 'result_count', 'include_address')
        }),
        ('Résultats', {
            'fields': ('prompt_used', 'generated_texts', 'error_message'),
            'classes': ('collapse',)
        }),
        ('Horodatage', {
            'fields': ('created_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SageCodeCache)
class SageCodeCacheAdmin(admin.ModelAdmin):
    list_display = ['sage_code', 'name', 'industry', 'is_valid', 'last_updated']
    list_filter = ['is_valid', 'last_updated']
    search_fields = ['sage_code', 'name', 'industry']
    readonly_fields = ['created_at', 'last_updated']


@admin.register(ActivityType)
class ActivityTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'category']
