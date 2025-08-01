"""
This file is part of the routes subpackage for the application. It provides a centralized
place to import and manage all authentication-related routes for the application.
"""

# third-party imports
from flask import (Blueprint, request, flash, render_template)

# local application imports
from app.utilities.functions import register_new_user

blueprint = Blueprint('auth', __name__)


# the registration route
@blueprint.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Constants
        DEBUG_MESSAGE_CATEGORY: str = "debug_registration_message"

        # Ensure the correct form has been submitted
        form_name: str = request.form.get("form_name", "")
        if form_name != "user_registration_form":
            # DEBUG: Flash incorrect form message
            flash(
                "Incorrect form passed",
                DEBUG_MESSAGE_CATEGORY
            )
            # TODO: Handle wrong form submission logic
            return render_template('auth/register.jinja2')

        # Get the from fields
        _username = request.form.get("registration_username")
        _password = request.form.get("registration_password")
        _password_confirmation = request.form.get(
            "registration_password_confirmation")

        # Ensure none of the required fields are empty
        if (
            not _username or
            not _password or
            not _password_confirmation
        ):
            # DEBUG: Flash missing fields message
            flash(
                "All form field must be filled!",
                DEBUG_MESSAGE_CATEGORY
            )
            # TODO: Inform the user that all fields are required
            return render_template('auth/register.jinja2')

        # Compare password and password_confirmation fields
        if _password != _password_confirmation:
            flash(
                "Password mismatch!",
                DEBUG_MESSAGE_CATEGORY
            )

        # Attempt to register the user
        is_registered, message = register_new_user(
            username=_username, password=_password
        )
        if not is_registered:
            # DEBUG: Flash registration error message
            flash(
                f"Registration Failed: {message}",
                DEBUG_MESSAGE_CATEGORY
            )
            # TODO: handle registration failure
            return render_template('auth/register.jinja2')

        # DEBUG: Flash registration success message
        flash(
            f"User '{_username}' has successfuly been registered!",
            DEBUG_MESSAGE_CATEGORY
        )
        # TODO: Inform the user on a successful registration
        return render_template('auth/register.jinja2')
    return render_template('auth/register.jinja2')
