
"""
VOID//STRIKE
Configuration Security Validator
"""

from config import settings


def validate_config():

    errors = []

    # Check safe mode
    if not isinstance(settings.SAFE_MODE, bool):
        errors.append("SAFE_MODE must be True or False")

    # Check authorization requirement
    if settings.REQUIRE_AUTHORIZATION is not True:
        errors.append("Authorization requirement must be enabled")

    # Check destructive testing restriction
    if settings.ALLOW_DESTRUCTIVE_TESTS is not False:
        errors.append("Destructive testing must remain disabled")

    # Return validation result
    if errors:
        return {
            "valid": False,
            "errors": errors
        }

    return {
        "valid": True,
        "errors": []
    }
