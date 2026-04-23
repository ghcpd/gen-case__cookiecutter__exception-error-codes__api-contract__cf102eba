"""All exceptions used in the Cookiecutter code base are defined here."""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from jinja2 import TemplateError


class Severity(Enum):
    """Severity classification for exceptions.

    Allows callers to distinguish between recoverable and fatal errors.
    """

    FATAL = "fatal"
    RECOVERABLE = "recoverable"
    WARNING = "warning"


# Global registry mapping error codes to exception classes
_error_code_registry: dict[str, type[CookiecutterException]] = {}


def lookup_by_error_code(code: str) -> type[CookiecutterException] | None:
    """Look up an exception class by its error code.

    :param code: The error code string (e.g. 'CC001').
    :return: The exception class registered for the code, or None.
    """
    return _error_code_registry.get(code)


class CookiecutterException(Exception):
    """
    Base exception class.

    All Cookiecutter-specific exceptions should subclass this class.
    Provides error codes, severity levels, and user-facing suggestions.
    """

    error_code: str = "CC000"
    severity: Severity = Severity.FATAL
    suggestion: str = ""

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Register subclass error codes in the global registry."""
        super().__init_subclass__(**kwargs)
        if hasattr(cls, 'error_code') and cls.error_code != "CC000":
            _error_code_registry[cls.error_code] = cls

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Store the first positional arg as the message attribute."""
        self.message = args[0] if args else ""
        super().__init__(*args, **kwargs)

    @property
    def user_message(self) -> str:
        """Return a user-friendly message including suggestion if available."""
        base = str(self)
        if self.suggestion:
            return f"{base}\nSuggestion: {self.suggestion}"
        return base


class NonTemplatedInputDirException(CookiecutterException):
    """
    Exception for when a project's input dir is not templated.

    The name of the input directory should always contain a string that is
    rendered to something else, so that input_dir != output_dir.
    """

    error_code = "CC001"
    severity = Severity.FATAL
    suggestion = (
        "Ensure the template directory name contains Jinja2 variables "
        "like '{{cookiecutter.project_slug}}'."
    )


class UnknownTemplateDirException(CookiecutterException):
    """
    Exception for ambiguous project template directory.

    Raised when Cookiecutter cannot determine which directory is the project
    template, e.g. more than one dir appears to be a template dir.
    """

    error_code = "CC002"
    severity = Severity.FATAL
    suggestion = (
        "Make sure your repository has exactly one directory whose name "
        "contains 'cookiecutter' and Jinja2 template variables."
    )

    # unused locally


class MissingProjectDir(CookiecutterException):
    """
    Exception for missing generated project directory.

    Raised during cleanup when remove_repo() can't find a generated project
    directory inside of a repo.
    """

    error_code = "CC003"
    severity = Severity.FATAL
    suggestion = "Verify that the project template generated output correctly."

    # unused locally


class ConfigDoesNotExistException(CookiecutterException):
    """
    Exception for missing config file.

    Raised when get_config() is passed a path to a config file, but no file
    is found at that path.
    """

    error_code = "CC004"
    severity = Severity.FATAL
    suggestion = (
        "Check that the configuration file path is correct and the file exists."
    )


class InvalidConfiguration(CookiecutterException):
    """
    Exception for invalid configuration file.

    Raised if the global configuration file is not valid YAML or is
    badly constructed.
    """

    error_code = "CC005"
    severity = Severity.FATAL
    suggestion = (
        "Validate your configuration file with a YAML linter "
        "and ensure it contains a top-level mapping."
    )


class UnknownRepoType(CookiecutterException):
    """
    Exception for unknown repo types.

    Raised if a repo's type cannot be determined.
    """

    error_code = "CC006"
    severity = Severity.FATAL
    suggestion = (
        "Prefix the repo URL with 'git+' or 'hg+' to specify the "
        "version control system explicitly."
    )


class VCSNotInstalled(CookiecutterException):
    """
    Exception when version control is unavailable.

    Raised if the version control system (git or hg) is not installed.
    """

    error_code = "CC007"
    severity = Severity.FATAL
    suggestion = "Install the required version control system (git or hg)."


class ContextDecodingException(CookiecutterException):
    """
    Exception for failed JSON decoding.

    Raised when a project's JSON context file can not be decoded.
    """

    error_code = "CC008"
    severity = Severity.FATAL
    suggestion = (
        "Validate your cookiecutter.json with a JSON linter "
        "to find and fix syntax errors."
    )


class OutputDirExistsException(CookiecutterException):
    """
    Exception for existing output directory.

    Raised when the output directory of the project exists already.
    """

    error_code = "CC009"
    severity = Severity.RECOVERABLE
    suggestion = "Use --overwrite-if-exists to replace the existing directory."


class EmptyDirNameException(CookiecutterException):
    """
    Exception for a empty directory name.

    Raised when the directory name provided is empty.
    """

    error_code = "CC010"
    severity = Severity.FATAL
    suggestion = (
        "Ensure the template variables used in directory names "
        "resolve to non-empty strings."
    )


class InvalidModeException(CookiecutterException):
    """
    Exception for incompatible modes.

    Raised when cookiecutter is called with both `no_input==True` and
    `replay==True` at the same time.
    """

    error_code = "CC011"
    severity = Severity.FATAL
    suggestion = "Use either --no-input or --replay, but not both together."


class FailedHookException(CookiecutterException):
    """
    Exception for hook failures.

    Raised when a hook script fails.
    """

    error_code = "CC012"
    severity = Severity.FATAL
    suggestion = (
        "Check the hook script for errors. Ensure it is executable "
        "and has a valid shebang line."
    )


class UndefinedVariableInTemplate(CookiecutterException):
    """
    Exception for out-of-scope variables.

    Raised when a template uses a variable which is not defined in the
    context.
    """

    error_code = "CC013"
    severity = Severity.FATAL
    suggestion = (
        "Define the missing variable in your cookiecutter.json "
        "or check for typos in the template."
    )

    def __init__(
        self, message: str, error: TemplateError, context: dict[str, Any]
    ) -> None:
        """Exception for out-of-scope variables."""
        self.error = error
        self.context = context
        super().__init__(message)

    def __str__(self) -> str:
        """Text representation of UndefinedVariableInTemplate."""
        return (
            f"{self.message}. "
            f"Error message: {self.error.message}. "
            f"Context: {self.context}"
        )


class UnknownExtension(CookiecutterException):
    """
    Exception for un-importable extension.

    Raised when an environment is unable to import a required extension.
    """

    error_code = "CC014"
    severity = Severity.FATAL
    suggestion = (
        "Verify the extension name in _extensions is correct "
        "and the package is installed."
    )


class RepositoryNotFound(CookiecutterException):
    """
    Exception for missing repo.

    Raised when the specified cookiecutter repository doesn't exist.
    """

    error_code = "CC015"
    severity = Severity.FATAL
    suggestion = "Check the template URL or path for typos."


class RepositoryCloneFailed(CookiecutterException):
    """
    Exception for un-cloneable repo.

    Raised when a cookiecutter template can't be cloned.
    """

    error_code = "CC016"
    severity = Severity.RECOVERABLE
    suggestion = (
        "Check that the branch or tag name is correct "
        "and you have access to the repository."
    )


class InvalidZipRepository(CookiecutterException):
    """
    Exception for bad zip repo.

    Raised when the specified cookiecutter repository isn't a valid
    Zip archive.
    """

    error_code = "CC017"
    severity = Severity.FATAL
    suggestion = "Verify the zip file is a valid archive and not corrupted."
