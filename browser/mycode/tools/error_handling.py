"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: April 2025
Editor(s): Petri Kannisto
"""

import flask


class MyHttpException(Exception):
    """
    Declare own exception class to help handling exceptions.
    Firstly, whenever this comes, we know we have thrown it ourselves.
    Secondly, to catch already thrown HTTP-related exceptions, we
    need no dependency with package-specific exceptions (such as those
    from Werkzeug).
    """

    def __init__(self, message: str, http_status: int = 500):

        super().__init__(message)
        self.__http_status = http_status
        self.__message = message

    def __str__(self):
        return f"{self.__http_status} {self.__message}"

    def get_http_status(self) -> int:
        """ HTTP status. """
        return self.__http_status
    
    def get_error_description_object(self) -> dict[str, object]:
        """ Error description object to be returned to the web client if needed. """
        return create_error_info_dict(
            message=self.__message,
            http_status=self.__http_status
            )


def create_error_info_dict(message: str, http_status: int = 500, request_url: str = "") -> dict[str, object]:
    """ Error description object to be returned to the web client if needed. """
    
    if request_url:
        full_message = f"URL '{request_url}': {message}"
    else:
        full_message = message
    
    return {
        "status": http_status,
        "message": full_message
    }


def abort_flask_with_message(http_status: int, message: str):
    """ Abort the page with given HTTP status and message. """

    message_full = f"HTTP {http_status}: {message}"
    flask.abort(flask.make_response(message_full, http_status))
