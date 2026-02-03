import json
import logging
import sys
import time
from logging.handlers import TimedRotatingFileHandler

from backend import settings


class LoggerService:
    """
    The LoggerService class is used to log information about requests and responses in the application.
    It uses the Python logging module to write logs to a file or standard output
    When initialized, the LoggerService class takes an optional filename parameter. If provided, a file handler is created for the logger,
    and the logs are written to the specified file. If filename is not provided, the logs are written to standard output.

    The log method is used to write a log message to stdout or file. It takes several parameters, including the request, response, request_time, response_time, and errors.
    These parameters contain information about the request and response, such as the HTTP method, URL, response status code, response body, and any errors that occurred during processing.

    We are using TimedRotatingFileHandler which saves logs for 10 days andautomaticaly deletes previous log files

    The log method creates a dictionary containing the request and response information and converts it to a JSON string. It then creates a log message using the current time, the JSON string, and the log level.
    Finally, it writes the log message to the logger using the info level

    Overall, this class provides a way to log information about requests and responses in the application, which can be useful for debugging and monitoring purposes.
    """

    def __init__(self, filename=settings.LOG_FILE):
        """
        Constructor for LoggerService class. Initializes a logger object based on the specified filename.

        :param filename: Name of the file to log to. If not specified, logs will be sent to the console.
        """
        if filename:
            logger = logging.getLogger(filename)
            handler = TimedRotatingFileHandler(
                filename,
                when="D",
                interval=1,
                backupCount=10,
                encoding="utf-8",
                delay=False,
            )
        else:
            logger = logging.getLogger()
            handler = logging.StreamHandler(sys.stdout)

        logger.setLevel(logging.INFO)
        formatter = logging.Formatter("%(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        # Prevent logging multiple times
        logger.propagate = False
        self.logger = logger

    def log(
        self,
        source=None,
        request=None,
        response=None,
        request_time=None,
        response_time=None,
        errors=[],
    ):
        """
        Logs the details of a request/response to the logger object.

        :param source: The function/file from where logger is called. Defaults to None.
        :param request: The request being made. Defaults to None.
        :param response: The response received. Defaults to None.
        :param request_time: Time at which the request was made. Defaults to None.
        :param response_time: Time at which the response was received. Defaults to None.
        :param errors: Any errors encountered during the request. Defaults to an empty list.
        """
        epoch_time = int(time.time())

        log_dict = {
            source: {
                "request": request,
                "response": response,
                "request_time": request_time,
                "response_time": response_time,
                "errors": str(errors),
            }
        }
        log_message = f"INFO {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(epoch_time))} {json.dumps(log_dict, default= lambda o: o.__dict__)}"
        self.logger.info(log_message)
        return log_message


# Logger Singleton to be used from other function
logger = LoggerService()
