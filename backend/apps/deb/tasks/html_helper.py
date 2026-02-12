import os
from django.conf import settings


def write_debug_html(html, filename="debug_output.html", subfolder=None):
    """
    Write HTML content to a file in the Django project root.
    Works with Python 3.8 / Django 3.2
    """

    base_dir = settings.BASE_DIR

    if subfolder:
        base_dir = os.path.join(base_dir, subfolder)
        os.makedirs(base_dir, exist_ok=True)

    file_path = os.path.join(base_dir, filename)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)

    return file_path
