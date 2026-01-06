from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from . models import *


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        admin_obj = getattr(request.user, "registration", None)
        if not admin_obj or admin_obj.user_role != "admin":
            messages.error(request, "Access denied! Admin only.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


def staff_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user_obj = getattr(request.user, "registration", None)
        if not user_obj:
            messages.error(request, "Access denied! Staff only.")
            return redirect("login")
        if user_obj.user_role != "staff":
            messages.error(request, "Access denied! Staff only.")
            return redirect("login")
        return view_func(request, *args, **kwargs)
    return wrapper



