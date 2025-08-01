"""
Contains utility functions for the application.
"""

# standard library imports
import json
import os
import re
from typing import Union, Tuple
from enum import Enum

# third-party imports
from flask import (current_app, url_for)
from flask_login import (login_user)
from sqlalchemy import (select)
from werkzeug.security import (generate_password_hash, check_password_hash)

# local application imports
from app.extensions import db
from app.models import User


class ViteAssetType(Enum):
    """
    Enum to represent the type of Vite asset.
    """

    JS = 'js'
    CSS = 'css'


def load_vite_manifest() -> Union[dict, None]:
    """
    Loads the vite manifdest file and returns its content.

    Raises:
        RuntimeError: If the manifest file is not found, is not a valid JSON file, or
            if an unexpected error occurs while loading the file.

    Returns:
        dict: The content of the vite manifest file as a dictionary.
    """

    with current_app.app_context():
        manifest_path = current_app.config.get('VITE_MANIFEST_PATH', None)

    try:
        with open(manifest_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        raise RuntimeError(f"Manifest file not found at {manifest_path}!")
    except json.JSONDecodeError:
        raise RuntimeError(
            f"Manifest file at '{manifest_path}' is not a valid JSON file!")
    except Exception as e:
        raise RuntimeError(
            f"Unexpected error while loading the manifest file: {e}")


def is_development() -> bool:
    """
    Checks if the application is running in development mode.

    Returns:
        bool: True if the application is in development mode, False otherwise.
    """

    with current_app.app_context():
        return current_app.config.get('ENV') == "development"


def load_vite_asset(
        asset_name: str,
        asset_type: ViteAssetType = ViteAssetType.JS,
        vite_dev_url: str = 'http://localhost:5173'
):
    """
    Loads the requested Vite asset if it exists in the manifest.
    """
    # CONSTANT: get the Vite manifest
    manifest = current_app.config.get('VITE_MANIFEST')
    if manifest is None:
        try:
            manifest = load_vite_manifest()
            current_app.config['VITE_MANIFEST'] = manifest
        except RuntimeError as e:
            current_app.logger.error(f"Error loading Vite manifest: {e}")
            return None

    # CONSTANT: define the output directory for Vite assets in the static folder
    VITE_OUTPUT_DIR = 'dist'

    # GUARD: check if the item exists within the manifest
    if asset_name not in manifest:
        current_app.logger.error(
            f"Missing asset '{asset_name}' in the Vite manifest."
        )
        return None

    # get the asset file path from the manifest
    asset_path = manifest[asset_name].get('file')

    asset_url = f"{vite_dev_url}/{asset_name}"
    if not is_development():
        with current_app.app_context():
            asset_url = url_for(
                'static',
                filename=f"{VITE_OUTPUT_DIR}/{asset_path}"
            )
            # GUARD: check if the asset URL is valid
            if not asset_url:
                current_app.logger.error(
                    f"Invlaid asset URL for '{asset_name}': '{asset_url}'"
                )
                return None

    tag = None
    # CONDITIONAL: check if the asset is a CSS or JS file
    if asset_type is ViteAssetType.JS:
        tag = f'<script type="module" src="{asset_url}"></script>'
    elif asset_type is ViteAssetType.CSS:
        tag = f'<link rel="stylesheet" href="{asset_url}">'
    else:
        current_app.logger.error(
            f"Invalid asset type '{asset_type}' for asset '{asset_name}' of asset type '{asset_type.value}'."
        )
        return None

    # return the link or script tag
    return tag


def is_valid_username(name: str, is_registered: bool = False) -> Tuple[bool, str]:
    """
    Validates the username based on policiies defined for the application.

    args:
        name (str) - The name to validate
        is_registered (bool): Indicates if the username is for a registered user,
            defaults to False.

    returns:
        Tuple[bool, str]
            Tuple containing:
                - bool: True if the username is valid, False otherwise.
                - str: Message indicating validity or Error showing why it is invalid
    """

    # constants
    MIN_LENGTH = 3
    MAX_LENGTH = 20
    ERROR_LIST: dict = {
        "invalid_character": "Username can only contain letters (a-z, A-Z), numbers (0-9), and underscores (_).",
        "length": f"Username must be between {MIN_LENGTH} and {MAX_LENGTH} characters long.",
        "first_character": "Username must start with a letter (a-z, A-Z).",
        "consecutive_underscore": "Username cannot contain consecutive underscores (__).",
        "unique": "Username is already taken. Please choose another.",
    }

    # Check 1: whitespace around the username
    if name.strip() != name:
        error = "Username can only contain letters (a-z, A-Z), numbers (0-9), and underscores (_)."
        return False, ERROR_LIST['invalid_character']

    # Check 2: characters used
    pattern = r'[^a-zA-Z0-9_]'
    if re.search(pattern=pattern, string=name):
        return False, ERROR_LIST['invalid_character']

    # Check 3: length of the username
    if len(name) < MIN_LENGTH or len(name) > MAX_LENGTH:
        return False, ERROR_LIST['length']

    # Check 4: can only start with letter
    pattern = r"^[^a-zA-Z]"
    if re.match(pattern=pattern, string=name):
        return False, ERROR_LIST['first_character']

    # Check 5: consecutive underscores
    pattern = r"_{2,}"
    if re.search(pattern=pattern, string=name):
        return False, ERROR_LIST['consecutive_underscore']

    # Final Check: Uniqueness
    with current_app.app_context():
        stmt = select(User).where(User.username == name)
        result = db.session.execute(statement=stmt).scalar_one_or_none()

        # Return false if there is an existing User with the username, and an unsused
        # username is required (is_registered == False)
        if result is not None and is_registered == False:
            return False, ERROR_LIST['unique']

    # Default if no issues are detected
    return True, "Username is valid."


def is_valid_password(password: str) -> Tuple[bool, str]:
    """
    Checks if the password follows all set policies for passwords used in the
    application

    args:
        password (str) - the password to being validated.

    returns:
        Tuple[bool, str]
            The tuple contains:
                - bool: The validity of the password, True if valid False if invalid
                - str: A message confirming validity, or the reason the password
                    has been invalidated.
    """
    # Constants
    MIN_LENGTH = 8
    MAX_LENGTH = 64
    ERROR_LIST: dict = {
        "length": f"Password must be between {MIN_LENGTH} and {MAX_LENGTH} characters long.",
        "characters": "Password must contain at least one lowercase letter, one uppercase letter, a number and a special character."
    }

    # Check 1: Password length
    if len(password) < MIN_LENGTH or len(password) > MAX_LENGTH:
        return False, ERROR_LIST['length']

    # Check 2: Required Characters
    lowercase_pattern = r'[a-z]'
    uppercase_pattern = r'[A-Z]'
    specials_pattern = r'[!@#\$%\^\&\*\(\)\[\]\{\}\?\.\,\:\;]'
    numbers_pattern = r'\d'
    if (
        not re.search(pattern=lowercase_pattern, string=password) or
        not re.search(pattern=uppercase_pattern, string=password) or
        not re.search(pattern=specials_pattern, string=password) or
        not re.search(pattern=numbers_pattern, string=password)
    ):
        return False, ERROR_LIST['characters']

    # Default: only executed if no validity check fails
    return True, "Password is valid."


def register_new_user(username: str, password: str) -> Tuple[bool, str]:
    """
    Attempts to register a new user in the application.

    args:
        username (str) - The username for the new user.
        password (str) - The password for the new user.

    returns Tuple[bool, str]
        A tuple containing:
            bool - Whether the user has been successfully registered. True if regisetered,
                False if failed to register.
            str - Success message if True, Error description if False.
    """

    # Check 1: validate username
    is_valid, message = is_valid_username(name=username)
    print(message)
    if not is_valid:
        return False, message

    # Check 2: validate password
    is_valid, message = is_valid_password(password=password)
    if not is_valid:
        return False, message

    # Hash the password
    hashed_password = generate_password_hash(
        password=password, method="scrypt", salt_length=16)

    # Attempt to register the User
    try:
        with current_app.app_context():
            new_user = User(
                username=username,
                hashed_password=hashed_password
            )

            db.session.add(new_user)
            db.session.commit()

    except Exception as e:
        return False, f"{e}"

    # Default: Return successful if no issues encountered
    return True, "User has been registered."


def authenticate_user(username: str, password: str) -> Tuple[bool, str]:
    """
    Authenticates the user using the passed credential, and authorizes the login
    session.

    args:
        username (str) - The username of the user.
        password (str) - The password of the user.

    returns:
        Tuple[bool, str]
            A tuple containing:
                - bool: True on successful authentication and login, False otherwise
                - str: Success message if authorized and logged in, Error message
                    on unsuccessful login
    """
    # Function Variables
    ERROR_LIST: dict = {
        "invalid_credentials": "Invalid username and|or password!",
        "server_error": "Login failed. Please try again later.",
        "suspended": "Your account is currently suspended. Contact support for assistance.",
    }

    # Handle server errors
    try:
        # Validate Username
        is_valid, _ = is_valid_username(name=username, is_registered=True)
        if not is_valid:
            return False, ERROR_LIST['invalid_credentials']

        with current_app.app_context():
            # Get the user from the database
            stmt = select(User).where(User.username == username)
            existing_user = db.session.execute(
                statement=stmt).scalar_one_or_none()

            # handle unregistered user
            if existing_user is None:
                return False, ERROR_LIST['invalid_credentials']

            # Verify password
            is_valid_credentials = check_password_hash(
                existing_user.hashed_password,
                password=password
            )
            if not is_valid_credentials:
                return False, ERROR_LIST['invalid_credentials']

            # login the user
            is_logged_in: bool = login_user(existing_user)
            if not is_logged_in:
                return False, ERROR_LIST['suspended']

    except Exception as e:
        message = f"FAILED LOGIN: {e}"
        current_app.logger.error(message)

        # DEBUG: development error message
        if is_development():
            return False, f"{ERROR_LIST['server_error']}: {e}"

        return False, ERROR_LIST['server_error']

    # Default to this on successful user login
    return True, "User logged in successfully"
