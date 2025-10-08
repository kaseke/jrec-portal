from functools import wraps
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.conf import settings

# --- Helper function to get user roles ---
def get_user_roles(user):
    """
    Return a list of roles for a user based on Django groups.
    """
    return [g.name for g in user.groups.all()]

# --- Session timeout check decorator ---
def session_timeout_check(view_func):
    """
    Logs out the user if they have been inactive longer than SESSION_COOKIE_AGE.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        last_activity = request.session.get('last_activity')
        now = timezone.now().timestamp()
        session_age = getattr(settings, 'SESSION_COOKIE_AGE', 300)  # Default 5 minutes

        if last_activity and (now - last_activity > session_age):
            logout(request)
            print(f"[session_timeout_check] User {request.user.username} logged out due to inactivity.")
            return redirect(reverse('account_login'))

        # Update last activity timestamp
        request.session['last_activity'] = now
        return view_func(request, *args, **kwargs)

    return wrapper

# --- Role-based access decorator ---
def allowed_roles_only(allowed_roles):
    """
    Decorator to restrict access to users with specific roles.
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        @session_timeout_check
        def wrapper(request, *args, **kwargs):
            roles = get_user_roles(request.user)
            print(f"[allowed_roles_only] User: {request.user.username}, Roles: {roles}, Allowed: {allowed_roles}")

            if any(role in allowed_roles for role in roles):
                return view_func(request, *args, **kwargs)

            return HttpResponse("You are not authorized to view this page.", status=403)

        return wrapper
    return decorator

# --- Role + ownership-based access decorator ---
def allowed_users(allowed_roles=None, allow_self=False, model=None, pk_url_kwarg='pk'):
    """
    Decorator to restrict access by role and/or object ownership.
    - allowed_roles: list of role names allowed
    - allow_self: allow object owner to access
    - model: model class for ownership check
    - pk_url_kwarg: URL kwarg for object primary key
    """
    if allowed_roles is None:
        allowed_roles = ['Administrators', 'Reviewers', 'Researchers']

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        @session_timeout_check
        def wrapper(request, *args, **kwargs):
            roles = get_user_roles(request.user)
            print(f"[allowed_users] User: {request.user.username}, Roles: {roles}, Allowed: {allowed_roles}")

            # 1️⃣ Role-based access
            if any(role in allowed_roles for role in roles):
                return view_func(request, *args, **kwargs)

            # 2️⃣ Ownership check
            if allow_self and model:
                obj_pk = kwargs.get(pk_url_kwarg)
                if obj_pk is not None:
                    try:
                        obj = model.objects.get(pk=obj_pk)
                        # Check if user is the owner via 'user' or 'prop'
                        if (hasattr(obj, 'user') and obj.user == request.user) or \
                           (hasattr(obj, 'prop') and obj.prop == request.user):
                            print(f"[allowed_users] Ownership check passed for user {request.user.username}")
                            return view_func(request, *args, **kwargs)
                    except model.DoesNotExist:
                        print(f"[allowed_users] Object with pk={obj_pk} does not exist")

            print(f"[allowed_users] Access denied for user {request.user.username}")
            return HttpResponse("You are not authorized to view this page.", status=403)

        return wrapper
    return decorator
