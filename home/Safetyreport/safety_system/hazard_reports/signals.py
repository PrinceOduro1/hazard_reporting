from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.shortcuts import redirect
from django.utils.deprecation import MiddlewareMixin

@receiver(user_logged_in)
def redirect_non_superusers(sender, request, user, **kwargs):
    if not user.is_superuser:
        request.session['redirect_to_dashboard'] = True
