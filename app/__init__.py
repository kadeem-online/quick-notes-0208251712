# standard library imports
import os
import logging

# third-party imports
from flask import (Flask, current_app, render_template)
from jinja2 import ChainableUndefined
from dotenv import load_dotenv

# local application imports
import app.extensions as Extensions
import app.models as Models
import app.routes as Routes
from app.utilities.functions import (
    ViteAssetType, is_development, load_vite_asset
)


# load the environment configuration
load_dotenv()

# Create the logger
# configure logging
logging.basicConfig(
    filename='logs/app.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)


def create_app(is_testing: bool = False, config: dict = None):
    """
    Application factory for the QuickNotes application.

    Args:
        is_testing (bool): Flag to indicate if the application is in testing mode.
        config (dict): Optional configuration dictionary to override default settings.

    Returns:
        Flask: the Flask application instance.
    """

    app = Flask(__name__, instance_relative_config=True)

    # Load the default configuration
    app.config.from_object('app.config.DefaultConfig')

    # Load configuration based on the environment
    if is_testing:
        app.config.from_object('app.config.TestingConfig')
    elif os.getenv('FLASK_ENV') == "development":
        app.config.from_object('app.config.DevelopmentConfig')
    else:
        app.config.from_object('app.config.ProductionConfig')

    # Override with custom configuration if provided
    try:
        if config:
            app.config.update(config)
    except Exception as e:
        app.logger.error(f"Error loading custom configuration: {e}")

    # Create the instance folder if it does not exist
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError as e:
        pass

    # initialize extensions
    Extensions.db.init_app(app)
    Extensions.migrate.init_app(app, Extensions.db)
    Extensions.login_manager.init_app(app)

    # Register the user loader for the login manager
    @Extensions.login_manager.user_loader
    def load_user(user_id):
        with current_app.app_context():
            return Models.User.query.get(user_id)

    # fallback for undefined variables in Jinja templates
    app.jinja_options["undefined"] = ChainableUndefined

    # register jinja variables
    app.jinja_env.globals["is_development"] = is_development
    app.jinja_env.globals['load_vite_asset'] = load_vite_asset
    app.jinja_env.globals['ViteAssetType'] = ViteAssetType

    @app.route('/', methods=['GET'])
    def index():
        """
        Render the index page.
        """
        return render_template('index.jinja2')

    # register routes
    app.register_blueprint(Routes.Auth.blueprint)
    app.register_blueprint(Routes.Notes.blueprint)

    return app


if __name__ == "__main__ ":
    app = create_app()
    app.run()
