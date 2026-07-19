from django.conf import settings
from django.db import models


class CategoryOverride(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="category_overrides",
    )
    transaction_id = models.CharField(max_length=255)
    category = models.CharField(max_length=100)

    class Meta:
        unique_together = ("user", "transaction_id")

    def __str__(self):
        return f"{self.user} / {self.transaction_id} → {self.category}"


class MerchantRule(models.Model):
    """Per-user rule: all transactions from this merchant → this category."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="merchant_rules",
    )
    merchant = models.CharField(max_length=255)
    category = models.CharField(max_length=100)

    class Meta:
        unique_together = ("user", "merchant")

    def __str__(self):
        return f"{self.user} / {self.merchant} → {self.category}"
