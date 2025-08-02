"""
This file manages the notes routes using a blueprint.
"""

# third-party imports
from flask import (Blueprint, render_template)
from flask_login import (login_required)


# create notes blueprint
blueprint = Blueprint("notes", __name__, url_prefix="/notes")

# index route


@blueprint.route("/", strict_slashes=False, methods=['GET'])
@login_required
def index():
    """
    Route handler for requests to '/notes/' url.
    """

    return render_template("notes/index.jinja2")
