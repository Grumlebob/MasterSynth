"""The Synth Riders editor's custom-song zip password.

It lives in the untracked file mastersynth/shared/zip_key.py as ZIP_PASSWORD = b'...'. .gitignore keeps that
file out of the public repository; never write the password into tracked code.
"""
try:
    from mastersynth.shared.zip_key import ZIP_PASSWORD
except ModuleNotFoundError as error:
    raise SystemExit('Missing mastersynth/shared/zip_key.py. Create it with one line, ZIP_PASSWORD = b"...", '
                     "holding the Synth Riders editor's custom-song zip password. It stays local.") from error

__all__ = ['ZIP_PASSWORD']
