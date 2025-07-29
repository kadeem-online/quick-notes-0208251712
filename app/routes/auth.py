"""
This file is part of the routes subpackage for the application. It provides a centralized
place to import and manage all authentication-related routes for the application.
"""

# third-party imports
from flask import (Blueprint, request, render_template)

blueprint = Blueprint('auth', __name__)


# the registration route
@blueprint.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # TODO: Implement registration logic
        return render_template('auth/register.jinja2')
    return render_template('auth/register.jinja2')
