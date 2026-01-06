from .models import *

def branches_context(request):
    kmk = Branches.objects.all()
    return {'kmk': kmk}
