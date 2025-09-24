def verify_user(backend, user=None, *args, **kwargs):
    if user and user.is_active:
        user.is_verified = True
        user.save()
    return
