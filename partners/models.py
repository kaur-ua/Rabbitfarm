from django.db import models
from django.utils.translation import gettext_lazy as _


class Partner(models.Model):
    name = models.CharField(
        max_length=200,
        verbose_name=_("Partner Name")
    )

    description = models.TextField(
        blank=True,
        verbose_name=_("Description")
    )

    website_url = models.URLField(
        verbose_name=_("Website URL")
    )

    logo = models.ImageField(
        upload_to="partner_logos/",
        blank=True,
        null=True,
        verbose_name=_("Partner Logo")
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Active")
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Sort Order")
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = _("Partner")
        verbose_name_plural = _("Partners")

    def __str__(self):
        return self.name
