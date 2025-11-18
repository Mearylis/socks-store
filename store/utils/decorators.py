from functools import wraps
from django.http import HttpResponseForbidden
from django.shortcuts import redirect

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.role in ['admin', 'superadmin']:
            return HttpResponseForbidden("Требуются права администратора")
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def superadmin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.role == 'superadmin':
            return HttpResponseForbidden("Требуются права суперадминистратора")
        return view_func(request, *args, **kwargs)
    return _wrapped_view