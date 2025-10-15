"""
File creator: Petri Kannisto, VDEh-Betriebsforschungsinstitut (BFI)
File created: January 2025
Editor(s): Petri Kannisto
"""

import flask


"""
Class to enable path prefixes for the whole app.
For more information, see https://stackoverflow.com/a/36033627/1039751
"""
class PathPrefixMiddleware(object):

    def __init__(self, app: flask.Flask, prefix: str =''):
        
        self.__app = app
        self.__prefix = prefix


    def __call__(self, environ, start_response):

        # Serve if the prefix is being used
        if environ['PATH_INFO'].startswith(self.__prefix):
            environ['PATH_INFO'] = environ['PATH_INFO'][len(self.__prefix):]
            environ['SCRIPT_NAME'] = self.__prefix
            return self.__app(environ, start_response)
        
        # Otherwise, 404
        else:
            start_response('404', [('Content-Type', 'text/plain')])
            return ["404 Not found.".encode()]
