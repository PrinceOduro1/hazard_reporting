from django.shortcuts import redirect

class RedirectNonSuperusersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Only after login and if user is authenticated
        if request.user.is_authenticated:
            if request.session.pop('redirect_to_dashboard', False):
                return redirect('admin_dashboard')
        return self.get_response(request)
