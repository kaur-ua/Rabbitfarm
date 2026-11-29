from django.shortcuts import render
from .models import Partner


def partner_list(request):
    partners = Partner.objects.filter(is_active=True)

    return render(request, "partners/partner_list.html", {
        "partners": partners
    })