from django.apps import AppConfig


class AutojobsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'autojobs'
    
    def ready(self):
        # Register custom template filters
        from django.template.defaulttags import register
        
        @register.filter
        def get_item(dictionary, key):
            """Template filter to get dictionary item by key."""
            if dictionary is None:
                return None
            return dictionary.get(key)