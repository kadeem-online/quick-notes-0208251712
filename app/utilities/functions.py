"""
Contains utility functions for the application.
"""

# standard library imports
import json
import os
from typing import Union
from enum import Enum

# third-party imports
from flask import (current_app, url_for)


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
