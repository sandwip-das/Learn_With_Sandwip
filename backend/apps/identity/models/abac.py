"""ABAC policy evaluation models (Database.md 8.5 - 8.7)."""
from django.db import models
from django.db.models import Q

from shared.models import PublicIdModel, TimeStampedModel


class PolicyEffect(models.TextChoices):
    ALLOW = "allow", "Allow"
    DENY = "deny", "Deny"


class LogicalOperator(models.TextChoices):
    AND = "AND", "AND"
    OR = "OR", "OR"


class AttributeSource(models.TextChoices):
    USER = "user", "User"
    RESOURCE = "resource", "Resource"
    ACTION = "action", "Action"
    ENVIRONMENT = "environment", "Environment"


class OperatorCode(models.TextChoices):
    EQUALS = "eq", "Equals"
    NOT_EQUALS = "neq", "Not Equals"
    IN = "in", "In List"
    NOT_IN = "not_in", "Not In List"
    CONTAINS = "contains", "Contains"
    IS_TRUE = "is_true", "Is True"
    IS_FALSE = "is_false", "Is False"
    GT = "gt", "Greater Than"
    LT = "lt", "Less Than"


class AuthorizationPolicy(PublicIdModel, TimeStampedModel):
    """Structured ABAC policy evaluated after RBAC permission match."""

    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=150)
    description = models.TextField(null=True, blank=True)
    effect = models.CharField(max_length=10, choices=PolicyEffect.choices)
    priority = models.SmallIntegerField(default=100)
    is_active = models.BooleanField(default=True)
    version = models.IntegerField(default=1)

    class Meta:
        db_table = "authorization_policies"
        ordering = ["priority", "code"]
        constraints = [
            models.CheckConstraint(
                condition=Q(effect__in=PolicyEffect.values),
                name="chk_auth_policies_effect",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.code} [{self.effect}]"


class PolicyRule(models.Model):
    """Rule group inside an AuthorizationPolicy."""

    policy = models.ForeignKey(
        AuthorizationPolicy,
        on_delete=models.CASCADE,
        related_name="rules",
    )
    rule_group = models.SmallIntegerField(default=1)
    logical_operator = models.CharField(
        max_length=3,
        choices=LogicalOperator.choices,
        default=LogicalOperator.AND,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "policy_rules"
        constraints = [
            models.CheckConstraint(
                condition=Q(logical_operator__in=LogicalOperator.values),
                name="chk_policy_rules_operator",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.policy.code}#G{self.rule_group}"


class PolicyCondition(models.Model):
    """Allow-listed attribute/operator condition (no executable Python expressions)."""

    policy_rule = models.ForeignKey(
        PolicyRule,
        on_delete=models.CASCADE,
        related_name="conditions",
    )
    attribute_source = models.CharField(max_length=20, choices=AttributeSource.choices)
    attribute_code = models.CharField(max_length=100)
    operator_code = models.CharField(max_length=30, choices=OperatorCode.choices)
    comparison_value = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "policy_conditions"
        constraints = [
            models.CheckConstraint(
                condition=Q(attribute_source__in=AttributeSource.values),
                name="chk_policy_cond_source",
            ),
            models.CheckConstraint(
                condition=Q(operator_code__in=OperatorCode.values),
                name="chk_policy_cond_operator",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.attribute_source}.{self.attribute_code} {self.operator_code}"
